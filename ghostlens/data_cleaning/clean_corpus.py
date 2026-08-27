"""Clean metadata from a UTF-8 JSON-array corpus without changing raw content."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, List

if __package__:
    from .privacy_cleaner import PrivacyCleaner
else:
    from privacy_cleaner import PrivacyCleaner


def load_records(path: Path) -> List[Any]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        records = json.load(handle)
    if not isinstance(records, list):
        raise ValueError("INPUT must contain a JSON array at the root")
    return records


def write_records(path: Path, records: List[Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(records, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Remove or pseudonymize identity metadata while preserving raw "
            "Unicode content fields exactly."
        )
    )
    parser.add_argument("input", type=Path, metavar="INPUT")
    parser.add_argument("output", type=Path, metavar="OUTPUT")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    records = load_records(args.input)
    cleaner = PrivacyCleaner()
    if cleaner.using_fallback_key:
        print(
            "WARNING: using the deterministic artifact/testing-only HMAC key; "
            "set PRIVACY_HMAC_KEY for sensitive data.",
            file=sys.stderr,
        )
    cleaned_records = cleaner.clean(records)
    write_records(args.output, cleaned_records)
    print(f"input records: {len(records)}")
    print(f"output records: {len(cleaned_records)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
