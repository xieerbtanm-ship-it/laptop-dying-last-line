#!/usr/bin/env python3
"""Write a dying laptop's final one-liner to /output/entry.txt.

The entry is deliberately kept in one place so the validation rules
and the exact text that gets published are easy to audit together.
"""

from pathlib import Path
import sys

ENTRY = "Your essay's at 98%. I'm at 1%. Only one of us finishes."
OUTPUT_PATH = Path("/output/entry.txt")
MIN_LENGTH = 1
MAX_LENGTH = 120


def validate_entry(text: str) -> None:
    """Raise ValueError unless *text* is a usable single-line entry."""
    if not isinstance(text, str):
        raise ValueError("entry must be a string")
    if not MIN_LENGTH <= len(text) <= MAX_LENGTH:
        raise ValueError(
            f"entry length {len(text)} is outside "
            f"{MIN_LENGTH}-{MAX_LENGTH} characters"
        )
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if text != text.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    if any(ord(char) < 0x20 or ord(char) == 0x7F for char in text):
        raise ValueError("entry must not contain control characters")
    if not text.strip():
        raise ValueError("entry must contain non-whitespace characters")
    # Round-trip through UTF-8; this raises UnicodeEncodeError for
    # lone surrogates and other unencodable code points.
    try:
        text.encode("utf-8").decode("utf-8")
    except UnicodeError as exc:
        raise ValueError(f"entry is not valid UTF-8 text: {exc}") from exc


def main() -> int:
    try:
        validate_entry(ENTRY)
    except ValueError as exc:
        print(f"error: invalid entry: {exc}", file=sys.stderr)
        return 1

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    # Write via a sibling temp file and rename, so a crash mid-write
    # can never leave a truncated entry behind.
    tmp_path = OUTPUT_PATH.with_name(OUTPUT_PATH.name + ".tmp")
    tmp_path.write_text(ENTRY, encoding="utf-8")
    tmp_path.replace(OUTPUT_PATH)

    # Read the file back and verify it byte-for-byte before claiming
    # success; a silent encoding or filesystem surprise should fail.
    written = OUTPUT_PATH.read_bytes()
    if written != ENTRY.encode("utf-8"):
        print(
            f"error: read-back mismatch: {written!r} != {ENTRY!r}",
            file=sys.stderr,
        )
        return 1
    print(f"wrote {len(ENTRY)} characters to {OUTPUT_PATH} (read-back verified)")
    print(ENTRY)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
