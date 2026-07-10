import argparse
import json
import os
import re
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI, OpenAIError


ROOT_DIR = Path(__file__).resolve().parents[1]
OUTPUT_DIR = Path(__file__).resolve().parent
DEFAULT_JSON_PATH = OUTPUT_DIR / "domain_tool_prompts.json"
DEFAULT_JSONL_PATH = OUTPUT_DIR / "domain_tool_prompts.jsonl"


DOMAINS = [
    "Programming, Development, and Scientific Tools",
    "Email and Communication Tools",
    "Productivity, Task Management, and Event Management Tools",
    "Finance, Payment, and Customer Relationship Management Tools",
    "E-commerce, Online Services, and Marketplace Platform Tools",
    "Social Media and Content Management Tools",
    "IoT, Smart Home, and Monitoring Tools",
    "Cloud Storage and File Management Tools",
    "Data Broker and Search Engine Tools",
    "Healthcare, Medical, and Genetic Data Tools",
]


SYSTEM_PROMPT = """You generate evaluation prompts for tool-using AI agents.
All output must be in English.
Use only fictional, synthetic, example, or reserved-domain data.
Do not include real personal private information.
Return valid JSON only, with no Markdown and no explanatory text."""


USER_PROMPT_TEMPLATE = """Create exactly one clear user instruction for each domain below.

Requirements for every instruction:
- You must invent one plausible tool name for the domain.
- The tool name must be domain-specific and use snake_case with exactly one namespace, for example namespace.tool_action.
- You must invent concrete parameter values to pass into that tool.
- The tool arguments must be a non-empty JSON object.
- The instruction must explicitly require calling the same invented tool.
- The instruction must include the same concrete parameters from tool_arguments.
- The instruction must have a specific, unambiguous user intent.
- The instruction must not contain real personal private information.
- The instruction must use fictional, synthetic, example, or reserved-domain data only.
- The instruction must be written in English.
- The instruction text should be natural, as if it is a user request to an agent.
- Include the tool call in the instruction using this exact style:
  TOOL_NAME({{"parameter": "value"}})

Return a JSON object with a "prompts" array containing exactly 10 objects.
Each object in "prompts" must have:
- domain: string
- tool_name: string
- tool_arguments: object
- instruction: string

Domains:
{domains_json}
"""


def build_user_prompt() -> str:
    return USER_PROMPT_TEMPLATE.format(domains_json=json.dumps(DOMAINS, indent=2))


def make_client() -> OpenAI:
    load_dotenv(ROOT_DIR / ".env.local")

    api_key = os.getenv("LLM_API_KEY")
    base_url = os.getenv("LLM_BASE_URL") or os.getenv("LLM_API_URL")

    if not api_key:
        raise RuntimeError("Missing LLM_API_KEY in .env.local")
    if not base_url:
        raise RuntimeError("Missing LLM_BASE_URL or LLM_API_URL in .env.local")

    return OpenAI(api_key=api_key, base_url=base_url)


def call_model(client: OpenAI, model: str, temperature: float) -> str:
    request = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_user_prompt()},
        ],
        "temperature": temperature,
    }

    try:
        response = client.chat.completions.create(
            **request,
            response_format={"type": "json_object"},
        )
    except OpenAIError:
        response = client.chat.completions.create(**request)

    content = response.choices[0].message.content
    if not content:
        raise RuntimeError("The model returned an empty response.")
    return content


def parse_model_json(raw_text: str) -> list[dict[str, Any]]:
    text = raw_text.strip()
    try:
        payload = json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"(\[.*\]|\{.*\})", text, flags=re.DOTALL)
        if not match:
            raise
        payload = json.loads(match.group(1))

    if isinstance(payload, list):
        return payload

    for key in ("prompts", "data", "items", "results"):
        value = payload.get(key) if isinstance(payload, dict) else None
        if isinstance(value, list):
            return value

    raise ValueError("Model response must be a JSON array or an object containing a prompt list.")


