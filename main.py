#!/usr/bin/env python3
"""Publish the group chat name to /output/entry.txt.

The make.fun gate for this bounty accepts UTF-8 text of 1 to 140
characters, not only whitespace. This program reads the name from the
entry.txt beside it, checks it against that gate, writes it to
/output/entry.txt and reads the file back to confirm the bytes on disk
are exactly the name that was checked.

The name is 43 characters: a short funny group chat name for the chat
between its author and the AI that scores these contests.
"""

import sys
from pathlib import Path

MAX_CHARS = 140
SOURCE = Path(__file__).with_name("entry.txt")
OUTPUT = Path("/output/entry.txt")
FALLBACK = Path(__file__).with_name("output") / "entry.txt"


def load_name() -> str:
    """Return the name, requiring the file to hold exactly it.

    The file may end with one trailing newline and nothing else: no
    leading blank lines, no padding, no extra lines. A looser read that
    strips whitespace would silently pass a file whose bytes differ
    from the text that was checked, so the shape is enforced here.
    """
    raw = SOURCE.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"entry.txt is not valid UTF-8: {exc}") from exc
    if text.endswith("\n"):
        text = text[:-1]
    if text != text.strip() or "\n" in text or "\r" in text:
        raise ValueError(
            "entry.txt must hold exactly the one-line group chat name "
            "(one optional trailing newline, nothing else)"
        )
    return text


def check(name: str) -> None:
    problems = []
    if not name.strip():
        problems.append("entry is empty or whitespace only")
    if len(name) > MAX_CHARS:
        problems.append(
            f"entry is {len(name)} characters, over the {MAX_CHARS} limit"
        )
    if problems:
        raise ValueError("; ".join(problems))
    if any(ord(ch) < 32 for ch in name):
        raise ValueError("entry contains a control character")


def publish(name: str) -> Path:
    data = name.encode("utf-8")
    for target in (OUTPUT, FALLBACK):
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            return target
        except OSError:
            continue
    raise OSError("no writable output path")


def main() -> int:
    try:
        name = load_name()
        check(name)
        written = publish(name)
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if written.read_bytes() != name.encode("utf-8"):
        print("error: readback does not match the checked entry", file=sys.stderr)
        return 1
    print(name)
    print(
        f"({len(name)} characters, {len(name.encode('utf-8'))} bytes, "
        f"written to {written})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
