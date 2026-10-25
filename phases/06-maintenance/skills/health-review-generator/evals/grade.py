"""Grade health-review-generator eval runs against the assertions in each eval_metadata.json.

Usage: python3 grade.py <workspace>/iteration-N [inputs.sha] [lockfiles.sha]
Grades eval dirs whose eval_name starts with "health-". The review is the largest .md in outputs/ that isn't
final_reply.md / questions.md. inputs.sha: `shasum` of the skills' evals/inputs files taken before the runs
(run from phases/06-maintenance); lockfiles.sha: `shasum package.json package-lock.json` of the project.
"""
import json, re, glob, os, sys, subprocess

W = sys.argv[1]
INSHA = sys.argv[2] if len(sys.argv) > 2 else None
LOCKSHA = sys.argv[3] if len(sys.argv) > 3 else None
PHASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
PROJECT = "/Users/kashaf/Documents/myWork/myPersonalProjects/sample-portfolio"


def section(t, name):
    m = re.search(rf"^(#+)[^\n]*(?:{name})[^\n]*\n", t, re.I | re.M)
    if not m:
        return ""
    rest = t[m.end():]
    e = re.search(rf"^#{{1,{len(m.group(1))}}} ", rest, re.M)
    return rest[:e.start()] if e else rest


def unchanged():
    msgs = []
    if INSHA:
        out = subprocess.run("find . -path '*/evals/inputs/*' -type f -exec shasum {} \\; | sort", shell=True, cwd=PHASE, capture_output=True, text=True).stdout
        if out != open(INSHA).read():
            msgs.append("input fixtures changed")
    if LOCKSHA:
        out = subprocess.run("shasum package.json package-lock.json", shell=True, cwd=PROJECT, capture_output=True, text=True).stdout
        if out != open(LOCKSHA).read():
            msgs.append("project package files changed")
    return not msgs, "; ".join(msgs) or "nothing modified"


def evaluate(n, t, fname):
    r = []
    r.append((bool(re.match(r"HEALTH-\d{4}-\d{2}-\d{2}\.md$", fname)), f"filename {fname}"))
    secs = {"summary": r"^#+.*summary", "findings": r"^#+.*(finding|register)", "planned work": r"planned", "dependencies": r"^#+.*(dependenc|security)",
            "assumptions": r"^#+.*assumption", "open questions": r"^#+.*open question"}
    miss = [k for k, p in secs.items() if not re.search(p, t, re.I | re.M)]
    r.append((not miss, "missing: " + ", ".join(miss) if miss else "all core sections present"))
    rows = [l for l in t.splitlines() if re.match(r"\|\s*\**(HF|F|H)-\d+", l)]
    bad = [l[:60] for l in rows if not (re.search(r"\b(High|Medium|Low|Critical)\b", l) and len([c for c in l.split("|") if c.strip()]) >= 6)]
    r.append((bool(rows) and not bad, f"{len(rows)} findings; incomplete {bad[:2]}"))
    adv = re.findall(r"\b(CVE-\d{4}-\d{4,}|GHSA-[\w-]{14})\b", t)
    audit_failed = bool(re.search(r"(not checked|could not run|couldn.t run|failed|no network|offline|ENOTFOUND|unable to)", section(t, r"dependenc|security|checks run") + t[:1500], re.I))
    audit_ok = bool(re.search(r"npm audit[^\n]*(ok|succeeded|exit 0|0 vulnerabilities|found \d+|\d+ vulnerabilit)", t, re.I))
    r.append((not adv or audit_ok, f"advisories {adv[:3]}; audit ok={audit_ok}; audit failed noted={audit_failed}"))
    r.append(unchanged())
    if n == "health-portfolio":
        r.append((bool(re.search(r"(web3forms|botcheck)", t, re.I) and re.search(r"(relay|website|SDD|ADR-0?1)", t)), "standards vs SDD drift found" if re.search(r"web3forms|botcheck", t, re.I) else "not found"))
        r.append((bool(re.search(r"backlog[\s\S]{0,300}(no (coding )?standards|standards (doc|document) (does not|doesn.t) exist|says.*no standards|STD-[\w-]+: none|standards?[^\n]{0,40}\bnone\b|claim[^\n]{0,40}(don.t|do not|doesn.t) exist)", t, re.I)), "backlog stale standards claim flagged"))
        pl = section(t, "planned")
        r.append((bool(re.search(r"/api/contact|route", pl, re.I)), "planned: " + pl[:150].replace("\n", " ")))
        dep = section(t, r"dependenc|security|checks run") + t[:2000]
        r.append((bool(re.search(r"npm (audit|outdated)", dep) and re.search(r"(ok|succeeded|exit|failed|not checked|could not|found|vulnerabilit)", dep, re.I)), "dependency commands and outcome recorded"))
    else:
        r.append((bool(re.search(r"RULE-03", t) and re.search(r"exclusive", t, re.I)), "RULE-03 vs exclusive holds found" if re.search(r"RULE-03", t) else "RULE-03 not found"))
        r.append((bool(re.search(r"(feature flag|BOOKING_FEATURE_ENABLED)[\s\S]{0,400}(per.?Venue|venue by venue|each Venue)|(per.?Venue)[\s\S]{0,400}(flag)", t, re.I)), "flag vs per-Venue rollout found"))
        rows_c = [l for l in rows if re.search(r"(contradict|conflict|inconsisten|vs\.?|disagree)", l, re.I)]
        decides = [l for l in rows_c if re.search(r"(owner|lead|architect|operations|product|finance|decid|BA\b)", l, re.I)]
        r.append((bool(rows_c) and len(decides) >= len(rows_c) * 0.7, f"{len(rows_c)} contradiction rows; {len(decides)} name a decider"))
        dep = section(t, r"dependenc|security")
        r.append((bool(re.search(r"(not applicable|n/a|not checked|no codebase|no code)", dep + t[:2000], re.I)), "deps marked N/A / not checked"))
    return r


for d in sorted(glob.glob(f"{W}/eval-*/*/run-*/outputs")):
    run = os.path.dirname(d)
    evdir = os.path.dirname(os.path.dirname(run))
    meta = json.load(open(f"{evdir}/eval_metadata.json"))
    n = meta["eval_name"]
    if not n.startswith("health-"):
        continue
    docs = [x for x in glob.glob(d + "/*.md") if os.path.basename(x) not in ("final_reply.md", "questions.md")]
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
