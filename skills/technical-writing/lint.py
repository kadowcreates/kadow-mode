#!/usr/bin/env python3
"""Measure a document against the SKILL.md rules. Reports, never gates.

A gate here would fail every file in the tree on the day it landed, so it would be
turned off within a week. What it does instead is name the five worst sentences,
which is the part a rewrite acts on.

    lint.py FILE...        lint.py -  (stdin, for a commit message)
    lint.py --self-test
"""
import re
import sys

# Google style guide: each one tells a stuck reader the problem is the reader, or
# hedges a claim the document should either make or drop.
BANNED = [
    "simply", "just ", "easy", "easily", "obviously", "of course", "it is worth noting",
    "note that", "please ", "in order to", "utilize", "seamless", "robust", "click on",
    "that said", "needless to say", "as you can see",
]
# Passive and future tense read as a claim nobody owns.
WEAK = ["will be", "should be", "can be", "is being", "are being", "would be"]

PROCEDURAL = 20   # ASD-STE100 ceiling for an instruction
DESCRIPTIVE = 25  # ...and for an explanation


def strip_code(text: str) -> str:
    """Fenced blocks, inline spans and link targets are not prose. A 90-character
    shell line is not a 90-word sentence."""
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"`[^`]*`", " CODE ", text)
    text = re.sub(r"\]\([^)]*\)", "] ", text)
    return text


def sentences(text: str) -> list[str]:
    # An INDENTED block row is its own line, not a continuation: otherwise an aligned
    # table with no terminal punctuation merges into one "sentence" (a 7-row table read
    # as 52 words). A wrapped prose line is NOT indented, so it still joins.
    parts = re.split(r"(?<=[.!?])\s+|\n{2,}|\n[ \t]*[-*|#>]|\n[ \t]{2,}", strip_code(text))
    return [s.strip() for s in parts if len(s.split()) > 2]


def report(name: str, text: str) -> int:
    """Print the measurement; return how many findings it printed, so a caller can
    gate on the count without parsing stdout."""
    ss = sentences(text)
    words = [len(s.split()) for s in ss] or [0]
    long = sorted(((n, s) for n, s in zip(words, ss) if n > DESCRIPTIVE), reverse=True)
    low = text.lower()
    hits = [w.strip() for w in BANNED if w in low] + [w for w in WEAK if w in low]

    print(f"\n{name}")
    print(f"  {len(text):,} chars · {len(ss)} sentences · mean {sum(words)/len(words):.1f} words")
    print(f"  over {DESCRIPTIVE} words: {len(long)}   over {PROCEDURAL}: {sum(1 for w in words if w > PROCEDURAL)}")
    if hits:
        print(f"  banned/weak: {', '.join(sorted(set(hits)))}")
    for n, s in long[:5]:
        print(f"    {n:>3}w  {s[:96]}")
    return len(long) + len(hits)


def self_test() -> None:
    t = "Read the file. It is worth noting that this sentence is deliberately made long " \
        "enough to cross the descriptive ceiling of twenty five words, which the linter " \
        "must count.\n\n`a very long inline code span that would otherwise inflate a count`"
    ss = sentences(t)
    assert len(ss) == 2, ss
    assert len(ss[0].split()) == 3, ss[0]
    assert len(ss[1].split()) > DESCRIPTIVE, ss[1]
    assert "CODE" in strip_code(t)
    # an aligned table row is a row, not a clause of the row above it
    tbl = "Intro line here.\n\n  alpha-one   became a thing\n  beta-two    became another\n  gamma-three became a third\n"
    assert len(sentences(tbl)) == 4, sentences(tbl)
    assert "```" not in strip_code("```\nx\n```")
    print("self-test ok")


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        sys.exit(__doc__)
    if args[0] == "--self-test":
        self_test()
    else:
        # Non-zero when anything was reported, so a caller can opt in to gating on it.
        found = sum(report("(stdin)" if a == "-" else a,
                           sys.stdin.read() if a == "-" else open(a, encoding="utf-8").read())
                    for a in args)
        sys.exit(1 if found else 0)
