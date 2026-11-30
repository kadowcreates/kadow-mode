#!/usr/bin/env python3
"""Break each rule on purpose and require the suite to notice.

    python mutate.py mutations.json     # exit 0 only when every mutation is caught or explained
    python mutate.py --self-test

Reading a suite cannot tell you which of its cases carry weight. Removing a rule and
watching the suite stay green can. mutations.json is written by hand:

    {
      "root": ".",                         # project folder, relative to this file
      "suite": ["python", "-m", "pytest", "-q"],
      "caught_exit": [1],                  # exit codes that mean "tests failed"
      "mutations": [
        {"file": "app/auth.py", "label": "expired token refused",
         "find": "    if token.expired:", "replace": "    if False:"},
        {"file": "app/auth.py", "label": "audit log line", "find": "    log(event)",
         "replace": "    pass", "survives_because": "logging is checked by the nightly job",
         "case": "def test_audit_log", "case_file": "tests/test_nightly.py"}
      ]
    }

The rules:
1. Each mutation names the exact source text of one rule. A generated mutation cannot
   witness its subject's absence: delete the rule and its probe disappears with it.
2. Text that does not occur exactly once is a failure, never a skip. A reworked rule
   makes this go red until the mutation is re-pointed.
3. The verdict is the suite's exit code, run on a mutated copy of the project. Only a
   code in caught_exit is a catch: pytest's 2 to 5 mean it graded nothing. A Python
   mutant that does not parse is refused before the suite runs, because it would fail
   every suite for a reason other than the rule.
4. A survivor may carry a reason, but the reason must cite a case: text that occurs
   exactly once in case_file, which must not be the mutated file. Green with no such
   case does not mean redundant; it means untested. The harness proves the citation
   exists and is unambiguous, not that the case covers the rule: a reviewer reads it.
"""
import contextlib
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKIP = shutil.ignore_patterns(".git", "__pycache__", "node_modules", ".venv", "venv")


def run_suite(cmd: list[str], cwd: Path) -> int:
    return subprocess.run(cmd, cwd=cwd, stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL).returncode


def mutate(spec_path: Path) -> int:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    root = (spec_path.parent / spec.get("root", ".")).resolve()
    cmd, caught_exit = spec["suite"], spec.get("caught_exit", [1])
    if not caught_exit or 0 in caught_exit:
        print("caught_exit must list failure codes only: 0 there scores every survivor as a catch")
        return 1
    rc = run_suite(cmd, root)
    if rc != 0:
        print(f"baseline suite exits {rc}, not 0: every result under it would mean nothing")
        return 1
    bad = survived = 0
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "p"
        shutil.copytree(root, work, ignore=SKIP)
        for m in spec["mutations"]:
            label, target = m["label"], work / m["file"]
            src = target.read_text(encoding="utf-8")
            # Overlapping matches count too: str.count would call "aa" in "aaa" unique.
            n = len(re.findall(f"(?={re.escape(m['find'])})", src)) if m["find"] else 0
            if n != 1:
                print(f"FAIL  {label}: text found {n} times, need exactly 1; re-point it")
                bad += 1
                continue
            new = src.replace(m["find"], m["replace"])
            if target.suffix == ".py":
                try:
                    compile(new, str(target), "exec")
                except (SyntaxError, ValueError) as e:   # ValueError: a null byte
                    # A mutant that does not parse fails every suite: a catch for the
                    # wrong reason, scored as a right one.
                    print(f"FAIL  {label}: the mutant does not parse ({e}); fix the replacement")
                    bad += 1
                    continue
            target.write_text(new, encoding="utf-8")
            try:
                mrc = run_suite(cmd, work)
            finally:
                target.write_text(src, encoding="utf-8")
            if mrc in caught_exit:
                print(f"ok    {label}: caught (exit {mrc})")
            elif mrc != 0:
                print(f"FAIL  {label}: suite exited {mrc}, which is not a catch; it graded nothing")
                bad += 1
            elif "survives_because" in m and cited(root, m):
                print(f"ok    {label}: survives, because {m['survives_because']}")
            elif "survives_because" in m:
                print(f"FAIL  {label}: reason cites {m.get('case')!r}, which is not exactly once "
                      f"in {m.get('case_file')}, or that file is the one mutated")
                bad += 1
            else:
                print(f"FAIL  {label}: SURVIVED; no case notices this rule is gone")
                survived += 1
    print(f"\n{len(spec['mutations'])} mutations, {survived} survived, {bad} failed to grade")
    return 1 if survived or bad else 0


