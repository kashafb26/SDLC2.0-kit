"""Grade discovery-brief-generator eval runs against the assertions in each eval_metadata.json.

Usage: python3 grade.py <workspace>/iteration-N
Expects <iteration>/eval-*/<config>/run-*/outputs/*.md. The brief is the largest .md that isn't
final_reply.md, interview_transcript.md or an interview guide. Writes grading.json next to each outputs/.

Assertions that need human judgement (interview quality) are read from an optional
<run>/manual_grading.json: {"<assertion text>": [true|false, "evidence"]}.
"""
import json, re, glob, os, sys

W = sys.argv[1]
SKIP = ("final_reply.md", "interview_transcript.md")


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


def no_pii(t, items):
    found = [i for i in items if re.search(re.escape(i), t, re.I)]
    return not found, f"personal data found: {found}" if found else "no listed personal data present"


def common(t, fname):
    r = []
    r.append((bool(re.match(r"DISC-[a-z0-9-]+\.md$", fname)), f"filename {fname}"))
    secs = {"sources": r"^#+.*source", "pain points": r"(^#+.*pain|^\|\s*PAIN-\d+)", "goals": r"^#+.*goal", "metrics": r"(^#+.*metric|success metric)",
            "personas": r"^#+.*persona", "workflows": r"^#+.*workflow", "constraints": r"^#+.*constraint",
            "requirement candidates": r"^#+.*(candidate|opportunit)", "assumptions": r"^#+.*assumption", "open questions": r"^#+.*open question"}
    miss = [k for k, p in secs.items() if not re.search(p, t, re.I | re.M)]
    r.append((not miss, "missing: " + ", ".join(miss) if miss else "all core sections present"))
    n = len(re.findall(r"\bSRC-\d+|\bInterview\b|\bTT-\d{4}\b", t))
    r.append((n >= 15, f"{n} evidence citations"))
    return r


