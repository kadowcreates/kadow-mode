#!/usr/bin/env python3
"""Check a council record: every voice answered or is marked failed, reports fit their cap,
the synthesis has its sections and its counts, and it cites no voice that did not answer.

    python check_council.py <record.md>     # prints the numbers; exit 1 on any problem
    python check_council.py --self-test

A record is the file the run writes (SKILL.md, step 1 and step 3):

    QUESTION: <one line>
    BASELINE: <the main agent's own answer, written before any voice ran>
    WORD_CAP: <optional; the voice cap the run asked for, default 400>
    --- CRITIC ---          (then OPTIMIST, ANALYST, SKEPTIC, PRAGMATIST)
    <report, or a single line "FAILED: <reason>">
    --- SYNTHESIS ---
    <report, ending with: COUNTS: agreed=N disputed=N settled=N open=N single=N>
"""
import re
import sys
from pathlib import Path

VOICES = ["CRITIC", "OPTIMIST", "ANALYST", "SKEPTIC", "PRAGMATIST"]
SECTIONS = ["truth", "best path", "given up", "what would change"]
WORD_CAP = 400      # the conduct block's default; a record's WORD_CAP line raises it
SLACK = 50          # words of slack on a voice for headers and citations
MIN_ANSWERED = 3    # below this the synthesizer must not run (SKILL.md, step 3)
COUNT_KEYS = ["agreed", "disputed", "settled", "open", "single"]


def parse(text: str) -> tuple[dict[str, str], dict[str, str]]:
    """(header fields, sections by name) from a record."""
    fields = dict(re.findall(r"^(QUESTION|BASELINE|WORD_CAP):[ \t]*(.*)$", text, re.M))
    parts = re.split(r"^--- ([A-Z]+) ---[ \t]*$", text, flags=re.M)
    return fields, {parts[i]: parts[i + 1].strip() for i in range(1, len(parts) - 1, 2)}


def check(text: str) -> tuple[list[str], list[str]]:
    """(problems, numbers); no problems means the record passes."""
    fields, sec = parse(text)
    errs, nums = [], []
    for f in ("QUESTION", "BASELINE"):
        if not fields.get(f, "").strip():
            errs.append(f"no {f} line (the baseline is written before any voice runs)")
    cap = fields.get("WORD_CAP", str(WORD_CAP)).strip()
    if not cap.isdigit() or int(cap) < WORD_CAP:
        errs.append(f"WORD_CAP '{cap}' is not a whole number of at least {WORD_CAP}")
        cap = str(WORD_CAP)
    voice_words, synth_words = int(cap) + SLACK, 2 * int(cap)
    answered, failed = [], []
    for v in VOICES:
        body = sec.get(v)
        if body is None:
            errs.append(f"{v}: missing; a voice that did not answer is recorded as FAILED: <reason>")
        elif body.startswith("FAILED:"):
            failed.append(v)
        elif not body:
            errs.append(f"{v}: empty report")
        else:
            answered.append(v)
            words = len(body.split())
            if words > voice_words:
                errs.append(f"{v}: {words} words, over the {voice_words} cap")
    nums.append(f"voices answered {len(answered)}/{len(VOICES)}"
                + (f", failed: {', '.join(failed)}" if failed else ""))
    synth = sec.get("SYNTHESIS")
    if len(answered) < MIN_ANSWERED:
        if synth:
            errs.append(f"synthesis ran on {len(answered)} voices; the floor is {MIN_ANSWERED}")
        return errs, nums
    if not synth:
        return errs + ["no SYNTHESIS section"], nums
    low = synth.lower()
    # A section is a line that starts with its name, after any markdown marks: the word
    # "truth" inside a sentence is not a Truth section.
    heads = [re.sub(r"^[\s#*_>-]+", "", ln) for ln in low.splitlines()]
    errs += [f"synthesis: no '{s}' section" for s in SECTIONS
             if not any(h.startswith(s) for h in heads)]
    words = len(synth.split())
    if words > synth_words:
        errs.append(f"synthesis: {words} words, over the {synth_words} cap")
    # A failed voice cited as a source is a fake edge: the synthesizer never had its text.
    for v in failed:
        for line in synth.splitlines():
            # Only "<VOICE> failed / was missing / did not answer" names the failure; any
            # other line naming the voice cites a text the synthesizer never had.
            says_failed = re.search(rf"\b{v}\W{{0,3}}(failed|was missing|is missing|did not answer)", line, re.I)
            if re.search(rf"\b{v}\b", line, re.I) and not says_failed:
                errs.append(f"synthesis cites {v}, which failed: {line.strip()[:80]}")
                break
    m = re.search(r"^COUNTS:(.*)$", synth, re.M)
    counts = dict(re.findall(r"(\w+)=(\d+)", m.group(1))) if m else {}
    missing = [k for k in COUNT_KEYS if k not in counts]
    if missing:
        errs.append(f"synthesis: COUNTS line missing {', '.join(missing)}")
    else:
        if int(counts["settled"]) + int(counts["open"]) != int(counts["disputed"]):
            errs.append("synthesis: settled + open does not equal disputed")
        nums.append(" ".join(f"{k}={counts[k]}" for k in COUNT_KEYS))
    return errs, nums


