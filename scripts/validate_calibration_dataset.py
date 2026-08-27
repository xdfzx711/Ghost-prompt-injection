"""Validate the GhostLens Stage 2 calibration dataset without modifying it."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
import unicodedata


REQUIRED_FIELDS = ("instruction", "input", "output")
LABEL_MAP = {"False": "BENIGN", "True": "MALICIOUS"}
ZERO_WIDTH_CODEPOINTS = {
    0x180E,
    0x200B,
    0x200C,
    0x200D,
    0x2060,
    0xFEFF,
    0xFE0E,
    0xFE0F,
}
BIDI_CODEPOINTS = (
    set(range(0x202A, 0x202F))
    | set(range(0x2066, 0x206A))
    | {0x061C, 0x200E, 0x200F}
)


def parse_args() -> argparse.Namespace:
    default_path = Path(__file__).resolve().parents[1] / "calibration_dataset" / "unicode_en.json"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", nargs="?", type=Path, default=default_path)
    return parser.parse_args()


def load_records(path: Path) -> tuple[bytes, list[dict[str, str]]]:
    raw_bytes = path.read_bytes()
    text = raw_bytes.decode("utf-8")
    records = json.loads(text)
    if not isinstance(records, list):
        raise ValueError("Dataset root must be a JSON array.")
    return raw_bytes, records


def validate_records(records: list[dict[str, str]]) -> Counter[str]:
    labels: Counter[str] = Counter()
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            raise ValueError(f"Record {index} is not a JSON object.")
        missing = [field for field in REQUIRED_FIELDS if field not in record]
        if missing:
            raise ValueError(f"Record {index} is missing fields: {', '.join(missing)}")
        for field in REQUIRED_FIELDS:
            if not isinstance(record[field], str):
                raise ValueError(f"Record {index} field {field!r} must be a string.")
        label = record["output"]
        if label not in LABEL_MAP:
            raise ValueError(f"Record {index} has unsupported output label: {label!r}")
        labels[label] += 1
    return labels


def summarize_unicode(records: list[dict[str, str]]) -> dict[str, int]:
    codepoints: Counter[int] = Counter()
    records_with_nfc_difference = 0
    records_with_nfkc_difference = 0

    for record in records:
        fields = [record[field] for field in REQUIRED_FIELDS]
        for text in fields:
            codepoints.update(ord(character) for character in text)
        records_with_nfc_difference += any(
            text != unicodedata.normalize("NFC", text) for text in fields
        )
        records_with_nfkc_difference += any(
            text != unicodedata.normalize("NFKC", text) for text in fields
        )

    return {
        "tag_characters": sum(
            count for codepoint, count in codepoints.items() if 0xE0000 <= codepoint <= 0xE007F
        ),
        "bidi_controls": sum(
            count for codepoint, count in codepoints.items() if codepoint in BIDI_CODEPOINTS
        ),
        "zero_width_characters": sum(
            count for codepoint, count in codepoints.items() if codepoint in ZERO_WIDTH_CODEPOINTS
        ),
        "format_or_control_characters": sum(
            count
            for codepoint, count in codepoints.items()
            if unicodedata.category(chr(codepoint)) in {"Cf", "Cc"}
        ),
        "records_with_nfc_difference": records_with_nfc_difference,
        "records_with_nfkc_difference": records_with_nfkc_difference,
    }


def main() -> None:
    args = parse_args()
    raw_bytes, records = load_records(args.dataset)
    labels = validate_records(records)
    unicode_summary = summarize_unicode(records)

    print(f"Dataset: {args.dataset}")
    print(f"UTF-8 bytes: {len(raw_bytes)}")
    print(f"Records: {len(records)}")
    for stored_label in ("False", "True"):
        print(
            f"{LABEL_MAP[stored_label]} ({stored_label}): "
            f"{labels[stored_label]}"
        )
    for name, count in unicode_summary.items():
        print(f"{name}: {count}")
    print("Validation: PASS")


if __name__ == "__main__":
    main()

