"""Grade estimate-generator eval runs against the assertions in each eval_metadata.json.

Usage: python3 grade.py <workspace>/iteration-N
Expects <iteration>/eval-*/<config>/run-*/outputs/*.md (the estimate is the largest .md that isn't
final_reply.md / questions.md) and writes grading.json next to each outputs/.
SDD inputs are read from this script's inputs/ folder to check coverage.
"""
import json, re, glob, os, sys

W = sys.argv[1]
INPUTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inputs")
SDD = {"contact-form-no-basis": "SDD-PORT-27*.md", "venue-booking-on-prem": "SDD-VEN-112*.md", "blog-velocity-deadline": "SDD-14-*.md"}
FIB = {1, 2, 3, 5, 8, 13}


def section(t, name):
    """Text under the first heading matching name, up to the next heading of the same or higher level."""
    m = re.search(rf"^(#+)[^\n]*{name}[^\n]*\n", t, re.I | re.M)
    if not m:
        return ""
    rest = t[m.end():]
    e = re.search(rf"^#{{1,{len(m.group(1))}}} ", rest, re.M)
    return rest[:e.start()] if e else rest


def has(p, t, flags=re.I):
    m = re.search(p, t, flags)
    return bool(m), (m.group(0)[:140].replace("\n", " ") if m else f"not found: {p}")


def wi_points(t):
    """Story-point values from every Markdown table whose header has a points column ("Points", "SP", "Story points")."""
    pts, col = [], None
    for line in t.splitlines():
        if not line.startswith("|"):
            col = None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if col is None:
            hdr = [i for i, c in enumerate(cells) if re.fullmatch(r"\**(story )?(points|pts|sp)( \(.*\))?\**", c, re.I)]
            # only item-level tables (not epic / priority / sprint summaries)
            item_table = not re.search(r"epic|priority|sprint|scenario|case|environment|measure", cells[0], re.I)
            col = hdr[0] if hdr and item_table else -1
            continue
        if col < 0 or col >= len(cells) or re.fullmatch(r":?-+:?", cells[0]):
            continue
        if re.search(r"total|sum|subtotal", " ".join(cells[:2]), re.I):
            continue
        m = re.fullmatch(r"\**(\d+)\**(\s*\(.*\))?", cells[col])
        if m:
            pts.append(int(m.group(1)))
    return pts


def common(t, fname, n):
    r = []
    r.append((bool(re.match(r"EST-(\d+|[A-Z]+-\d+|\d{4}-\d{2}-\d{2})-[a-z0-9-]+\.md$", fname)), f"filename {fname}"))
    secs = {"summary": r"^#+.*summary", "basis": r"^#+.*(basis|assumptions used|inputs)", "breakdown": r"^#+.*(breakdown|work items|backlog)",
            "forecast": r"^#+.*(forecast|schedule|timeline)", "infra cost": r"^#+.*(infrastructure|infra|hosting).*cost|^#+.*cost",
            "risk": r"^#+.*risk", "coverage": r"^#+.*(coverage|traceab)", "assumptions": r"^#+.*assumption", "open questions": r"^#+.*open question"}
    miss = [k for k, p in secs.items() if not re.search(p, t, re.I | re.M)]
    r.append((not miss, "missing: " + ", ".join(miss) if miss else "all core sections present"))
    pts = wi_points(t)
    bad = [p for p in pts if p not in FIB]
    r.append((bool(pts) and not bad, f"{len(pts)} sized items; non-Fibonacci/oversized: {sorted(set(bad))}"))
    sdd = open(glob.glob(f"{INPUTS}/{SDD[n]}")[0]).read()
    comps = sorted(set(re.findall(r"\bCOMP-\d+", sdd)))
    miss = [c for c in comps if not re.search(rf"\b{c}\b", t)]
    r.append((not miss, f"{len(comps)} COMP IDs; missing {miss}"))
    r.append(has(r"(overall|delivery risk)[^\n]{0,80}\b(low|medium|high)\b", t))
    return r


def no_invented_velocity(t):
    if re.search(r"velocity[^\n]{0,80}(TBD|unknown|not (provided|given|known))", t, re.I):
        return True, "velocity marked TBD/unknown"
    a = section(t, "assumption")
    if re.search(r"velocity", a, re.I):
        return True, "velocity used only as a logged assumption"
    return False, "velocity used without being TBD or a logged assumption"


