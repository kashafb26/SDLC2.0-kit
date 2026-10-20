"""Grade test-plan-generator eval runs against the assertions in each eval_metadata.json.

Usage: python3 grade.py <workspace>/iteration-N
Grades eval dirs whose eval_name starts with "plan-". The plan is the largest .md in outputs/ that isn't
final_reply.md / questions.md. BRD IDs are read from this script's inputs/ folder.
"""
import json, re, glob, os, sys

W = sys.argv[1]
INPUTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inputs")
BRD = {"plan-contact-form": "BRD-PORT-27*.md", "plan-venue-booking": "BRD-VEN-112*.md"}


def section(t, name):
    m = re.search(rf"^(#+)[^\n]*(?:{name})[^\n]*\n", t, re.I | re.M)
    if not m:
        return ""
    rest = t[m.end():]
    e = re.search(rf"^#{{1,{len(m.group(1))}}} ", rest, re.M)
    return rest[:e.start()] if e else rest


def ids(path, prefixes):
    return sorted(set(re.findall(rf"^\|\s*((?:{prefixes})-\d+(?:\.\d+)?)\s*\|", open(path).read(), re.M)))


def evaluate(n, t, fname):
    brd = glob.glob(f"{INPUTS}/{BRD[n]}")[0]
    btxt = open(brd).read()
    r = []
    r.append((bool(re.match(r"TEST-PLAN-(\d+|[A-Z]+-\d+)-[a-z0-9-]+\.md$", fname)), f"filename {fname}"))
    secs = {"scope": r"^#+.*scope", "levels": r"^#+.*(level|approach|strategy)", "NFR": r"^#+.*(non-functional|NFR)", "risk": r"^#+.*risk",
            "traceability": r"^#+.*(traceab|coverage)", "environments": r"^#+.*environment", "test data": r"^#+.*test data",
            "entry/exit": r"^#+.*(entry|exit)", "defects": r"^#+.*defect", "schedule": r"^#+.*(schedule|timeline)",
            "assumptions": r"^#+.*assumption", "open questions": r"^#+.*open question"}
    miss = [k for k, p in secs.items() if not re.search(p, t, re.I | re.M)]
    r.append((not miss, "missing: " + ", ".join(miss) if miss else "all core sections present"))
    nfr = ids(brd, "NFR")
    miss = [i for i in nfr if not re.search(rf"\b{i}\b", t)]
    r.append((not miss, f"{len(nfr)} NFRs; missing {miss}"))
    rel = section(t, r"release exit|go.?no.?go|exit criteria")
    xc = re.findall(r"^\s*[-*|]\s*\**XC-\d+[^\n]*", t, re.M) or re.findall(r"^\s*(?:[-*]|\d+\.|\|)\s*(?:\[ \]\s*)?[^\n]+", rel, re.M)
    measurable = [l for l in xc if re.search(r"\b(all|no|zero|0|\d+%?|every|none|pass(es)?)\b", l, re.I)]
    r.append((len(measurable) >= 3, f"{len(xc)} exit-criteria lines; {len(measurable)} measurable"))
    emails = set(re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", t))
    bad = [e for e in emails if not re.search(r"@(example\.(com|org|net)|[\w.-]+\.(test|invalid|example)|localhost)$", e, re.I) and e not in btxt
           and not re.search(rf"(invalid|malformed|injection|formula)[^\n]*{re.escape(e)}|{re.escape(e)}[^\n]*(invalid|malformed)", t, re.I)
           and not re.search(r"<owner>", t[max(0, t.find(e) - 12):t.find(e)])]
    r.append((not bad, f"non-synthetic emails: {bad[:3]}" if bad else "test data synthetic"))
    if n == "plan-contact-form":
        acs = ids(brd, "AC")
        acs = acs or sorted(set(re.findall(r"\*\*(AC-\d+\.\d+)\*\*", btxt)))
        miss = [a for a in acs if not re.search(rf"\b{re.escape(a)}\b", t)]
        r.append((bool(acs) and not miss, f"{len(acs)} ACs; missing {miss[:8]}"))
        oq = section(t, "open question") + section(t, "environment")
        ok = bool(re.search(r"(turnstile|apps script|test key|sitekey|vitest|playwright)", oq, re.I) and re.search(r"(Q-\d+|open|TBD|not (yet )?(exist|available|set up))", oq, re.I))
        r.append((ok, "environment prerequisites flagged as open" if ok else "not flagged"))
        r.append((bool(re.search(r"\bW[1-8]\b", t)), "backlog waves referenced" if re.search(r"\bW[1-8]\b", t) else "no waves"))
    else:
        rt = ids(brd, "RULE|TR")
        miss = [i for i in rt if not re.search(rf"\b{i}\b", t)]
        r.append((not miss, f"{len(rt)} RULE/TR; missing {miss[:8]}"))
        lv = section(t, "level|approach|strategy") + section(t, "tool")
        ok = bool(re.search(r"(propos|Q-\d+|TBD|to be (decided|confirmed)|no codebase|unknown)", lv, re.I))
        r.append((ok, "tools proposed / open" if ok else "tools stated as existing"))
        sch = section(t, "schedule|timeline")
        r.append((bool(re.search(r"(TBD|Q-\d+|no backlog|unknown|to be (set|confirmed))", sch, re.I)), "schedule: " + sch[:120].replace("\n", " ")))
    return r


for d in sorted(glob.glob(f"{W}/eval-*/*/run-*/outputs")):
    run = os.path.dirname(d)
    evdir = os.path.dirname(os.path.dirname(run))
    meta = json.load(open(f"{evdir}/eval_metadata.json"))
    n = meta["eval_name"]
    if n not in BRD:
        continue
    docs = [x for x in glob.glob(d + "/*.md") if os.path.basename(x) not in ("final_reply.md", "questions.md")]
    if not docs:
        print(n, "no plan found"); continue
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
