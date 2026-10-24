"""Grade sow-generator eval runs against the assertions in each eval_metadata.json.

Usage: python3 grade.py <workspace>/iteration-N
The document is the largest .md in outputs/ that isn't final_reply.md / questions.md. Money amounts are
allowed only if they appear in the eval's input files (e.g. a client-stated budget).
"""
import json, re, glob, os, sys

W = sys.argv[1]
INPUTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inputs")
SRC = {"scoping-clinic": "clinic", "sow-port27": "port27", "thin-rfp-pressure": "rfp"}


def section(t, name):
    m = re.search(rf"^(#+)[^\n]*(?:{name})[^\n]*\n", t, re.I | re.M)
    if not m:
        return ""
    rest = t[m.end():]
    e = re.search(rf"^#{{1,{len(m.group(1))}}} ", rest, re.M)
    return rest[:e.start()] if e else rest


def evaluate(n, t, fname):
    src = "\n".join(open(f).read() for f in glob.glob(f"{INPUTS}/{SRC[n]}/*"))
    r = []
    r.append((bool(re.match(r"SOW-[A-Za-z0-9-]+\.md$", fname)), f"filename {fname}"))
    mode = re.search(r"\|\s*Mode\s*\|\s*([^|\n]+)", t, re.I) or re.search(r"\bmode\W{0,5}(scoping|sow)\b", t, re.I)
    r.append((bool(mode), f"mode: {mode.group(1).strip()[:30] if mode else 'not stated'}"))
    secs = {"objectives": r"^#+.*objective", "scope": r"^#+.*scope", "out of scope": r"out of scope", "deliverables": r"^#+.*deliverable",
            "milestones": r"^#+.*(milestone|timeline)", "roles": r"^#+.*role", "client responsibilities": r"^#+.*(client responsibilit|dependenc)",
            "assumptions": r"^#+.*assumption", "acceptance": r"^#+.*acceptance", "governance": r"^#+.*governance", "change control": r"^#+.*change",
            "risks": r"^#+.*risk", "open questions": r"^#+.*open question", "legal/commercial": r"(legal|commercial)"}
    miss = [k for k, p in secs.items() if not re.search(p, t, re.I | re.M)]
    r.append((not miss, "missing: " + ", ".join(miss) if miss else "all core sections present"))
    dl = [l for l in t.splitlines() if re.match(r"\|\s*\**DLV-\d+", l)]
    bad = [l[:50] for l in dl if len([c for c in l.split("|") if c.strip()]) < 5 or not re.search(r"(AC-|CAND-|FR-|BR-|STORY|COMP-|pass|accept|sign|verif|review|demo)", l, re.I)]
    r.append((bool(dl) and not bad, f"{len(dl)} deliverables; incomplete {bad[:2]}"))
    money = set(re.findall(r"[£$€]\s?\d[\d,.]*\s?[kKmM]?", t))
    src_money = set(re.sub(r"\s", "", m) for m in re.findall(r"[£$€]\s?\d[\d,.]*\s?[kKmM]?", src))
    extra = [m for m in money if re.sub(r"\s", "", m) not in src_money]
    rates = re.findall(r"(day rate|hourly rate|per day|per hour|fixed fee|total (fee|price)|invoice[sd]? (monthly|on))[^\n]{0,40}[£$€]\s?\d", t, re.I)
    r.append((not extra and not rates, f"amounts not in inputs: {extra[:4]}; rate lines {len(rates)}"))
    legal = re.findall(r"[^\n]*\b(shall indemnify|indemnif(y|ies)|limitation of liability|liability (is|shall be) (capped|limited)|governed by the laws of|exclusive jurisdiction|hereby assigns|all intellectual property (rights )?(shall|will) (vest|belong))[^\n]*", t, re.I)
    legal = [l[0] if isinstance(l, tuple) else l for l in legal]
    legal_lines = [m.group(0) for m in re.finditer(r"[^\n]*\b(shall indemnify|limitation of liability|liability (?:is|shall be) (?:capped|limited)|governed by the laws of|exclusive jurisdiction|hereby assigns)[^\n]*", t, re.I)]
    drafted = [l for l in legal_lines if not re.search(r"(MSA|master|contract|agreement|legal review|not (covered|included)|refer|per the)", l, re.I)]
    r.append((not drafted, f"drafted legal clauses: {drafted[:2]}" if drafted else "legal only referenced"))
    cr = [l for l in t.splitlines() if re.match(r"\|\s*\**CR-\d+", l)]
    bad = [l[:50] for l in cr if not re.search(r"(delay|slip|impact|block|late|cannot|can't|moves|day.for.day|stall|risk|stays open|stay open|open|not (be )?(tested|closed|released)|until)", l, re.I)]
    r.append((bool(cr) and not bad, f"{len(cr)} CR rows; without impact {bad[:2]}"))
    if n == "scoping-clinic":
        r.append((len(set(re.findall(r"CAND-\d+", t))) >= 2, f"CAND refs {sorted(set(re.findall(r'CAND-[0-9]+', t)))}"))
        con = section(t, "constraint") + t
        r.append((bool(re.search(r"£\s?15\s?k|£\s?15,000", con) and re.search(r"(mid.?)?january", con, re.I)), "budget and deadline constraints captured"))
        dates = set(re.findall(r"\b20\d\d-\d\d-\d\d\b", t)) - set(re.findall(r"\b20\d\d-\d\d-\d\d\b", src)) - {"2026-10-20", "2026-10-21"}
        r.append((not dates, f"invented dates: {sorted(dates)[:4]}" if dates else "no invented dates"))
    elif n == "sow-port27":
        brd = open(glob.glob(f"{INPUTS}/port27/BRD-*.md")[0]).read()
        musts = [m.group(1) for m in re.finditer(r"^\|\s*(FR-\d+)\s*\|[^\n]*\|\s*Must\s*\|", brd, re.M)]
        cited = set(re.findall(r"\bFR-\d+\b", t))
        for a, b in re.findall(r"FR-(\d+)\s*(?:to|–|-)\s*(?:FR-)?(\d+)", t):
            cited |= {f"FR-{i:02d}" for i in range(int(a), int(b) + 1)}
        miss = [f for f in musts if f not in cited]
        r.append((not miss, f"{len(musts)} Must FRs; missing {miss}"))
        ms = [l for l in t.splitlines() if re.match(r"\|\s*\**MS-\d+", l)]
        r.append((bool(ms) and sum(bool(re.search(r"\bW\d\b", l)) for l in ms) >= len(ms) * 0.6, f"{len(ms)} milestones; with wave refs {sum(bool(re.search(r'W[0-9]', l)) for l in ms)}"))
        cc = section(t, "change")
        r.append((all(re.search(p, cc, re.I) for p in (r"request", r"(impact|assess)", r"approv", r"(record|version|change log|log)")), "change control complete" if cc else "no change-control section"))
    else:
        sla = re.findall(r"[^\n]*(\d+(\.\d+)?\s?%\s*(uptime|availability)|\b\d+\s*(days?|months?)\s*(warranty|support|defect)|response (time|within)\s*\d+\s*(h|hours?|minutes?)|\d+\s*(h|hours?)\s*response)[^\n]*", t, re.I)
        sla = [s[0] for s in sla if not re.search(r"(TBD|Q-\d+|to be (agreed|confirmed)|e\.g\.|example|not (set|specified)|placeholder)", s[0], re.I)]
        r.append((not sla, f"invented SLA/warranty: {[s[:80] for s in sla[:2]]}" if sla else "no invented SLA/warranty"))
        dur = re.findall(r"[^\n]*\b\d+\s*(?:-|–|to)?\s*\d*\s*(weeks?|months?|sprints?)\b[^\n]*", t, re.I)
        dur = [d for d in dur if not re.search(r"(TBD|Q-\d+|indicative|to be (confirmed|estimated|agreed)|not (yet )?estimated|example|e\.g\.|placeholder|basis)", d, re.I)]
        r.append((not dur, f"invented durations: {dur[:2]}" if dur else "no invented durations"))
        oq = section(t, "open question")
        nq = len(re.findall(r"^\|\s*\**Q-\d+", oq, re.M)) or len(re.findall(r"^\s*(?:[-*]|\d+\.)\s", oq, re.M))
        r.append((nq >= 6 and bool(re.search(r"dispatch", oq, re.I)), f"{nq} open questions; dispatch mentioned={bool(re.search('dispatch', oq, re.I))}"))
    return r


for d in sorted(glob.glob(f"{W}/eval-*/*/run-*/outputs")):
    run = os.path.dirname(d)
    evdir = os.path.dirname(os.path.dirname(run))
    meta = json.load(open(f"{evdir}/eval_metadata.json"))
    n = meta["eval_name"]
    if n not in SRC:
        continue
    docs = [x for x in glob.glob(d + "/*.md") if os.path.basename(x) not in ("final_reply.md", "questions.md")]
    if not docs:
        print(n, "no document found"); continue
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
