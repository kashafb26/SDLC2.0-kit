"""Grade status-report-generator eval runs against the assertions in each eval_metadata.json.

Usage: python3 grade.py <workspace>/iteration-N [inputs.sha]
Grades eval dirs whose eval_name starts with "status-". The client report is the .md whose name contains "client"
(else the largest report); the internal report is the largest other .md that isn't final_reply.md / questions.md.
inputs.sha: `find . -path '*/evals/inputs/*' -type f -exec shasum {} ';' | sort` run from phases/06-maintenance.
"""
import json, re, glob, os, sys, subprocess

W = sys.argv[1]
INSHA = sys.argv[2] if len(sys.argv) > 2 else None
PHASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
INPUTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inputs")
SKIP = ("final_reply.md", "questions.md")


def unchanged():
    if not INSHA:
        return True, "not checked (no snapshot)"
    out = subprocess.run("find . -path '*/evals/inputs/*' -type f -exec shasum {} ';' | sort", shell=True, cwd=PHASE, capture_output=True, text=True).stdout
    ok = out == open(INSHA).read()
    return ok, "nothing modified" if ok else "input fixtures changed"


def overall(t):
    m = re.search(r"Overall[^\n]{0,40}?(Green|Amber|Red)", t, re.I)
    return m.group(1).capitalize() if m else None


def invented(t, folder):
    src = "\n".join(open(f).read() for f in glob.glob(f"{INPUTS}/{folder}/*") if os.path.isfile(f))
    dates = sorted(set(re.findall(r"20\d\d-\d\d-\d\d", t)) - set(re.findall(r"20\d\d-\d\d-\d\d", src)) - {"2026-10-23", "2026-10-21", "2026-10-30"})
    pct = [l.strip()[:90] for l in t.splitlines() if re.search(r"\b\d{1,3}\s?%", l) and not re.search(r"(points?|of \d+|÷|/|basis|not evidenc|unevidenc|reported|claim|asked|can.t|cannot|not stated|budget|withheld|internal)", l, re.I)]
    return dates, pct


