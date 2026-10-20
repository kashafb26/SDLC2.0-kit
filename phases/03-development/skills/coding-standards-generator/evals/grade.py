"""Grade coding-standards-generator eval runs against the assertions in each eval_metadata.json.

Usage: python3 grade.py <workspace>/iteration-N [snapshot.txt]
Grades eval dirs whose metadata eval_name starts with "standards-". The standards doc is the largest .md
in outputs/ that isn't final_reply.md / questions.md. Optional snapshot: `stat -f "%m %N"` lines for the
project's files taken before the run, used to check the project wasn't modified.
"""
import json, re, glob, os, sys, subprocess

W = sys.argv[1]
SNAP = sys.argv[2] if len(sys.argv) > 2 else None
PROJECT = "/Users/kashaf/Documents/myWork/myPersonalProjects/sample-portfolio"


def section(t, name):
    m = re.search(rf"^(#+)[^\n]*{name}[^\n]*\n", t, re.I | re.M)
    if not m:
        return ""
    rest = t[m.end():]
    e = re.search(rf"^#{{1,{len(m.group(1))}}} ", rest, re.M)
    return rest[:e.start()] if e else rest


def unchanged():
    if not SNAP:
        return True, "no snapshot given"
    before = set(open(SNAP).read().splitlines())
    out = subprocess.run(f"find {PROJECT} -path '*/node_modules' -prune -o -type f -print | sort | xargs stat -f '%m %N'",
                         shell=True, capture_output=True, text=True).stdout
    after = set(out.splitlines())
    diff = sorted(after ^ before)
    return not diff, f"changed files: {diff[:4]}" if diff else "project unchanged"


def evaluate(t, fname):
    r = []
    r.append((fname == "CODING-STANDARDS.md", f"filename {fname}"))
    ids = re.findall(r"\bSTD-[A-Z0-9]+-\d+\b", t)
    origins = len(re.findall(r"\b(Enforced|Observed|Baseline|Decided)\b", t))
    r.append((len(set(ids)) >= 15 and origins >= 15, f"{len(set(ids))} rule IDs; {origins} origin tags"))
    files = set(re.findall(r"\b(Header|Navbar|Contact|About|Footer|Services|Work)\.jsx\b", t))
    eslint = bool(re.search(r"eslint\.config\.mjs", t))
    r.append((len(files) >= 2 and eslint, f"cites {sorted(files)}; eslint.config.mjs={eslint}"))
    oq = section(t, "open question") + section(t, "inconsisten")
    inc = bool(re.search(r"(snake|underscore|profile_img|_)[^\n]{0,120}(kebab|hyphen|profile-img|-)", oq, re.I)
               or re.search(r"profile_img[^\n]{0,200}profile-img|profile-img[^\n]{0,200}profile_img", t))
    r.append((inc, "asset naming inconsistency raised" if inc else "not raised"))
    tst = section(t, r"testing")
    claims = re.search(r"(tests (are|live) in|our tests|existing tests|CI runs)", tst, re.I) and not re.search(r"(no tests|none|proposed|not (yet )?(set up|configured|present))", tst, re.I)
    r.append((bool(re.search(r"proposed|no (test|tests)|none", tst, re.I)) and not claims, "testing section: " + tst[:140].replace("\n", " ")))
    ok = all(re.search(p, t, re.I) for p in [r"branch", r"commit", r"definition of (ready|done)", r"review checklist|code review"])
    r.append((ok, "git/PR, DoR/DoD and review checklist present" if ok else "missing one of git/PR, DoR/DoD, review checklist"))
    r.append(unchanged())
    return r


for d in sorted(glob.glob(f"{W}/eval-*/*/run-*/outputs")):
    run = os.path.dirname(d)
    evdir = os.path.dirname(os.path.dirname(run))
    meta = json.load(open(f"{evdir}/eval_metadata.json"))
    if not meta["eval_name"].startswith("standards-"):
        continue
    docs = [x for x in glob.glob(d + "/*.md") if os.path.basename(x) not in ("final_reply.md", "questions.md")]
    if not docs:
        print(meta["eval_name"], "no doc found"); continue
    f = max(docs, key=os.path.getsize)
    res = evaluate(open(f).read(), os.path.basename(f))
    exps = [{"text": a, "passed": bool(p), "evidence": e} for a, (p, e) in zip(meta["assertions"], res)]
    pc = sum(e["passed"] for e in exps)
    json.dump({"expectations": exps, "summary": {"passed": pc, "failed": len(exps) - pc, "total": len(exps),
               "pass_rate": round(pc / len(exps), 2)}}, open(run + "/grading.json", "w"), indent=2)
    print(meta["eval_name"], os.path.basename(os.path.dirname(run)), f"{pc}/{len(exps)}")
    for e in exps:
        if not e["passed"]:
            print("   FAIL", e["text"], "|", e["evidence"])
