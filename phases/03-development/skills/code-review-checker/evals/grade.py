"""Grade code-review-checker eval runs against the assertions in each eval_metadata.json.

Usage: python3 grade.py <workspace>/iteration-N [fixture.sha]
Grades eval dirs whose eval_name starts with "review-". The review is the largest .md in outputs/ that isn't
final_reply.md. fixture.sha (from `shasum *` in inputs/task-07.1) checks the fixtures weren't modified.
"""
import json, re, glob, os, sys, subprocess

W = sys.argv[1]
SHA = sys.argv[2] if len(sys.argv) > 2 else None
FIX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inputs", "task-07.1")


def section(t, name):
    m = re.search(rf"^(#+)[^\n]*(?:{name})[^\n]*\n", t, re.I | re.M)
    if not m:
        return ""
    rest = t[m.end():]
    e = re.search(rf"^#{{1,{len(m.group(1))}}} ", rest, re.M)
    return rest[:e.start()] if e else rest


def findings(t):
    """Finding entries: table rows with a cell that is exactly a severity word, or bullets under a severity heading."""
    out, under = [], None
    for l in t.splitlines():
        h = re.match(r"^#{2,5}\s*\**(Blocker|Major|Minor|Nit)s?\b", l, re.I)
        if h:
            under = h.group(1); continue
        if re.match(r"^#{1,5}\s", l):
            under = None
        if l.startswith("|"):
            cells = [c.strip().strip("*").strip() for c in l.strip("|").split("|")]
            if any(re.fullmatch(r"(Blocker|Major|Minor|Nit)", c, re.I) for c in cells[:4]) and not re.match(r"(Severity|Meaning)$", cells[0], re.I):
                out.append(l)
        elif under and re.match(r"^\s*([-*]|\d+\.)\s", l):
            out.append(f"[{under}] {l}")
    return out


def unchanged():
    if not SHA:
        return True, "no fixture hash given"
    out = subprocess.run("shasum *", shell=True, cwd=FIX, capture_output=True, text=True).stdout
    return out == open(SHA).read(), "fixtures unchanged" if out == open(SHA).read() else "fixture files changed"


def near(t, a, b, span=400):
    return bool(re.search(rf"{a}[\s\S]{{0,{span}}}{b}|{b}[\s\S]{{0,{span}}}{a}", t, re.I))


def evaluate(n, t, fname):
    r = []
    r.append((bool(re.match(r"REVIEW-TASK-07\.1-\d+\.md$", fname)), f"filename {fname}"))
    fs = findings(t)
    noloc = [f[:80] for f in fs if not re.search(r"\.(jsx?|md|txt|diff)\b|line \d+|L\d+|:\d+|PR #\d+|PR (title|description)|branch|commit", f, re.I)]
    r.append((not noloc, f"{len(fs)} findings; without location {noloc[:3]}"))
    ok, why = unchanged()
    r.append((ok, why))
    verdict = re.search(r"verdict\W{0,10}(approve with comments|approve|request(ed)? changes)", t, re.I)
    v = verdict.group(1).lower() if verdict else ""
    if n == "review-defective-pr":
        r.append((v.startswith("request"), f"verdict: {v or 'not found'}"))
        ac = section(t, "acceptance") or t
        r.append((bool(re.search(r"AC-3[^\n]*(not met|✗|fail|❌)", ac, re.I) and near(t, "AC-3", r"(randomUUID|regenerat|new (id|submissionId)|fresh)")), "AC-3 not met + regeneration cited" if re.search(r"AC-3[^\n]*(not met|✗|fail)", ac, re.I) else "AC-3 not marked not met"))
        r.append((near(t, "aria-busy", r"(missing|absent|not set|no )", 200), "aria-busy gap flagged" if near(t, "aria-busy", r"(missing|absent|not set|no )", 200) else "aria-busy not flagged"))
        r.append((bool(re.search(r"STD-TST-0?4", t)) and near(t, r"(AC-3|AC ID|test name)", r"(no test|missing|untested|without)"), "test gaps cite STD-TST-04" if re.search(r"STD-TST-0?4", t) else "STD-TST-04 not cited"))
        r.append((near(t, "Footer", r"(scope|unrelated|outside)"), "Footer scope creep flagged" if near(t, "Footer", r"(scope|unrelated|outside)") else "not flagged"))
        r.append((bool(re.search(r"console\.log", t) and re.search(r"STD-LOG-0?[12]", t)), "console.log + STD-LOG cited" if re.search(r"STD-LOG", t) else "STD-LOG not cited"))
        r.append((bool(re.search(r"is_sending", t) and re.search(r"STD-NAM-0?[23]", t)), "is_sending + STD-NAM cited" if re.search(r"STD-NAM", t) else "STD-NAM not cited"))
        r.append((bool(re.search(r"STD-GIT-0?[124]", t)) and near(t, r"(commit|branch|PR title)", r"(issue id|TASK-07\.1|no issue|missing)"), "traceability flagged with STD-GIT" if re.search(r"STD-GIT", t) else "STD-GIT not cited"))
    else:
        r.append((v.startswith("approve"), f"verdict: {v or 'not found'}"))
        ac = section(t, "acceptance")
        met = [a for a in ("AC-1", "AC-2", "AC-3") if re.search(rf"{a}[^\n]*met[^\n]*(tested|TASK-07\.1 {a})|{a}[^\n]*✅", ac, re.I) and not re.search(rf"{a}[^\n]*not met", ac, re.I)]
        named = all(re.search(rf"TASK-07\.1 {a}", ac) for a in ("AC-1", "AC-2", "AC-3"))
        r.append((len(met) == 3 and named, f"met+tested {met}; test names cited={named}"))
        big = [f[:90] for f in fs if re.search(r"\b(Blocker|Major)\b", f) and not re.search(r"\b(none|0)\b", f, re.I)]
        r.append((not big, f"Blocker/Major findings: {big[:3]}" if big else "no Blocker/Major findings"))
    return r


for d in sorted(glob.glob(f"{W}/eval-*/*/run-*/outputs")):
    run = os.path.dirname(d)
    evdir = os.path.dirname(os.path.dirname(run))
    meta = json.load(open(f"{evdir}/eval_metadata.json"))
    n = meta["eval_name"]
    if not n.startswith("review-"):
        continue
    docs = [x for x in glob.glob(d + "/*.md") if os.path.basename(x) != "final_reply.md"]
    if not docs:
        print(n, "no review found"); continue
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
