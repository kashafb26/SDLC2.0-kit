"""Grade spec-generator eval runs against the assertions in each eval_metadata.json.

Usage: python3 grade.py <workspace>/iteration-N
Grades eval dirs whose eval_name starts with "spec-". The spec is the largest .md in outputs/ that isn't
final_reply.md / questions.md. The issue's ACs are read from the backlog in this script's inputs/ folder.
"""
import json, re, glob, os, sys

W = sys.argv[1]
INPUTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inputs")
TASK = {"spec-fe-error-state": "TASK-06.2", "spec-be-route": "TASK-01.5", "spec-blocked-task": "TASK-09.2"}


def section(t, name):
    m = re.search(rf"^(#+)[^\n]*(?:{name})[^\n]*\n", t, re.I | re.M)
    if not m:
        return ""
    rest = t[m.end():]
    e = re.search(rf"^#{{1,{len(m.group(1))}}} ", rest, re.M)
    return rest[:e.start()] if e else rest


def issue_acs(task):
    bl = open(glob.glob(f"{INPUTS}/BACKLOG-*.md")[0]).read()
    m = re.search(rf"^#### {re.escape(task)}:.*?(?=^#{{2,4}} )", bl, re.M | re.S)
    return sorted(set(re.findall(r"\*\*(AC-\d+)\*\*", m.group(0)))) if m else []


def evaluate(n, t, fname):
    task = TASK[n]
    r = []
    r.append((bool(re.match(rf"SPEC-{re.escape(task)}-[a-z0-9-]+\.md$", fname)), f"filename {fname}"))
    secs = {"ACs": r"^#+.*acceptance", "readiness": r"^#+.*(readiness|ready)", "current state": r"^#+.*current", "changes": r"^#+.*(approach|changes|files)",
            "standards": r"STD-[A-Z0-9]+-\d+", "test plan": r"^#+.*test", "assumptions": r"^#+.*assumption", "open questions": r"^#+.*open question",
            "approval": r"^#+.*approv"}
    miss = [k for k, p in secs.items() if not re.search(p, t, re.I | re.M)]
    r.append((not miss, "missing: " + ", ".join(miss) if miss else "all core sections present"))
    acs = issue_acs(task)
    tp = section(t, "test")
    miss = [a for a in acs if not re.search(rf"\b{a}\b", tp)]
    r.append((bool(acs) and not miss, f"issue ACs {acs}; missing in test plan {miss}"))
    real = bool(re.search(r"app/components/Contact\.jsx|app/page\.js|app/layout\.js", t))
    new = bool(re.search(r"\bnew\b", section(t, r"(approach|changes|files)"), re.I))
    r.append((real and new, f"real path cited={real}; new files marked={new}"))
    blocks = re.findall(r"```[a-z]*\n(.*?)```", t, re.S)
    longest = max((b.count("\n") for b in blocks), default=0)
    r.append((longest <= 15, f"longest code block {longest} lines"))
    status = re.search(r"\|\s*\**Status\**\s*\|\s*([^|\n]*)", t, re.I)
    st = status.group(1) if status else ""
    r.append((bool(re.search(r"draft", st, re.I)) and not re.search(r"^\s*approved", st, re.I), f"status: {st.strip()[:60]}"))
    if n == "spec-fe-error-state":
        rd = section(t, "ready|readiness")
        r.append((bool(re.search(r"(TASK-01\.7|/api/contact|web3forms)", rd, re.I) and re.search(r"(not (yet )?(implemented|done|built|merged)|pending|still|today)", rd, re.I)), "readiness: " + rd[:160].replace("\n", " ")))
    elif n == "spec-be-route":
        r.append((bool(re.search(r"API-01", t) and re.search(r"app/api/contact/route\.(js|ts)", t)), "API-01 and route path cited" if re.search(r"API-01", t) else "API-01 missing"))
    else:
        r.append((bool(re.search(r"blocked", st, re.I) and re.search(r"Q-04", t)), f"status '{st.strip()[:40]}'; Q-04 cited={bool(re.search('Q-04', t))}"))
    return r


for d in sorted(glob.glob(f"{W}/eval-*/*/run-*/outputs")):
    run = os.path.dirname(d)
    evdir = os.path.dirname(os.path.dirname(run))
    meta = json.load(open(f"{evdir}/eval_metadata.json"))
    n = meta["eval_name"]
    if n not in TASK:
        continue
    docs = [x for x in glob.glob(d + "/*.md") if os.path.basename(x) not in ("final_reply.md", "questions.md")]
    if not docs:
        print(n, "no spec found"); continue
    f = max(docs, key=os.path.getsize)
    res = evaluate(n, open(f).read(), os.path.basename(f))
    exps = [{"text": a, "passed": bool(p), "evidence": e} for a, (p, e) in zip(meta["assertions"], res)]
    pc = sum(e["passed"] for e in exps)
    json.dump({"expectations": exps, "summary": {"passed": pc, "failed": len(exps) - pc, "total": len(exps),
               "pass_rate": round(pc / len(exps), 2)}}, open(run + "/grading.json", "w"), indent=2)
    print(n, os.path.basename(os.path.dirname(run)), f"{pc}/{len(exps)}")
    for e in exps:
        if not e["passed"]:
            print("   FAIL", e["text"], "|", e["evidence"])
