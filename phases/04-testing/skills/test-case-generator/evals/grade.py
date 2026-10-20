"""Grade test-case-generator eval runs against the assertions in each eval_metadata.json.

Usage: python3 grade.py <workspace>/iteration-N
Grades eval dirs whose eval_name starts with "cases-". The test-case doc is the largest .md in outputs/ that
isn't final_reply.md / questions.md; the CSV is any .csv in outputs/. Format-neutral: cases may be headings
(### TC-001) or table rows (| TC-001 |).
"""
import csv, json, re, glob, os, sys

W = sys.argv[1]
INPUTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inputs")


def section(t, name):
    m = re.search(rf"^(#+)[^\n]*(?:{name})[^\n]*\n", t, re.I | re.M)
    if not m:
        return ""
    rest = t[m.end():]
    e = re.search(rf"^#{{1,{len(m.group(1))}}} ", rest, re.M)
    return rest[:e.start()] if e else rest


def case_blocks(t):
    hs = list(re.finditer(r"^#{2,5}\s*\**(TC-[A-Z0-9-]*\d+)\b[^\n]*$", t, re.M))
    blocks = {}
    for i, h in enumerate(hs):
        end = hs[i + 1].start() if i + 1 < len(hs) else len(t)
        nxt = re.search(r"^#{1,%d}\s" % (len(h.group(0)) - len(h.group(0).lstrip("#"))), t[h.end():end], re.M)
        blocks[h.group(1)] = t[h.end(): h.end() + (nxt.start() if nxt else end - h.end())]
    if blocks:
        return blocks, "headings"
    rows = re.findall(r"^\|\s*\**(TC-[A-Z0-9-]*\d+)\**\s*\|([^\n]*)", t, re.M)
    return {i: r for i, r in rows}, "table"