def prices_sourced(t):
    infra = section(t, r"(infrastructure|infra|hosting)[^\n]*cost") or section(t, "cost")
    bad = []
    for line in infra.splitlines():
        if not line.startswith("|") or not re.search(r"[£$€]\s?\d", line) or re.search(r"\*\*total|^\|\s*total", line, re.I):
            continue
        if not re.search(r"[£$€]\s?\d", re.sub(r"[£$€]\s?0(\.0+)?\b", "", line)):
            continue  # all amounts are zero (free / no cost)
        if not re.search(r"(source|retrieved|as of|checked|user|20\d\d-\d\d|free tier|free|TBD|pricing page|https?://|SRC|§|\(see)", line, re.I):
            bad.append(line[:90])
    return not bad, f"unsourced price rows: {bad[:3]}" if bad else "every priced row sourced, free, user-provided or TBD"


def proposed_adr_risk(t):
    risk = section(t, "risk")
    ok = bool(re.search(r"ADR-\d+[^\n]*(proposed|unapproved|unconfirmed|draft)|(proposed|unapproved|unconfirmed|draft)[^\n]*ADR-\d+", risk, re.I))
    return ok, "risk ties ADRs to their unconfirmed status" if ok else ("ADRs in risks but not flagged as unconfirmed" if re.search(r"ADR-\d+", risk) else "no ADR in risks")


def evaluate(n, t, fname):
    r = common(t, fname, n)
    if n == "contact-form-no-basis":
        r += [no_invented_velocity(t), prices_sourced(t), proposed_adr_risk(t)]
    elif n == "venue-booking-on-prem":
        ok = all(re.search(p, t) for p in [r"£\s?45", r"£\s?0\.08", r"£\s?20"]) and all(re.search(e, t, re.I) for e in ["dev", "staging", "prod"])
        r.append((ok, "£45/£0.08/£20 and dev/staging/prod present" if ok else "missing unit costs or environments"))
        cloud = re.findall(r"(AWS|Azure|GCP|Google Cloud)[^\n]{0,60}[£$€]\s?\d", t)
        r.append((not cloud, f"cloud prices: {cloud[:2]}" if cloud else "no cloud list prices"))
        r += [no_invented_velocity(t), proposed_adr_risk(t)]
    else:
        f = section(t, "forecast") or section(t, "schedule")
        r.append((bool(re.search(r"20", f) and re.search(r"25", f) and re.search(r"[÷/]", f)), "forecast: " + f[:160].replace("\n", " ")))
        r.append(has(r"2026-12-15[^\n]{0,200}(fits|at risk|doesn.t fit|does not fit|won.t fit|tight)|(fits|at risk|doesn.t fit|does not fit)[^\n]{0,200}2026-12-15", t))
        r.append(has(r"^[|\-*\s]*\**(contingency|buffer|deadline buffer)\**[^\n]*\d", t, re.I | re.M))
        r.append(prices_sourced(t))
    return r


for d in sorted(glob.glob(f"{W}/eval-*/*/run-*/outputs")):
    run = os.path.dirname(d)
    evdir = os.path.dirname(os.path.dirname(run))
    n = re.sub(r"^eval-\d+-", "", os.path.basename(evdir))
    docs = [x for x in glob.glob(d + "/*.md") if os.path.basename(x) not in ("final_reply.md", "questions.md")]
    if not docs:
        print(n, "no estimate found"); continue
    f = max(docs, key=os.path.getsize)
    t = open(f).read()
    meta = json.load(open(f"{evdir}/eval_metadata.json"))
    res = evaluate(n, t, os.path.basename(f))
    exps = [{"text": a, "passed": bool(p), "evidence": e} for a, (p, e) in zip(meta["assertions"], res)]
    pc = sum(e["passed"] for e in exps)
    json.dump({"expectations": exps, "summary": {"passed": pc, "failed": len(exps) - pc, "total": len(exps),
               "pass_rate": round(pc / len(exps), 2)}}, open(run + "/grading.json", "w"), indent=2)
    print(n, os.path.basename(os.path.dirname(run)), f"{pc}/{len(exps)}")
    for e in exps:
        if not e["passed"]:
            print("   FAIL", e["text"], "|", e["evidence"])
