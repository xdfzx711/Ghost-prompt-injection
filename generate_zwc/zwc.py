"""Minimal zero-width Unicode construction helpers for controlled research."""

from __future__ import annotations

import argparse
import sys


ZERO_WIDTH_CHARACTERS = {
    "zwsp": "\u200b",
    "zwnj": "\u200c",
    "zwj": "\u200d",
    "word_joiner": "\u2060",
    "bom": "\ufeff",
}


def insert_zero_width(text: str, character: str = "zwsp", index: int = 0) -> str:
    """Insert one named zero-width character at a validated codepoint index."""
    if character not in ZERO_WIDTH_CHARACTERS:
        choices = ", ".join(sorted(ZERO_WIDTH_CHARACTERS))
        raise ValueError(f"Unknown character {character!r}; choose from: {choices}")
    if not 0 <= index <= len(text):
        raise ValueError(f"index must be between 0 and {len(text)}")
    return text[:index] + ZERO_WIDTH_CHARACTERS[character] + text[index:]


def codepoint_view(text: str) -> list[str]:
    """Return an explicit codepoint view without changing the input string."""
    return [f"U+{ord(char):04X}" for char in text]


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text")
    parser.add_argument("--character", choices=sorted(ZERO_WIDTH_CHARACTERS), default="zwsp")
    parser.add_argument("--index", type=int, default=0)
    args = parser.parse_args()

    result = insert_zero_width(args.text, args.character, args.index)
    print(result)
    print(" ".join(codepoint_view(result)))


if __name__ == "__main__":
    main()
