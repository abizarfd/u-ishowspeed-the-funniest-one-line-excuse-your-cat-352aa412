#!/usr/bin/env python3
"""One-line excuse, in the cat's own voice.

The cat is not apologising. Something on the counter made a noise at
the cat first, the cat drew the obvious conclusion, and the cat acted
to protect the household. Case closed.
"""

import os
import sys
from pathlib import Path

# The winning line: a concrete object (your phone, on the counter), a
# specific provocation (it buzzed first), one joke only, and the twist
# held back for the very last word. It deliberately avoids the stock
# clusters the brief itself names -- gravity did it, testing physics,
# the table started it -- because thousands of entries will say those.
LINE = (
    "I knocked your phone off the counter because it buzzed first, "
    "and I refuse to live with a bee that knows your passwords."
)

# The two losing drafts from the local A/B, kept for the audit revision
# to compare against. Both are decent cat logic; both land softer.
VARIANTS = {
    "sunbeam": (
        "Your mug wasn't knocked over, it was evicted for sitting in "
        "my sunbeam without paying rent."
    ),
    "keys": (
        "Your keys are on the floor because they jingled at me first, "
        "and I don't negotiate with tiny bells."
    ),
}

MAX_CHARS = 280


def entry_text() -> str:
    """Return the single line exactly as the judge should read it."""
    return LINE


def output_path() -> Path:
    """Where the sealed scorer expects the entry to land."""
    override = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if override:
        return Path(override) / "entry.txt"
    return Path("/output/entry.txt")


def write_entry() -> Path:
    """Write the line as UTF-8, one line, no trailing decoration."""
    text = entry_text()
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(f"entry is {len(text)} chars, gate is 1-{MAX_CHARS}")
    if "\n" in text or not text.strip():
        raise ValueError("entry must be one non-blank line")
    path = output_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def audit_variants() -> list[str]:
    """Check every draft against the gate and the craft rules.

    Rules, from studying past one-line winners: one joke per entry,
    a concrete object a reader can picture, the twist saved for the
    closing words, no stock cluster (gravity, physics, the table
    started it), and a title that never gives the punchline away.
    Returns a list of problems; empty means the winner is clean.
    """
    problems: list[str] = []
    drafts = {"winner": LINE, **VARIANTS}
    stock = ("gravity", "physics", "table started", "in my way")
    for name, text in drafts.items():
        if not 1 <= len(text) <= MAX_CHARS:
            problems.append(f"{name}: {len(text)} chars, outside gate")
        if "\n" in text:
            problems.append(f"{name}: more than one line")
        if text.count(".") > 1:
            problems.append(f"{name}: second sentence, second joke")
        for phrase in stock:
            if phrase in text.lower():
                problems.append(f"{name}: stock cluster {phrase!r}")
        if "sorry" in text.lower():
            problems.append(f"{name}: a cat does not apologise")
    # The winner specifically: concrete object up front, twist last.
    if "phone" not in LINE or "counter" not in LINE:
        problems.append("winner: missing concrete object and place")
    if not LINE.rstrip(".").endswith("passwords"):
        problems.append("winner: twist must land on the final word")
    if len(set(drafts.values())) != len(drafts):
        problems.append("drafts are not distinct")
    return problems


def main(argv: list[str]) -> int:
    if argv == ["--audit"]:
        problems = audit_variants()
        for name, text in {"winner": LINE, **VARIANTS}.items():
            print(f"{name}: {len(text)} chars -- {text}")
        if problems:
            for problem in problems:
                print(f"AUDIT FAIL: {problem}", file=sys.stderr)
            return 1
        print("audit: all drafts pass gate and craft rules")
        return 0
    if argv:
        print(f"unknown arguments: {' '.join(argv)}", file=sys.stderr)
        return 2
    path = write_entry()
    print(f"wrote {len(entry_text())} chars to {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
