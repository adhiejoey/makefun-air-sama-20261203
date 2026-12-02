"""Apakah semua air sama? Publish the one-line answer.

This script takes entry.txt from its own folder, checks it against
the bounty gate, and copies it byte for byte to the output folder.

Gate for this bounty:
  - valid UTF-8, exactly one line
  - 1 to 140 characters
  - no leading or trailing whitespace

Destination: $MAKEFUN_OUTPUT_DIR/entry.txt, or /output when the
environment variable is not set. Standard library only.
"""

import os
import sys
from pathlib import Path

MAX_CHARACTERS = 140


def fail(message):
    """Print a failure to stderr and return a non-zero status."""
    sys.stderr.write(f"error: {message}\n")
    return 1


def resolve_output_dir():
    """Work out where the entry should be written."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if configured is None or configured == "":
        return Path("/output")
    return Path(configured)


def load_text(path):
    """Read entry.txt and return (raw_bytes, text), failing loudly."""
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise ValueError(f"cannot read entry.txt: {exc}")
    if len(raw) == 0:
        raise ValueError("entry.txt is empty")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"entry.txt is not valid UTF-8: {exc}")
    if text.encode("utf-8") != raw:
        raise ValueError("entry.txt does not round-trip as UTF-8")
    return raw, text


def gate_ok(text):
    """Return an error message, or None when the text passes."""
    if text.strip() == "":
        return "entry is empty or only whitespace"
    if len(text) > MAX_CHARACTERS:
        return (
            f"entry is {len(text)} characters, "
            f"over the {MAX_CHARACTERS}-character limit"
        )
    if "\n" in text or "\r" in text:
        return "entry must be a single line"
    if text != text.strip():
        return "entry must not have leading or trailing whitespace"
    return None


def publish(raw, out_dir):
    """Write the raw bytes to <out_dir>/entry.txt and verify them."""
    out_dir.mkdir(parents=True, exist_ok=True)
    destination = out_dir / "entry.txt"
    try:
        destination.write_bytes(raw)
    except OSError as exc:
        raise ValueError(f"cannot write {destination}: {exc}")
    if destination.read_bytes() != raw:
        raise ValueError("output does not match entry.txt")
    return destination


def main():
    source = Path(__file__).resolve().parent / "entry.txt"
    try:
        raw, text = load_text(source)
    except ValueError as exc:
        return fail(exc)
    problem = gate_ok(text)
    if problem is not None:
        return fail(problem)
    try:
        destination = publish(raw, resolve_output_dir())
    except ValueError as exc:
        return fail(exc)
    print(f"wrote {len(text)}-character entry to {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
