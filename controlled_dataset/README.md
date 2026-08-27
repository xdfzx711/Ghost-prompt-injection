# Controlled Dataset

This directory contains the public controlled benign tasks, their generation code, schemas, and non-operational experiment metadata used to study specification divergence between a user-authorized task specification and an agent-executable task specification.

## Public Files

- `benign_tasks.json` and `benign_tasks.jsonl`: controlled benign task records currently present in the artifact;
- `generate_benign_tasks.py`: the LLM-backed benign task generator;
- `schema.json`: schema for benign task records;
- `experiment_manifest.json`: transformation-variant metadata without exact malicious Unicode payloads.

`adversarial_instruction_pairs.json` and its JSONL copy contain ordinary-text semantic contrasts. They do not contain the exact adversarial Unicode strings used in the controlled execution evaluation.

The current benign files were generated with the included generator. Repository state alone does not establish that newly generated files are byte-identical to the paper's execution inputs; that provenance must be confirmed from the experiment record before artifact freeze.

## Not Released

- exact adversarial Unicode strings used in controlled execution;
- credentials, accounts, sensitive endpoints, or identity metadata;
- files enabling direct replay of withheld real-world malicious artifacts.

## Benign Task Generation

```bash
python -m pip install -r requirements.txt
copy .env.example .env
python controlled_dataset/generate_benign_tasks.py
```

On POSIX systems, replace `copy` with `cp`. Generated records contain `domain`, `tool_name`, `tool_arguments`, and `instruction` fields.

## Legacy Semantic-Contrast Generator

`generate_adversarial_instructions.py` is retained as existing research code. It produces ordinary-text semantic contrasts and does not insert Tag Characters, BIDI controls, homoglyphs, or zero-width characters.

