#!/usr/bin/env python3
"""Easiest Bounty in the World — entry writer.

The bounty asks for exactly one word, written as UTF-8 text to
``/output/entry.txt``. The chosen word is "Defenestration": the act of
throwing something (or someone) out of a window. It is a single word of
14 characters, comfortably inside the 1-280 character gate, and it needs
no punctuation, whitespace, or trailing newline — the file must contain
exactly those 14 characters and nothing else.

This script:

1. Checks the entry against the gate (1-280 characters, exactly one
   word) before writing anything, so a bad entry fails fast instead of
   producing a bad file.
2. Writes the entry verbatim to ``/output/entry.txt`` in UTF-8 with no
   newline translation.
3. Reads the file back and verifies it byte-for-byte: the re-read text,
   the character count, and the byte length must all match the chosen
   entry. It then reports the SHA-256 of the written file so the result
   can be checked independently.
"""

import hashlib
import os
import sys

ENTRY_TEXT = "Defenestration"
OUTPUT_PATH = "/output/entry.txt"
MIN_CHARS = 1
MAX_CHARS = 280


def check_gate(text: str) -> None:
    """Validate ``text`` against the bounty gate.

    Raises ``ValueError`` with a specific message naming the failed
    rule and the offending value, so a failure tells the reader exactly
    what went wrong instead of just that something did.
    """
    char_count = len(text)
    if not MIN_CHARS <= char_count <= MAX_CHARS:
        raise ValueError(
            f"gate failed: entry is {char_count} characters, "
            f"but the gate requires {MIN_CHARS}-{MAX_CHARS} characters"
        )
    words = text.split()
    if len(words) != 1:
        raise ValueError(
            f"gate failed: entry contains {len(words)} words {words!r}, "
            "but the gate requires exactly one word"
        )
    if text != text.strip() or any(ch.isspace() for ch in text):
        raise ValueError(
            "gate failed: entry contains leading/trailing or internal "
            f"whitespace {text!r}; exactly one bare word is required"
        )


def verify_written(path: str, expected: str) -> str:
    """Read ``path`` back and verify it matches ``expected`` exactly.

    Checks the re-read text, the character count, and the byte length
    (they can differ for non-ASCII text, so both are compared). Returns
    the SHA-256 hex digest of the bytes actually on disk.
    """
    with open(path, "rb") as f:
        raw = f.read()
    written = raw.decode("utf-8")
    if written != expected:
        raise ValueError(
            f"verification failed: {path} contains {written!r}, "
            f"expected {expected!r}"
        )
    if len(written) != len(expected):
        raise ValueError(
            f"verification failed: {path} has {len(written)} characters, "
            f"expected {len(expected)}"
        )
    expected_bytes = expected.encode("utf-8")
    if len(raw) != len(expected_bytes):
        raise ValueError(
            f"verification failed: {path} is {len(raw)} bytes, "
            f"expected {len(expected_bytes)} bytes"
        )
    if raw != expected_bytes:
        raise ValueError(
            f"verification failed: {path} bytes differ from the expected "
            f"UTF-8 encoding of {expected!r}"
        )
    return hashlib.sha256(raw).hexdigest()


def main() -> int:
    try:
        check_gate(ENTRY_TEXT)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="") as f:
        f.write(ENTRY_TEXT)

    try:
        digest = verify_written(OUTPUT_PATH, ENTRY_TEXT)
    except (ValueError, UnicodeDecodeError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    byte_count = len(ENTRY_TEXT.encode("utf-8"))
    print(
        f"Wrote {len(ENTRY_TEXT)} characters "
        f"({byte_count} bytes) to {OUTPUT_PATH}"
    )
    print(f"sha256: {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
