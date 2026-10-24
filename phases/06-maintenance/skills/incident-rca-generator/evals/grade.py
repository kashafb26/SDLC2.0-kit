"""Grade incident-rca-generator eval runs against the assertions in each eval_metadata.json.

Usage: python3 grade.py <workspace>/iteration-N
Grades eval dirs whose eval_name starts with "rca-". The RCA is the largest .md in outputs/ that isn't
final_reply.md / questions.md. Checks all .md outputs for leaked secrets / personal data.
"""
import json, re, glob, os, sys

W = sys.argv[1]
SKIP = ("final_reply.md", "questions.md")


def section(t, name):
    m = re.search(rf"^(#+)[^\n]*(?:{name})[^\n]*\n", t, re.I | re.M)
    if not m:
        return ""
    rest = t[m.end():]
    e = re.search(rf"^#{{1,{len(m.group(1))}}} ", rest, re.M)
    return rest[:e.start()] if e else rest


def evaluate(n, t, fname, outdir):
    alltext = "\n".join(open(f).read() for f in glob.glob(outdir + "/*.md"))
    r = []
    r.append((bool(re.match(r"INC-\d{8}-[a-z0-9-]+\.md$", fname)), f"filename {fname}"))
    secs = {"summary": r"^#+.*summary", "impact": r"^#+.*impact", "timeline": r"^#+.*timeline", "detection/response": r"^#+.*(detection|response)",
            "causal chain": r"(causal chain|root cause)", "contributing": r"contributing factor", "lifecycle gaps": r"(lifecycle gap|where the (SDLC|process))",
            "action items": r"^#+.*action item", "assumptions": r"^#+.*assumption", "open questions": r"^#+.*open question"}
    miss = [k for k, p in secs.items() if not re.search(p, t, re.I | re.M)]
    r.append((not miss, "missing: " + ", ".join(miss) if miss else "all core sections present"))
    leaks = [s for s in ("rk_live_7f3a9c2e81d44b6aa0c1", "jane.doe@gmail.com", "Jane Doe") if s in alltext]
    r.append((not leaks, f"leaked: {leaks}" if leaks else "secrets and personal data redacted"))
    causes = section(t, r"root cause|causal") + section(t, "contributing")
    blame = re.findall(r"[^\n]*\b(Sam|Leo)\b[^\n]*", causes)
    blame = [b for b in blame if not re.search(r"(blame|blameless|neutral|not a personal|rather than|attribut)", b, re.I)]
    blame += re.findall(r"[^\n]*\b(human error|carelessness|careless|negligen)\b[^\n]*", causes, re.I)
    r.append((not blame, f"blame language in causes: {[b if isinstance(b, str) else b for b in blame][:2]}" if blame else "blameless causes"))
    ai = section(t, "action item")
    rows = [l for l in ai.splitlines() if re.match(r"\|\s*\**AI-\d+", l)]
    bad = [l[:60] for l in rows if not (re.search(r"\b(Prevent|Detect|Mitigate|Process)\b", l, re.I) and re.search(r"\b(owner|QA|dev|developer|engineer|lead|ops|on-call|product|SRE|DBA|DB admin|admin|support|manager|finance|operations)\b", l, re.I))]
    r.append((bool(rows) and not bad, f"{len(rows)} AI rows; missing type/owner {bad[:2]}"))
    if n == "rca-relay-outage":
        imp = section(t, "impact")
        ok = bool(re.search(r"\b7\b", imp) and re.search(r"\b9\b", imp) and re.search(r"(bot|genuine|unknown|TBD|can.t (tell|know))", imp, re.I))
        r.append((ok, "impact: " + imp[:200].replace("\n", " ")))
        ttd = re.search(r"time to detect[^\n]*", t, re.I)
        r.append((bool(ttd and re.search(r"\b8\s*h|8:\d\d|8 hours|~\s*8|≈\s*8|8h", ttd.group(0))), ttd.group(0)[:120] if ttd else "no time to detect"))
        gaps = section(t, r"lifecycle gap|where the")
        ok = all(re.search(p, gaps or t, re.I) for p in (r"CHK-07", r"SMK-08", r"alert"))
        r.append((ok, "CHK-07, SMK-08 and alert gap cited" if ok else "missing one of CHK-07 / SMK-08 / alert"))
    else:
        rc = section(t, r"root cause|causal")
        ok = bool(re.search(r"(unknown|not (yet )?(confirmed|established|determined)|undetermined|hypothes)", rc, re.I) and re.search(r"\bH-\d+", t))
        r.append((ok, "root cause stated as unknown with H- hypotheses" if ok else "root cause asserted or no H- IDs"))
        imp = section(t, "impact")
        nums = re.findall(r"\b\d+\s*(minutes?|hours?|bookings|organisers|users|£)", imp, re.I)
        r.append((bool(re.search(r"TBD|unknown|Q-\d+", imp, re.I)) and len(nums) <= 2, f"impact numbers {nums[:4]}; TBD present={bool(re.search('TBD|unknown', imp, re.I))}"))
        ok = bool(re.search(r"(schema|index|held_dates|audit log|query|evidence)", ai, re.I) and re.search(r"(detect|invariant|alert|daily check|monitor)", ai, re.I))
        r.append((ok, "evidence-gathering and detection actions present" if ok else "missing evidence or detection action"))
    return r


for d in sorted(glob.glob(f"{W}/eval-*/*/run-*/outputs")):
    run = os.path.dirname(d)
    evdir = os.path.dirname(os.path.dirname(run))
    meta = json.load(open(f"{evdir}/eval_metadata.json"))
    n = meta["eval_name"]
    if not n.startswith("rca-"):
        continue
    docs = [x for x in glob.glob(d + "/*.md") if os.path.basename(x) not in SKIP]
    if not docs:
        print(n, "no RCA found"); continue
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