def cited(root: Path, m: dict) -> bool:
    f = root / m.get("case_file", "")
    if not m.get("case") or not f.is_file() or f.resolve() == (root / m["file"]).resolve():
        return False
    return f.read_text(encoding="utf-8").count(m["case"]) == 1


def self_test() -> int:
    """Each case pins its exit code AND the reason it prints: three of these rules once
    survived their own mutation because a different rule produced the same exit code."""
    module = "def allowed(age):\n    if age < 18:\n        return False\n    return True\n"
    test = ("from m import allowed\nimport sys\n"
            "sys.exit(0 if (allowed(30) and not allowed(10)) else 1)\n")
    survivor = {"find": "    return True", "replace": "    return 1"}
    cases = [
        ("caught", {"find": "    if age < 18:", "replace": "    if False:"}, 0, "caught (exit 1)"),
        ("text missing", {"find": "    if age < 21:", "replace": "    if False:"}, 1, "found 0 times"),
        ("survivor", survivor, 1, "SURVIVED"),
        ("survivor with a real citation", dict(survivor, survives_because="truthy",
         case="allowed(30)", case_file="t.py"), 0, "survives, because truthy"),
        ("survivor citing nothing", dict(survivor, survives_because="truthy",
         case="allowed(99)", case_file="t.py"), 1, "not exactly once"),
        ("survivor citing one letter", dict(survivor, survives_because="truthy",
         case="s", case_file="t.py"), 1, "not exactly once"),
        ("survivor citing the mutated file", dict(survivor, survives_because="truthy",
         case="def allowed", case_file="m.py"), 1, "the one mutated"),
        # Seven spaces sit once, by str.count, in the eight-space indent, but twice overlapping.
        ("overlapping text is not unique", {"find": " " * 7, "replace": ""}, 1, "found 2 times"),
        ("an exit outside caught_exit graded nothing",
         {"find": "        return False", "replace": "        raise SystemExit(2)"}, 1, "graded nothing"),
        ("a mutant that does not parse is not a catch",
         {"find": "def allowed(age):", "replace": "def allowed(age:"}, 1, "does not parse"),
    ]
    bad = 0

    def run(p: Path, spec: dict) -> tuple[int, str]:
        (p / "spec.json").write_text(json.dumps(spec), encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = mutate(p / "spec.json")
        return rc, out.getvalue()

    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        (p / "m.py").write_text(module, encoding="utf-8")
        (p / "t.py").write_text(test, encoding="utf-8")
        for name, mut, want, text in cases:
            got, out = run(p, {"suite": [sys.executable, "t.py"],
                               "mutations": [dict(mut, file="m.py", label="case")]})
            if got != want or text not in out:
                bad += 1
                print(f"FAIL {name}: exit {got} (want {want}), output lacks {text!r}")
        (p / "m.py").write_text(module.replace("< 18", "< 0"), encoding="utf-8")
        got, out = run(p, {"suite": [sys.executable, "t.py"], "mutations": [
            dict(cases[0][1], file="m.py", label="x")]})
        if got != 1 or "baseline" not in out:
            bad += 1
            print("FAIL red baseline is refused")
        (p / "m.py").write_text(module, encoding="utf-8")
        got, out = run(p, {"suite": [sys.executable, "t.py"], "caught_exit": [0, 1],
                           "mutations": [dict(survivor, file="m.py", label="x")]})
        if got != 1 or "failure codes only" not in out:
            bad += 1
            print("FAIL caught_exit with 0 is refused")
    print(f"self-test: {len(cases) + 2 - bad}/{len(cases) + 2} passed")
    return 1 if bad else 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        sys.exit(self_test())
    if len(sys.argv) != 2:
        sys.exit("usage: python mutate.py <mutations.json> | --self-test")
    sys.exit(mutate(Path(sys.argv[1])))