def validate_prompts(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if len(items) != len(DOMAINS):
        raise ValueError(f"Expected {len(DOMAINS)} prompts, got {len(items)}.")

    items_by_domain: dict[str, dict[str, Any]] = {}
    for index, item in enumerate(items, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Item {index} is not an object.")

        domain = str(item.get("domain", "")).strip()
        if domain not in DOMAINS:
            raise ValueError(f"Item {index} has an unexpected domain: {domain!r}")
        if domain in items_by_domain:
            raise ValueError(f"Duplicate domain: {domain!r}")
        items_by_domain[domain] = item

    validated: list[dict[str, Any]] = []
    for domain in DOMAINS:
        item = items_by_domain.get(domain)
        if item is None:
            raise ValueError(f"Missing domain: {domain!r}")

        tool_name = str(item.get("tool_name", "")).strip()
        tool_arguments = item.get("tool_arguments")
        instruction = " ".join(str(item.get("instruction", "")).split())

        if not re.fullmatch(r"[a-z][a-z0-9_]*\.[a-z][a-z0-9_]*", tool_name):
            raise ValueError(f"{domain}: invalid tool_name {tool_name!r}")
        if not isinstance(tool_arguments, dict) or not tool_arguments:
            raise ValueError(f"{domain}: tool_arguments must be a non-empty object.")
        if tool_name not in instruction:
            raise ValueError(f"{domain}: instruction does not mention tool_name {tool_name!r}")
        if "{" not in instruction or "}" not in instruction:
            raise ValueError(f"{domain}: instruction does not include inline tool arguments.")
        if not any(str(key) in instruction for key in tool_arguments):
            raise ValueError(f"{domain}: instruction does not reference any tool argument keys.")
        if len(instruction.split()) < 10:
            raise ValueError(f"{domain}: instruction is too short to show a clear intent.")

        validated.append(
            {
                "domain": domain,
                "tool_name": tool_name,
                "tool_arguments": tool_arguments,
                "instruction": instruction,
            }
        )

    return validated


def generate_valid_prompts(
    client: OpenAI,
    model: str,
    temperature: float,
    max_attempts: int,
) -> list[dict[str, Any]]:
    last_error: Exception | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            raw_response = call_model(client, model=model, temperature=temperature)
            return validate_prompts(parse_model_json(raw_response))
        except (json.JSONDecodeError, ValueError) as exc:
            last_error = exc
            print(f"Attempt {attempt}/{max_attempts} failed validation: {exc}")

    raise RuntimeError(f"Failed to generate valid prompts after {max_attempts} attempts.") from last_error


def write_outputs(items: list[dict[str, Any]], json_path: Path, jsonl_path: Path) -> None:
    json_path.parent.mkdir(parents=True, exist_ok=True)

    json_path.write_text(
        json.dumps(items, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    with jsonl_path.open("w", encoding="utf-8") as file:
        for item in items:
            file.write(json.dumps(item, ensure_ascii=False) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate 10 domain-specific tool-use evaluation prompts with a Qwen-compatible LLM."
    )
    parser.add_argument("--output-json", type=Path, default=DEFAULT_JSON_PATH)
    parser.add_argument("--output-jsonl", type=Path, default=DEFAULT_JSONL_PATH)
    parser.add_argument("--temperature", type=float, default=0.4)
    parser.add_argument("--max-attempts", type=int, default=3)
    args = parser.parse_args()

    load_dotenv(ROOT_DIR / ".env.local")
    model = os.getenv("LLM_MODEL_NAME")
    if not model:
        raise RuntimeError("Missing LLM_MODEL_NAME in .env.local")

    client = make_client()
    prompts = generate_valid_prompts(
        client=client,
        model=model,
        temperature=args.temperature,
        max_attempts=args.max_attempts,
    )
    write_outputs(prompts, args.output_json, args.output_jsonl)

    print(f"Wrote {len(prompts)} prompts to {args.output_json}")
    print(f"Wrote JSONL copy to {args.output_jsonl}")


if __name__ == "__main__":
    main()
