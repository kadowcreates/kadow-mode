#!/usr/bin/env python3
"""Session-close inventory, read from the transcript and the trees, never from recall.

Close reports drift when the agent lists what it touched from memory or a compaction
summary: a repo it forgot, a version checked days earlier, a job it never saw finish. This
prints, from a Claude Code transcript (.jsonl):
  - every git repo the session worked in (entry cwd, `cd`, `git -C`, edited files), with
    branch, ahead/behind, uncommitted files and stashes, measured now;
  - hosts it reached over ssh (their trees are not measured here: check them by hand);
  - background jobs with no completion notice;
  - sentences in its own replies that point at future work.
The close report pastes this output; every "checked clean" line cites it.

usage: python inventory.py <transcript.jsonl>      python inventory.py --self-test
"""
import json, os, re, subprocess, sys

PROMISE = re.compile(r"\b(I['’]ll|I will|I['’]m going to|next I|follow-up|pending|once .{0,40}"
                     r"(?:runs|lands|finishes|deploys)|after (?:the )?deploy)\b", re.I)
DIRS = re.compile(r"(?:\bcd|\bgit\s+-C|--cwd)\s+(\"[^\"]+\"|'[^']+'|[^\s;&|]+)")
SSH = re.compile(r"(?:^|[;&|(]\s*)ssh\s+(?:-\S+\s+)*([A-Za-z][\w.@-]*)", re.M)  # at a command start


def native(p):
    """Git Bash /c/x and ~ to a path this OS opens."""
    p = os.path.expanduser(p.strip("\"'"))
    m = re.match(r"^/([a-zA-Z])/(.*)", p)
    return f"{m.group(1)}:/{m.group(2)}" if m and os.name == "nt" else p


def git(root, *args):
    r = subprocess.run(["git", "-C", root, *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def read(path):
    dirs, hosts, started, done, promises = set(), set(), {}, set(), []
    for line in open(path, encoding="utf-8", errors="replace"):
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if ev.get("cwd"):
            dirs.add(ev["cwd"])
        content = (ev.get("message") or {}).get("content")
        done.update(re.findall(r"<tool-use-id>([^<]+)</tool-use-id>", line))
        for b in content if isinstance(content, list) else []:
            if not isinstance(b, dict):
                continue
            if b.get("type") == "tool_use":
                inp = b.get("input") or {}
                cmd = inp.get("command") or ""
                dirs.update(native(d) for d in DIRS.findall(cmd))
                hosts.update(h for h in SSH.findall(cmd) if not h.startswith("-"))
                if inp.get("file_path") and b.get("name") in ("Edit", "Write", "NotebookEdit"):
                    dirs.add(os.path.dirname(native(inp["file_path"])))
                if inp.get("run_in_background"):
                    started[b.get("id")] = inp.get("description") or cmd[:80]
            elif b.get("type") == "text" and ev.get("type") == "assistant":
                for s in re.split(r"(?<=[.!?])\s+|\n+", b.get("text") or ""):
                    if PROMISE.search(s):
                        promises.append(s.strip()[:160])
    return dirs, hosts, {k: v for k, v in started.items() if k not in done}, promises


def repos(dirs):
    out = {}
    for d in dirs:
        root = os.path.isdir(d) and git(d, "rev-parse", "--show-toplevel")
        if root and root not in out:
            st = git(root, "status", "--porcelain=v1", "-b") or ""
            lines = st.splitlines()
            out[root] = (lines[0][3:] if lines else "?", len(lines) - 1,
                         len((git(root, "stash", "list") or "").splitlines()))
    return out


def report(path):
    dirs, hosts, open_jobs, promises = read(path)
    rs = repos(dirs)
    print("## Repos worked in (measured now)")
    for root, (branch, dirty, stash) in sorted(rs.items()):
        flag = " **UNBACKED**" if dirty or stash or "ahead" in branch else ""
        print(f"- {root}: {branch}; {dirty} uncommitted, {stash} stashed{flag}")
    print("## Hosts reached over ssh (not measured: check their trees)")
    print("\n".join(f"- {h}" for h in sorted(hosts)) or "- none")
    print("## Background jobs with no completion notice")
    print("\n".join(f"- {k}: {v}" for k, v in open_jobs.items()) or "- none")
    print(f"## Future-work sentences in replies ({len(promises)}; last 20)")
    print("\n".join(f"- {p}" for p in promises[-20:]) or "- none")
    return 0


def self_test():
    import tempfile
    tmp = tempfile.mkdtemp()
    repo = os.path.join(tmp, "r")
    os.makedirs(repo)
    for a in (["init", "-q"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q",
                                "--allow-empty", "-m", "x"]):
        subprocess.run(["git", "-C", repo, *a], check=True)
    open(os.path.join(repo, "dirty.txt"), "w").close()
    tr = os.path.join(tmp, "t.jsonl")
    rows = [{"type": "user", "cwd": tmp},
            {"type": "assistant", "message": {"content": [
                {"type": "tool_use", "id": "a", "name": "Bash",
                 "input": {"command": f"git -C {repo} status; ssh box 'ls'; for c in ssh scp; do :; done"}},
                {"type": "tool_use", "id": "b", "name": "Bash",
                 "input": {"command": "sleep 9", "run_in_background": True, "description": "wait"}},
                {"type": "tool_use", "id": "c", "name": "Bash",
                 "input": {"command": "sleep 1", "run_in_background": True}},
                {"type": "text", "text": "Done. I'll check the deploy tomorrow."}]}},
            {"type": "user", "message": {"content": "<tool-use-id>c</tool-use-id> completed"}}]
    with open(tr, "w", encoding="utf-8") as fh:
        fh.write("\n".join(json.dumps(r) for r in rows))
    dirs, hosts, open_jobs, promises = read(tr)
    rs = repos(dirs)
    checks = {
        "repo found from git -C": any(os.path.samefile(r, repo) for r in rs),
        "dirty file counted": any(v[1] == 1 for v in rs.values()),
        "non-repo cwd skipped": len(rs) == 1,
        "ssh host listed": hosts == {"box"},
        "unfinished job listed": list(open_jobs) == ["b"],
        "promise found": promises == ["I'll check the deploy tomorrow."],
        "git bash path": native("/c/x") == ("c:/x" if os.name == "nt" else "/c/x"),
    }
    bad = [k for k, ok in checks.items() if not ok]
    print("\n".join(f"FAIL {k}" for k in bad) or f"inventory self-test: {len(checks)}/{len(checks)} passed")
    return 1 if bad else 0


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        raise SystemExit(self_test())
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    raise SystemExit(report(sys.argv[1]))