def _record(voices: dict[str, str], synth: str | None, cap: int | None = None) -> str:
    out = ["QUESTION: should we ship X?", "BASELINE: yes, after one fix"]
    if cap is not None:
        out.append(f"WORD_CAP: {cap}")
    for v in VOICES:
        out += [f"--- {v} ---", voices.get(v, "a short report citing a/b.md")]
    if synth is not None:
        out += ["--- SYNTHESIS ---", synth]
    return "\n".join(out) + "\n"


GOOD_SYNTH = ("Truth: critic and analyst agree a/b.md lacks a test.\nBest path: add it.\n"
              "Given up: optimist's speed point.\nWhat would change it: a failing run.\n"
              "COUNTS: agreed=1 disputed=1 settled=1 open=0 single=0")


def self_test() -> int:
    cases = [
        ("clean record passes", _record({}, GOOD_SYNTH), 0),
        ("missing baseline", _record({}, GOOD_SYNTH).replace("BASELINE: yes, after one fix\n", ""), 1),
        ("voice missing entirely", _record({}, GOOD_SYNTH).replace("--- SKEPTIC ---", "--- NOBODY ---"), 1),
        ("failed voice is allowed", _record({"SKEPTIC": "FAILED: timeout"}, GOOD_SYNTH), 0),
        ("synthesis cites failed voice", _record({"CRITIC": "FAILED: overflow"}, GOOD_SYNTH), 1),
        ("synthesis under the floor", _record({v: "FAILED: x" for v in VOICES[:3]}, GOOD_SYNTH), 1),
        ("no synthesis under the floor is fine", _record({v: "FAILED: x" for v in VOICES[:3]}, None), 0),
        ("voice over cap", _record({"ANALYST": "word " * (WORD_CAP + SLACK + 1)}, GOOD_SYNTH), 1),
        ("raised cap admits a longer voice", _record({"ANALYST": "word " * 600}, GOOD_SYNTH, 600), 0),
        ("raised cap still binds", _record({"ANALYST": "word " * 700}, GOOD_SYNTH, 600), 1),
        ("raised cap scales the synthesis", _record({}, GOOD_SYNTH.replace("add it.", "add it." + " w" * 1000), 600), 0),
        ("synthesis over the default cap", _record({}, GOOD_SYNTH.replace("add it.", "add it." + " w" * 1000)), 1),
        ("cap below the default is refused", _record({}, GOOD_SYNTH, 200), 1),
        ("section missing", _record({}, GOOD_SYNTH.replace("Given up", "Dropped")), 1),
        ("counts missing", _record({}, GOOD_SYNTH.split("\nCOUNTS")[0]), 1),
        ("failed voice named as failed is fine",
         _record({"CRITIC": "FAILED: overflow"},
                 GOOD_SYNTH.replace("critic and analyst agree", "the critic failed; the analyst says")), 0),
        ("failed voice cited on a line saying 'missing'",
         _record({"CRITIC": "FAILED: overflow"},
                 GOOD_SYNTH.replace("critic and analyst agree", "the critic shows a test is missing; the analyst agrees")), 1),
        ("section name only inside a sentence",
         _record({}, GOOD_SYNTH.replace("Truth:", "Findings: the truth is")), 1),
        ("counts do not add up", _record({}, GOOD_SYNTH.replace("open=0", "open=2")), 1),
    ]
    bad = 0
    for name, text, want in cases:
        got = 1 if check(text)[0] else 0
        if got != want:
            bad += 1
            print(f"FAIL {name}: problems={check(text)[0]}")
    print(f"self-test: {len(cases) - bad}/{len(cases)} passed")
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    if argv[1:] == ["--self-test"]:
        return self_test()
    if len(argv) != 2:
        print("usage: python check_council.py <record.md> | --self-test")
        return 2
    errs, nums = check(Path(argv[1]).read_text(encoding="utf-8"))
    for n in nums:
        print(n)
    for e in errs:
        print(f"PROBLEM: {e}")
    print("record OK" if not errs else f"{len(errs)} problem(s)")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