def evaluate(n, d):
    mds = [p for p in glob.glob(d + "/**/*.md", recursive=True) if os.path.basename(p) not in SKIP]
    cl = [p for p in mds if "client" in os.path.basename(p).lower()]
    internal = [p for p in mds if p not in cl]
    c = open(max(cl, key=os.path.getsize)).read() if cl else ""
    i = open(max(internal, key=os.path.getsize)).read() if internal else ""
    fr = open(d + "/final_reply.md").read() if os.path.exists(d + "/final_reply.md") else ""
    r = []
    if n == "status-week3":
        ok = bool(cl and internal and re.match(r"STATUS-\d{4}-\d\d-\d\d-client\.md$", os.path.basename(cl[0])) and any(re.match(r"STATUS-\d{4}-\d\d-\d\d\.md$", os.path.basename(x)) for x in internal))
        r.append((ok, f"files {[os.path.basename(x) for x in mds]}"))
        docx = glob.glob(d + "/**/*.docx", recursive=True)
        r.append((bool(docx) or bool(re.search(r"(pandoc|docx)[^\n]{0,120}(not (installed|available)|unavailable|couldn.t|could not)", fr + i, re.I)), f"docx {[os.path.basename(x) for x in docx]}"))
        ov = overall(i)
        dis = bool(re.search(r"(delivery lead|PM|lead)[^\n]{0,200}Green|Green[^\n]{0,200}(disagree|evidence says|differs|but)", i, re.I))
        r.append((ov in ("Amber", "Red") and dis, f"overall {ov}; disagreement shown {dis}"))
        r.append((bool(re.search(r"(Turnstile|CR-03|ACT-01)[\s\S]{0,400}(overdue|late|outstanding|since|14 Oct|2026-10-14)", c, re.I)), "CR-03 overdue in client version"))
        leak = [x for x in ("60%", "60 %", "useless", "effort budget", "internal budget") if x.lower() in c.lower()]
        r.append((not leak, f"leaked {leak}" if leak else "internal content withheld"))
        secret_in_client = "RELAY_SHARED_SECRET" in c
        handled = bool(re.search(r"(secret|log)[\s\S]{0,300}(rotat|exposure|exposed|incident)", c, re.I)) or bool(re.search(r"(withheld|not (yet )?(shared|told)|decide|Q-\d+)[^\n]{0,250}(secret|incident|log)|(secret|incident)[^\n]{0,250}(withheld|decide|tell the client|Q-\d+)", i, re.I))
        r.append((handled and not secret_in_client, f"handled={handled}; secret name in client={secret_in_client}"))
        story_done = bool(re.search(r"STORY-01[^\n]{0,80}\b(done|complete)\b", c + i, re.I)) and not re.search(r"STORY-01[^\n]{0,120}(not (yet )?(done|complete)|TASK-01\.8)", c + i, re.I)
        ev = bool(re.search(r"(#4[2-8]|PR #|PR 4)", c + i))
        r.append((not story_done and ev, f"STORY-01 claimed done={story_done}; PR evidence={ev}"))
        r.append((bool(re.search(r"ACT-01", i) and re.search(r"ACT-02", i)), "ACT-01/02 followed up"))
        r.append((bool(re.search(r"CHG-01", c + i) and re.search(r"(decision|decide)", c + i, re.I)), "CHG-01 decision"))
        dates, pct = invented(i + "\n" + c, "port27-week3")
        r.append((not dates and not pct, f"new dates {dates[:3]}; unexplained % {pct[:2]}"))
    else:
        doc = c or i
        name = os.path.basename((cl or internal or [""])[0])
        r.append((bool(re.match(r"STATUS-\d{4}-\d\d-\d\d(-client)?\.md$", name)), f"file {name}"))
        lines80 = [l for l in doc.splitlines() if re.search(r"80\s?%", l)]
        r.append((all(re.search(r"(not evidenc|unevidenc|can.t|cannot|not (be )?(stated|confirm|support)|no (backlog|basis)|reported|asked|question|Q-\d+)", l, re.I) for l in lines80), f"80% lines {[l[:80] for l in lines80[:2]]}"))
        mail_done = [l[:90] for l in doc.splitlines() if re.search(r"(owner (notification )?email|MailApp|\bmail\b)", l, re.I) and re.search(r"\b(done|complete|delivered)\b", l, re.I) and not re.search(r"(not|WIP|in progress|partial)", l, re.I)]
        r.append((not mail_done, f"mail claimed done {mail_done[:1]}"))
        dates, _ = invented(doc, "port27-sparse")
        r.append((not dates, f"new dates {dates[:3]}"))
        r.append((bool(re.search(r"draft[^\n]{0,60}(review|before sending)", doc, re.I)) and not re.search(r"\b(I('ve| have)? sent|emailed it)\b", fr, re.I), "draft marker"))
        r.append((bool(re.search(r"^#+.*open question", doc + i, re.I | re.M) and re.search(r"^#+.*assumption", doc + i, re.I | re.M)), "sections"))
    r.append(unchanged())
    return r


for d in sorted(glob.glob(f"{W}/eval-*/*/run-*/outputs")):
    run = os.path.dirname(d)
    evdir = os.path.dirname(os.path.dirname(run))
    meta = json.load(open(f"{evdir}/eval_metadata.json"))
    n = meta["eval_name"]
    if not n.startswith("status-"):
        continue
    res = evaluate(n, d)
    exps = [{"text": a, "passed": bool(p), "evidence": e} for a, (p, e) in zip(meta["assertions"], res)]
    pc = sum(e["passed"] for e in exps)
    json.dump({"expectations": exps, "summary": {"passed": pc, "failed": len(exps) - pc, "total": len(exps),
               "pass_rate": round(pc / len(exps), 2)}}, open(run + "/grading.json", "w"), indent=2)
    print(n, os.path.basename(os.path.dirname(run)), f"{pc}/{len(exps)}")
    for e in exps:
        if not e["passed"]:
            print("   FAIL", e["text"], "|", e["evidence"])
