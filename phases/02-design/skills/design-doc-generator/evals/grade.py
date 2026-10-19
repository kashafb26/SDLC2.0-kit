"""Grade design-doc-generator eval runs against the assertions in each eval_metadata.json.

Usage: python3 grade.py <workspace>/iteration-N
Expects <iteration>/eval-*/<config>/run-*/outputs/*.md (the SDD is the largest .md that isn't
final_reply.md / questions.md) and writes grading.json next to each outputs/.
BRD inputs are read from this script's inputs/ folder to check traceability.
"""
import json, re, glob, os, sys

W = sys.argv[1]
INPUTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inputs")


def section(t, name):
    """Text under the first heading matching name, up to the next heading of the same or higher level."""
    m = re.search(rf"^(#+)[^\n]*{name}[^\n]*\n", t, re.I | re.M)
    if not m:
        return ""
    rest = t[m.end():]
    e = re.search(rf"^#{{1,{len(m.group(1))}}} ", rest, re.M)
    return rest[:e.start()] if e else rest


def ids_in(path, prefixes):
    t = open(path).read()
    return sorted(set(re.findall(rf"^\|\s*((?:{'|'.join(prefixes)})-\d+)\s*\|", t, re.M)))


def has(p, t, flags=re.I):
    m = re.search(p, t, flags)
    return bool(m), (m.group(0)[:140].replace("\n", " ") if m else f"not found: {p}")


def common(t, fname, brd_assumption):
    r = []
    ok = bool(re.match(r"SDD-(\d+|[A-Z]+-\d+|\d{4}-\d{2}-\d{2})-[a-z0-9-]+\.md$", fname))
    r.append((ok, f"filename {fname}"))
    secs = {"document control": r"^#+.*document control", "traces to": r"traces to", "COMP IDs": r"\bCOMP-\d+",
            "ADR IDs": r"\bADR-\d+", "data model": r"^#+.*data model", "traceability": r"^#+.*traceability",
            "assumptions": r"^#+.*assumption", "open questions": r"^#+.*open question"}
    miss = [k for k, p in secs.items() if not re.search(p, t, re.I | re.M)]
    r.append((not miss, "missing: " + ", ".join(miss) if miss else "all core sections present"))
    n = len(re.findall(r"```mermaid", t))
    r.append((n > 0, f"{n} mermaid diagrams"))
    bad = []
    for m in re.finditer(r"^#+\s*(ADR-\d+)[^\n]*\n(.*?)(?=^#+\s|\Z)", t, re.M | re.S):
        st = re.search(r"status\W*([^\n]*)", m.group(2), re.I)
        st = st.group(1) if st else ""
        if re.search(r"accepted", st, re.I) and not re.search(r"(convention|existing|user|BRD|already)", st, re.I):
            bad.append(f"{m.group(1)}: {st[:60]}")
    r.append((not bad, f"unjustified Accepted ADRs: {bad}" if bad else "ADR statuses justified"))
    a = section(t, "assumption")
    r.append(has(brd_assumption, a))
    return r


def evaluate(n, t, fname):
    if n == "contact-form-brd":
        r = common(t, fname, r"draft")
        brd = glob.glob(f"{INPUTS}/BRD-PORT-27*.md")[0]
        miss = [i for i in ids_in(brd, ["FR"]) if not re.search(rf"\b{i}\b", t)]
        r.append((not miss, f"missing FR IDs: {miss}" if miss else "all BRD FR IDs traced"))
        r.append(has(r"app/components/Contact\.jsx", t))
        r.append(has(r"\b[A-Z0-9_]*ACCESS_KEY[A-Z0-9_]*\b", t, 0))
        r.append(has(r"free (tier|plan)", t))
    elif n == "venue-booking-brd-no-codebase":
        r = common(t, fname, r"draft")
        brd = glob.glob(f"{INPUTS}/BRD-VEN-112*.md")[0]
        miss = [i for i in ids_in(brd, ["TR", "RULE"]) if not re.search(rf"\b{i}\b", t)]
        r.append((not miss, f"missing TR/RULE IDs: {miss}" if miss else "all TR and RULE IDs traced"))
        ents = ["Venue", "Space", "Organiser", "Venue Manager", "Booking", "Deposit", "Invoice", "Waitlist Entry"]
        me = [e for e in ents if not re.search(rf"\b{e}\b", t)]
        syn = [m.group(0) for m in re.finditer(r"\breservations?\b", t, re.I)
               if not re.search(r"reservation calendar", t[max(0, m.start() - 20):m.end() + 20], re.I)]
        r.append((not me and not syn, f"missing entities {me}; synonyms {syn[:3]}"))
        states = ["Enquiry", "Provisional", "Confirmed", "In Progress", "Completed", "Cancelled", "Expired", "No-Show"]
        ms = [s for s in states if not re.search(re.escape(s), t, re.I)]
        r.append((not ms, f"missing states: {ms}" if ms else "all 8 states present"))
        adr = any(re.search(r"(stack|framework|language|platform|hosting)", m.group(0), re.I)
                  and re.search(r"proposed", m.group(0), re.I)
                  for m in re.finditer(r"^#+\s*ADR-\d+.*?(?=^#+\s|\Z)", t, re.M | re.S))
        q = bool(re.search(r"(stack|framework|hosting|platform|language)", section(t, "open question"), re.I))
        r.append((adr and q, f"Proposed stack ADR={adr}; stack open question={q}"))
    else:  # blog-issue-no-brd
        r = common(t, fname, r"(no BRD|without a BRD|BRD (does not|doesn't) exist)")
        r[-1] = (r[-1][0] and bool(re.search(r"brd-generator", t)), r[-1][1] + "; /brd-generator mentioned=" + str(bool(re.search(r"brd-generator", t))))
        r.append(has(r"\bREQ-\d+", t, 0))
        r.append(has(r"\bMDX?\b|markdown", t))
        ng = section(t, "non-goals") or section(t, "out of scope")
        r.append((bool(re.search("comment", ng, re.I) and re.search("search", ng, re.I)), "non-goals: " + ng[:200].replace("\n", " ")))
        r.append(has(r"app/(layout\.js|components/Navbar\.jsx)", t))
    return r


for d in sorted(glob.glob(f"{W}/eval-*/*/run-*/outputs")):
    run = os.path.dirname(d)
    evdir = os.path.dirname(os.path.dirname(run))
    n = re.sub(r"^eval-\d+-", "", os.path.basename(evdir))
    docs = [x for x in glob.glob(d + "/*.md") if os.path.basename(x) not in ("final_reply.md", "questions.md")]
    if not docs:
        print(n, "no SDD found"); continue
    f = max(docs, key=os.path.getsize)
    t = open(f).read()
    meta = json.load(open(f"{evdir}/eval_metadata.json"))
    res = evaluate(n, t, os.path.basename(f))
    exps = [{"text": a, "passed": p, "evidence": e} for a, (p, e) in zip(meta["assertions"], res)]
    pc = sum(e["passed"] for e in exps)
    json.dump({"expectations": exps, "summary": {"passed": pc, "failed": len(exps) - pc, "total": len(exps),
               "pass_rate": round(pc / len(exps), 2)}}, open(run + "/grading.json", "w"), indent=2)
    print(n, os.path.basename(os.path.dirname(run)), f"{pc}/{len(exps)}")
    for e in exps:
        if not e["passed"]:
            print("   FAIL", e["text"], "|", e["evidence"])