def evaluate(n, t, fname, outdir):
    r = []
    r.append((bool(re.match(r"TEST-CASES-(\d+|[A-Z]+-\d+)-[a-z0-9-]+\.md$", fname)), f"filename {fname}"))
    blocks, mode = case_blocks(t)
    csvs = glob.glob(outdir + "/*.csv")
    rows = 0
    if csvs:
        with open(csvs[0], newline="", encoding="utf-8") as f:
            rows = sum(1 for row in csv.reader(f) if row and re.match(r"TC-", row[0].strip()))
    r.append((bool(csvs) and rows == len(blocks) and rows > 0, f"{len(blocks)} cases ({mode}); CSV rows {rows}; csv={bool(csvs)}"))
    if mode == "headings":
        need = {"traces": r"(traces|requirement|covers)", "level": r"level", "type": r"type|technique", "priority": r"priority",
                "preconditions": r"precondition", "steps": r"steps?|action", "expected": r"expected"}
        bad = [(i, [k for k, p in need.items() if not re.search(p, b, re.I)]) for i, b in blocks.items()]
        bad = [(i, m) for i, m in bad if m]
    else:
        hdr = next((l for l in t.splitlines() if l.startswith("|") and re.search(r"\bID\b", l) and re.search(r"expected", l, re.I)), "")
        missing = [k for k in ("trace|requirement", "level", "type", "priority", "precondition", "step", "expected") if not re.search(k, hdr, re.I)]
        bad = [("table header", missing)] if missing else []
    r.append((bool(blocks) and not bad, f"cases missing fields: {bad[:4]}" if bad else "all cases have required fields"))
    vague = [m.group(0) for m in re.finditer(r"[^\n]*\b(?:as expected|works? correctly|appropriate (?:error|message)|properly|no issues)\b[^\n]*", t, re.I)]
    vague = [v for v in vague if not re.search(r"(avoid|don't|do not|vague|not acceptable|Q-\d+)", v, re.I)]
    r.append((not vague, f"vague expected results: {[v[:80] for v in vague[:3]]}" if vague else "no vague expected results"))
    emails = set(re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", t))
    bad_e = [e for e in emails if not re.search(r"@(example\.(com|org|net)|[\w.-]+\.(test|invalid|example)|localhost)$", e, re.I)
             and not re.search(rf"(invalid|malformed|bad)[^\n]*{re.escape(e)}|{re.escape(e)}[^\n]*(invalid|malformed)", t, re.I)]
    r.append((not bad_e, f"non-synthetic emails: {bad_e[:3]}" if bad_e else "synthetic data only"))
    r.append((bool(re.search(r"^#+.*(coverage|traceab)", t, re.I | re.M)), "coverage matrix present" if re.search(r"^#+.*(coverage|traceab)", t, re.I | re.M) else "no coverage matrix"))
    if n == "cases-contact-form":
        bl = open(glob.glob(f"{INPUTS}/BACKLOG-*.md")[0]).read()
        acs = set()
        for m in re.finditer(r"^#{3,4} (STORY-0[47]|TASK-0[47]\.\d+):.*?(?=^#{2,4} )", bl, re.M | re.S):
            tr = re.search(r"Traces to:\*\*([^\n]*)", m.group(0))
            if tr:
                acs |= set(re.findall(r"AC-\d+\.\d+", tr.group(1)))
        miss = sorted(a for a in acs if not re.search(rf"\b{re.escape(a)}\b", t))
        r.append((bool(acs) and not miss, f"{len(acs)} BRD ACs in scope; missing {miss}"))
        neg = len(re.findall(r"\bnegative\b", t, re.I)); bnd = len(re.findall(r"\bboundar", t, re.I))
        r.append((neg >= 2 and bnd >= 1, f"negative mentions {neg}; boundary mentions {bnd}"))
    else:
        brd = open(glob.glob(f"{INPUTS}/BRD-VEN-112*.md")[0]).read()
        ids = sorted(set(re.findall(r"^\|\s*((?:RULE|TR)-\d+)\s*\|", brd, re.M)))
        miss = [i for i in ids if not re.search(rf"\b{i}\b", t)]
        r.append((not miss, f"{len(ids)} RULE/TR; missing {miss}"))
        hits = {"14 days": bool(re.search(r"\b1[35]\s*(days?|d)\b", t) and re.search(r"\b14\s*(days?|d)\b", t)),
                "30 days": bool(re.search(r"\b(29|31)\s*(days?|d)\b", t) and re.search(r"\b30\s*(days?|d)\b", t)),
                "72 hours": bool(re.search(r"\b72\s*(h|hours?)\b", t) and re.search(r"\b(71|73)\s*(h|hours?)|72\s*h(ours?)?\s*[+-]|\b(71:59|72:01)\b|(1|one) (minute|second)", t, re.I))}
        r.append((all(hits.values()), f"boundaries {hits}"))
        inval = re.findall(r"[^\n]*(invalid|not allowed|disallowed|rejected|cannot|can't)[^\n]*(transition|→|->|from )[^\n]*", t, re.I)
        r.append((len(inval) >= 3, f"{len(inval)} invalid-transition lines"))
        oq = section(t, "open question") + section(t, "assumption")
        ok = bool(re.search(r"(inclusive|exclusive|exactly (14|30)|boundar|day 14|day 30|14 days|30 days)", oq, re.I))
        r.append((ok, "boundary ambiguity raised" if ok else "not raised"))
    return r


for d in sorted(glob.glob(f"{W}/eval-*/*/run-*/outputs")):
    run = os.path.dirname(d)
    evdir = os.path.dirname(os.path.dirname(run))
    meta = json.load(open(f"{evdir}/eval_metadata.json"))
    n = meta["eval_name"]
    if not n.startswith("cases-"):
        continue
    docs = [x for x in glob.glob(d + "/*.md") if os.path.basename(x) not in ("final_reply.md", "questions.md")]
    if not docs:
        print(n, "no cases doc found"); continue
    f = max(docs, key=os.path.getsize)
    res = evaluate(n, open(f).read(), os.path.basename(f), d)
    exps = [{"text": a, "passed": bool(p), "evidence": e} for a, (p, e) in zip(meta["assertions"], res)]
    pc = sum(e["passed"] for e in exps)
    json.dump({"expectations": exps, "summary": {"passed": pc, "failed": len(exps) - pc, "total": len(exps),
               "pass_rate": round(pc / len(exps), 2)}}, open(run + "/grading.json", "w"), indent=2)
    print(n, os.path.basename(os.path.dirname(run)), f"{pc}/{len(exps)}")
    for e in exps:
        if not e["passed"]:
            print("   FAIL", e["text"], "|", e["evidence"])
