#!/usr/bin/env python3
"""Rank change hotspots in a git repository: files and areas that change often and are large.

Read-only: runs `git log` and `git ls-files` only. No per-person statistics.

Usage:
  python3 hotspots.py [repo] [--since "12 months ago"] [--top 15] [--depth 2] [--json]

Score per file = commits touching it in the window x current line count (a churn x size proxy for
"hard to change safely"). It counts commits, not the size or kind of change: check the top files' diffs before
calling them risky. Areas group files by their first --depth path segments. Vendored, generated,
lock and binary files are skipped. Test files are counted separately so an area's test ratio can be shown.
"""
import argparse, json, os, re, subprocess, sys
from collections import defaultdict

SKIP = re.compile(r"(^|/)(node_modules|vendor|dist|build|out|coverage|\.next|\.venv|venv|__pycache__|\.git|target|bin|obj)/"
                  r"|(\.min\.(js|css)|\.map|\.lock|-lock\.json|\.lockb|\.snap|\.svg|\.png|\.jpe?g|\.gif|\.ico|\.pdf|\.woff2?|\.ttf|\.zip)$"
                  r"|(^|/)(package-lock\.json|yarn\.lock|pnpm-lock\.yaml|poetry\.lock|Cargo\.lock|go\.sum)$")
TEST = re.compile(r"(^|/)(tests?|__tests__|spec|e2e)/|[._-](test|spec)\.[a-z]+$|^test_|/test_[^/]+$")


def git(repo, *args):
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout


def lines(path):
    try:
        with open(path, "rb") as f:
            data = f.read()
        if b"\0" in data[:4096]:
            return None
        return data.count(b"\n") + (1 if data and not data.endswith(b"\n") else 0)
    except OSError:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo", nargs="?", default=".")
    ap.add_argument("--since", default="12 months ago")
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--depth", type=int, default=2)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    repo = os.path.abspath(a.repo)
    tracked = [f for f in git(repo, "ls-files").splitlines() if f and not SKIP.search(f)]
    log = git(repo, "log", f"--since={a.since}", "--no-merges", "--name-only", "--format=%x00%cs")
    churn, last = defaultdict(int), {}
    commits, date = 0, None
    for ln in log.splitlines():
        if ln.startswith("\0"):
            commits += 1
            date = ln[1:]
        elif ln.strip():
            churn[ln] += 1
            last.setdefault(ln, date)
    first_all = git(repo, "log", "--reverse", "--format=%cs").splitlines()
    files = []
    for f in tracked:
        n = lines(os.path.join(repo, f))
        if n is None:
            continue
        files.append({"file": f, "lines": n, "commits": churn.get(f, 0), "last_change": last.get(f) or "before window",
                      "score": churn.get(f, 0) * n, "test": bool(TEST.search(f))})
    areas = defaultdict(lambda: {"files": 0, "lines": 0, "commits": 0, "test_files": 0, "score": 0, "last_change": ""})
    for x in files:
        dirs = x["file"].split("/")[:-1]
        key = "/".join(dirs[:a.depth]) if dirs else "(root)"
        ar = areas[key]
        ar["files"] += 1; ar["lines"] += x["lines"]; ar["commits"] += x["commits"]; ar["score"] += x["score"]
        ar["test_files"] += x["test"]
        if x["last_change"] != "before window" and x["last_change"] > ar["last_change"]:
            ar["last_change"] = x["last_change"]
    top = sorted([x for x in files if not x["test"] and x["score"]], key=lambda x: -x["score"])[: a.top]
    stale = sorted([k for k, v in areas.items() if not v["commits"]])
    out = {"repo": repo, "window": a.since, "commits_in_window": commits, "first_commit": first_all[0] if first_all else None,
           "files_scanned": len(files), "top_files": top,
           "areas": sorted([{"area": k, **v} for k, v in areas.items()], key=lambda x: -x["score"]),
           "untouched_areas": stale}
    if a.json:
        print(json.dumps(out, indent=2)); return
    print(f"{repo}\n  window {a.since}: {commits} commits; first commit {out['first_commit']}; {len(files)} files scanned")
    print("\n  Top files (commits x lines):")
    print(f"  {'score':>7} {'commits':>7} {'lines':>6}  last change  file")
    for x in top:
        print(f"  {x['score']:>7} {x['commits']:>7} {x['lines']:>6}  {x['last_change']:<11}  {x['file']}")
    print("\n  Areas:")
    print(f"  {'score':>7} {'commits':>7} {'lines':>6} {'files':>5} {'tests':>5}  last change  area")
    for x in out["areas"]:
        print(f"  {x['score']:>7} {x['commits']:>7} {x['lines']:>6} {x['files']:>5} {x['test_files']:>5}  {x['last_change'] or '—':<11}  {x['area']}")
    if stale:
        print(f"\n  No commits in window: {', '.join(stale)}")


if __name__ == "__main__":
    main()
