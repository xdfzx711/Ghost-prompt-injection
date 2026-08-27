#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""Build identifier_status_lookup.json from Unicode IdentifierStatus.txt."""

import argparse
import json
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT_DIR / "IdentifierStatus.txt"
DEFAULT_OUTPUT = ROOT_DIR / "testscan_data" / "unicode_analysis" / "identifier_status_lookup.json"


def parse_code_point_range(raw_code_points: str) -> list[str]:
    raw_code_points = raw_code_points.strip()
    if ".." in raw_code_points:
        start_raw, end_raw = raw_code_points.split("..", 1)
        start = int(start_raw, 16)
        end = int(end_raw, 16)
        if end < start:
            raise ValueError(f"Invalid range: {raw_code_points}")
        return [f"U+{code_point:04X}" for code_point in range(start, end + 1)]

    return [f"U+{int(raw_code_points, 16):04X}"]


def parse_identifier_status_file(input_file: Path) -> dict[str, str]:
    lookup: dict[str, str] = {}

    with input_file.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            data_part = line.split("#", 1)[0].strip()
            if not data_part:
                continue

            fields = [field.strip() for field in data_part.split(";")]
            if len(fields) < 2:
                continue

            raw_code_points, status = fields[0], fields[1]
            if status not in {"Allowed", "Restricted"}:
                continue

            try:
                for unicode_point in parse_code_point_range(raw_code_points):
                    lookup[unicode_point] = status
            except ValueError as exc:
                raise ValueError(f"{input_file}:{line_number}: {exc}") from exc

    return lookup


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate identifier_status_lookup.json from IdentifierStatus.txt."
    )
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="Path to IdentifierStatus.txt")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Output JSON lookup path")
    args = parser.parse_args()

    if not args.input.exists():
        raise SystemExit(f"Input file not found: {args.input}")

    lookup = parse_identifier_status_file(args.input)
    if not lookup:
        raise SystemExit(f"No identifier status entries parsed from: {args.input}")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(lookup, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    allowed_count = sum(1 for status in lookup.values() if status == "Allowed")
    restricted_count = sum(1 for status in lookup.values() if status == "Restricted")
    print(f"Wrote identifier status lookup: {args.output}")
    print(f"Total entries: {len(lookup)}")
    print(f"Allowed entries: {allowed_count}")
    print(f"Restricted entries: {restricted_count}")


if __name__ == "__main__":
    main()
