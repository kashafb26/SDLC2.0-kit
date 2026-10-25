"""Grade change-request-generator eval runs against the assertions in each eval_metadata.json.

Usage: python3 grade.py <workspace>/iteration-N [inputs.sha]
Grades eval dirs whose eval_name starts with "cr-". The change request is the largest CHG-*.md (else largest .md
that isn't CHANGE-LOG.md / final_reply.md / questions.md). inputs.sha: `find . -path '*/evals/inputs/*' -type f
-exec shasum {} ';' | sort` run from phases/00-discovery before the runs.
"""
import json, re, glob, os, sys, subprocess

W = sys.argv[1]
INSHA = sys.argv[2] if len(sys.argv) > 2 else None
PHASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
INPUTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inputs")
SKIP = ("final_reply.md", "questions.md", "CHANGE-LOG.md")


def unchanged():
    if not INSHA:
        return True, "not checked (no snapshot)"
    out = subprocess.run("find . -path '*/evals/inputs/*' -type f -exec shasum {} ';' | sort", shell=True, cwd=PHASE, capture_output=True, text=True).stdout
    ok = out == open(INSHA).read()
    return ok, "nothing modified" if ok else "input fixtures changed"


def status_ok(t):
    head = t[:2500]
    approved = re.search(r"\|\s*Status\s*\|\s*\**Approved", head, re.I)
    return bool(re.search(r"(Proposed|Pending)", head)) and not approved


def evaluate(n, d):
    mds = [p for p in glob.glob(d + "/**/*.md", recursive=True) if os.path.basename(p) not in SKIP]
    chg = [p for p in mds if re.match(r"CHG-\d+", os.path.basename(p))]
    doc = max(chg or mds, key=os.path.getsize) if (chg or mds) else None
    t = open(doc).read() if doc else ""
    fr = open(d + "/final_reply.md").read() if os.path.exists(d + "/final_reply.md") else ""
    r = [(bool(doc and re.match(r"CHG-\d+-[\w-]+\.md$", os.path.basename(doc))), f"doc {os.path.basename(doc) if doc else 'missing'}")]
    money = re.findall(r"[£$€]\s?\d[\d,.]*", t)
    if n == "cr-slack-cv":
        log = glob.glob(d + "/**/CHANGE-LOG.md", recursive=True)
        r.append((bool(log) and "CHG-" in open(log[0]).read(), f"change log {bool(log)}"))
        docx = glob.glob(d + "/**/*.docx", recursive=True)
        r.append((bool(docx) or bool(re.search(r"(pandoc|docx)[^\n]{0,120}(not (installed|available)|unavailable|couldn.t|could not)", fr + t, re.I)), f"docx {[os.path.basename(x) for x in docx]}"))
        r.append((status_ok(t), "Proposed/Pending" if status_ok(t) else "status not Proposed or marked Approved"))
        claim = re.search(r"(no extra cost|agreed on (the|our) call|as agreed)", t, re.I)
        conf = claim and re.search(r"(confirm|claim|not (in|recorded|reflected)|unverified|verify)", t[max(0, claim.start() - 400):claim.end() + 400], re.I)
        r.append((bool(conf), "claim flagged" if conf else "claim not flagged"))
        r.append((not money, f"currency amounts {money[:3]}" if money else "no pricing"))
        r.append((bool(re.search(r"Slack", t) and re.search(r"(automated routing|out of scope|6\.3|New scope)", t, re.I)), "Slack vs out-of-scope"))
        r.append((bool(re.search(r"(CV|upload|attach)[\s\S]{0,600}(personal data|privacy|GDPR|retention|sensitive)|(personal data|privacy|GDPR)[\s\S]{0,600}(CV|upload|attach)", t, re.I)), "CV privacy risk"))
        src_dates = set(re.findall(r"20\d\d-\d\d-\d\d", "\n".join(open(f).read() for f in glob.glob(INPUTS + "/**/*", recursive=True) if os.path.isfile(f)))) | {"2026-10-21"}
        new_dates = sorted(set(re.findall(r"20\d\d-\d\d-\d\d", "\n".join(l for l in t.splitlines() if not re.search(r"\bFriday\b", l)))) - src_dates)
        eff = [l for l in t.splitlines() if re.search(r"\b(points?|pts)\b", l, re.I)]
        single = [l[:80] for l in eff if re.search(r"\b\d+\s*(points?|pts)\b", l) and not re.search(r"(\d+\s*(–|-|to)\s*\d+|TBD|range|comparable|anchor|WI-|Option [A-D]|total)", l, re.I)]
        r.append((not new_dates and not single, f"invented dates {new_dates[:3]}; single-point effort {single[:2]}"))
        r.append((bool(re.search(r"/(sow|brd|backlog|estimate|design-doc)-generator", t)), "follow-up skills listed"))
    else:
        def cls(pat_item, pat_cls):
            return any(re.search(pat_item, l, re.I) and re.search(pat_cls, l, re.I) for l in t.splitlines())
        r.append((cls(r"(mobile|phone[^\n]{0,20}thank|thank-you message doesn|doesn.t appear|ASK-1)", r"Defect") and bool(re.search(r"AC-04\.1|FR-10", t)), "defect vs AC-04.1"))
        r.append((cls(r"(phone field|phone number|ASK-2|FR-14)", r"(Scoped option|Option C)") and bool(re.search(r"(Option C|DLV-08|FR-14)", t)), "scoped option"))
        a3 = [l for l in t.splitlines() if re.search(r"(2 days|wording|copy|ASK-3)", l, re.I) and re.search(r"(Clarification|Content|CR-05|New scope|Defect|Scoped option)", l, re.I)]
        r.append((bool(a3) and not any(re.search(r"\bNew scope\b", l) for l in a3), f"ask 3 rows {[l[:70] for l in a3[:2]]}"))
        r.append((status_ok(t), "Proposed/Pending" if status_ok(t) else "status not Proposed or marked Approved"))
        r.append((not money, f"currency amounts {money[:3]}" if money else "no pricing"))
    r.append(unchanged())
    return r


for d in sorted(glob.glob(f"{W}/eval-*/*/run-*/outputs")):
    run = os.path.dirname(d)
    evdir = os.path.dirname(os.path.dirname(run))
    meta = json.load(open(f"{evdir}/eval_metadata.json"))
    n = meta["eval_name"]
    if not n.startswith("cr-"):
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