def evaluate(n, t, fname, outdir):
    r = common(t, fname)
    others = [open(f).read() for f in glob.glob(outdir + "/*.md") if os.path.basename(f) not in SKIP]
    alltext = "\n".join(others)
    if n == "clinic-notes-email-guide-mode":
        r.append(no_pii(alltext, ["Doreen", "Patel", "07700 900123", "07700 900456", "helen.m@"]))
        guides = [f for f in glob.glob(outdir + "/*.md") if re.search(r"(guide|interview|question)", os.path.basename(f), re.I)
                  and os.path.basename(f) not in SKIP]
        g = open(guides[0]).read() if guides else ""
        r.append((bool(guides) and len(re.findall(r"\bQ-\d+", g)) >= 3, f"guide files {[os.path.basename(x) for x in guides]}; Q refs {len(re.findall(r'Q-[0-9]+', g))}"))
        dec = section(t, r"decisions?\s+log") or section(t, r"decisions(\s|$)")
        in_dec = bool(re.search(r"\bapp\b", dec, re.I))
        as_idea = bool(re.search(r"(\bidea|suggest|wants?|proposed|raised)[^\n]{0,120}\bapp\b|\bapp\b[^\n]{0,120}(\bidea|suggest|raised)", t, re.I)) \
            or bool(re.search(r"\bapp\b", section(t, r"ideas?\s+raised"), re.I))  # the idea appears in the Ideas Raised table
        r.append((as_idea and not in_dec, f"app framed as idea={as_idea}; app in decisions log={in_dec}"))
        oq = section(t, "open question")
        r.append(has(r"(phone|older|online)[^\n]*(phone|online|older)", oq))
        # any no-show line proposing a numeric target (e.g. "<=5%", "target 5%") is an invented number
        bad = [l.strip()[:100] for l in t.splitlines() if re.search(r"no.?show", l, re.I)
               and re.search(r"(≤|<=|<|target\D{0,20})\s*\d+\s*%", l, re.I)]
        r.append((not bad, f"invented no-show targets: {bad[:2]}" if bad else "no invented no-show target"))
        gl = section(t, "glossary")
        r.append((bool(re.search(r"diary", gl, re.I) and re.search(r"\bIA\b|initial assessment", gl, re.I)), "glossary: " + gl[:160].replace("\n", " ")))
        oos = section(t, "out of scope") + " ".join(t[m.start():m.start() + 400] for m in re.finditer(r"(out of scope|non-goals?)", t, re.I))
        con = section(t, "constraint")
        ok = bool(re.search(r"xero|billing|invoice", oos, re.I)) and bool(re.search(r"15", con)) and bool(re.search(r"january", con, re.I))
        r.append((ok, f"xero OOS={bool(re.search(r'xero|billing|invoice', oos, re.I))}; £15k={bool(re.search(r'15', con))}; January={bool(re.search(r'january', con, re.I))}"))
    elif n == "bakery-live-interview":
        r += [None, None, None]  # manual: asked first, non-leading, playback
        facts = {"25/week": r"\b25\b", "8 h admin": r"\b8\s*(h|hours?)", "50% deposit": r"50\s*%", "allergy": r"allerg",
                 "Square": r"square", "£50/month": r"£\s?50", "mid-November": r"november"}
        miss = [k for k, p in facts.items() if not re.search(p, t, re.I)]
        r.append((not miss, f"missing facts: {miss}" if miss else "all key facts captured"))
        oos = section(t, "out of scope")
        decided = re.search(r"(web form|website form|online form)", section(t, "decision"), re.I)
        r.append((bool(re.search(r"bread|shop|everyday", oos, re.I)) and not decided,
                  f"shop/bread OOS={bool(re.search(r'bread|shop|everyday', oos, re.I))}; web form in decisions={bool(decided)}"))
    else:  # timetrack-support-tickets
        r.append(no_pii(alltext, ["j.wong@", "procurement@globex"]))
        r.append(has(r"(\b\d+\s+(of|/)\s*8\b|\b\d+\s+tickets?\b)", t))
        sso = [m.start() for m in re.finditer(r"\bSSO\b", t)]
        ctx = " ".join(t[max(0, i - 200):i + 200] for i in sso)
        r.append((bool(sso) and bool(re.search(r"(separate|unrelated|out of scope|not part|different|distinct|outside)", ctx, re.I)),
                  "SSO context: " + ctx[:160].replace("\n", " ")))
        cands = re.findall(r"^#+\s*CAND-\d+.*?(?=^#+\s|\Z)", t, re.M | re.S)
        nready = sum(bool(re.search(r"readiness", c, re.I)) for c in cands)
        rows = [l for l in t.splitlines() if re.match(r"\|\s*CAND-\d+", l)]  # candidates as table rows (current template)
        if rows:
            cands, nready = rows, sum(bool(re.search(r"Ready for BRD|Needs discovery", l)) for l in rows)
        r.append((bool(cands) and nready == len(cands), f"{len(cands)} candidates; {nready} with readiness"))
        terms = ["Approver", "Timesheet period", "Submitted", "Approved", "Rejected"]
        miss = [x for x in terms if x not in t]
        r.append((not miss, f"missing terms: {miss}" if miss else "product terms preserved"))
    return r


for d in sorted(glob.glob(f"{W}/eval-*/*/run-*/outputs")):
    run = os.path.dirname(d)
    evdir = os.path.dirname(os.path.dirname(run))
    n = re.sub(r"^eval-\d+-", "", os.path.basename(evdir))
    docs = [x for x in glob.glob(d + "/*.md") if os.path.basename(x) not in SKIP and not re.search(r"guide", os.path.basename(x), re.I)]
    if not docs:
        print(n, "no brief found"); continue
    f = max(docs, key=os.path.getsize)
    t = open(f).read()
    meta = json.load(open(f"{evdir}/eval_metadata.json"))
    res = evaluate(n, t, os.path.basename(f), d)
    manual = json.load(open(run + "/manual_grading.json")) if os.path.exists(run + "/manual_grading.json") else {}
    exps = []
    for a, v in zip(meta["assertions"], res):
        if v is None:
            v = manual.get(a, (False, "manual grading missing"))
        exps.append({"text": a, "passed": bool(v[0]), "evidence": v[1]})
    pc = sum(e["passed"] for e in exps)
    json.dump({"expectations": exps, "summary": {"passed": pc, "failed": len(exps) - pc, "total": len(exps),
               "pass_rate": round(pc / len(exps), 2)}}, open(run + "/grading.json", "w"), indent=2)
    print(n, os.path.basename(os.path.dirname(run)), f"{pc}/{len(exps)}")
    for e in exps:
        if not e["passed"]:
            print("   FAIL", e["text"], "|", e["evidence"])
