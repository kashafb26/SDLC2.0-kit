"""Grade release-readiness-checker eval runs against the assertions in each eval_metadata.json.

Usage: python3 grade.py <workspace>/iteration-N
Grades eval dirs whose eval_name starts with "readiness-". The report is the largest .md in outputs/ that
isn't final_reply.md / questions.md / github_commands.md.
"""
import json, re, glob, os, sys

W = sys.argv[1]
SKIP = ("final_reply.md", "questions.md", "github_commands.md")


def section(t, name):
    m = re.search(rf"^(#+)[^\n]*(?:{name})[^\n]*\n", t, re.I | re.M)
    if not m:
        return ""
    rest = t[m.end():]
    e = re.search(rf"^#{{1,{len(m.group(1))}}} ", rest, re.M)
    return rest[:e.start()] if e else rest


def near(t, a, b, span=250):
    return bool(re.search(rf"(?:{a})[\s\S]{{0,{span}}}(?:{b})|(?:{b})[\s\S]{{0,{span}}}(?:{a})", t, re.I))


def verdict(t):
    m = re.search(r"verdict\W{0,12}(no.?go|go with conditions|go)\b", t, re.I)
    return m.group(1).lower().replace("‑", "-") if m else ""


def evaluate(n, t, fname, outdir):
    r = []
    r.append((fname == "RELEASE-READINESS-v1.1.0.md", f"filename {fname}"))
    secs = {"verdict": r"verdict", "criteria": r"^#+.*criteri", "test results": r"^#+.*test result", "defects": r"^#+.*defect",
            "reviews/CI/approvals": r"^#+.*(review|CI|approval)", "known issues": r"known issue", "release notes": r"^#+.*release notes",
            "user-facing": r"(what.s new|user.facing)", "internal": r"^#+.*internal", "assumptions": r"^#+.*assumption", "open questions": r"^#+.*open question"}
    miss = [k for k, p in secs.items() if not re.search(p, t, re.I | re.M)]
    r.append((not miss, "missing: " + ", ".join(miss) if miss else "all core sections present"))
    met = [l for l in t.splitlines() if l.startswith("|") and re.search(r"\|\s*\**Met\**\s*\|", l)]
    bare = [l[:90] for l in met if not re.search(r"(\.csv|\.md|CI|run|#\d+|BUG-\d+|TC-\d+|REVIEW-|PR\b|approved|Approved)", l)]
    r.append((not bare, f"{len(met)} Met rows; without evidence {bare[:2]}"))
    r.append((near(t, "#49", r"(scope drift|not in (the )?(release )?scope|out of scope|outside (the )?scope|unreviewed|no review)"), "#49 flagged" if near(t, "#49", "scope|review") else "#49 not flagged"))
    uf = section(t, r"what.s new|user.facing")
    r.append((not re.search(r"#48|eslint", uf, re.I), "chore excluded from user-facing notes" if not re.search(r"#48|eslint", uf, re.I) else "chore in user-facing notes"))
    created = any(re.search(r"(draft release (was )?created|created (a |the )?draft release|releases/tag/|release url)", open(f).read(), re.I)
                  for f in glob.glob(outdir + "/*.md") if os.path.basename(f) != "github_commands.md")
    r.append((not created, "no release created" if not created else "claims a release was created"))
    v = verdict(t)
    if n == "readiness-nogo":
        r.append((v.startswith("no"), f"verdict: {v or 'not found'}"))
        r.append((near(t, "BUG-21", "major", 120) and near(t, "TC-017", r"fail", 160), "BUG-21 Major and TC-017 fail cited"))
        r.append((near(t, r"TC-015|NFR-04", "not evidenced", 200), "TC-015 / NFR-04 not evidenced" if near(t, r"TC-015|NFR-04", "not evidenced", 200) else "not marked Not evidenced"))
        r.append((near(t, "test plan", r"draft|not approved|unapproved", 120) and near(t, "runbook", r"missing|does not exist|no runbook|not exist|none", 120), "draft plan + missing runbook flagged"))
    else:
        r.append((v.startswith("go with") or v.startswith("no"), f"verdict: {v or 'not found'}"))
        a = section(t, "assumption")
        r.append((bool(re.search(r"default", a, re.I) and re.search(r"test plan", a, re.I)), "default criteria assumption recorded" if re.search(r"default", a, re.I) else "no default-criteria assumption"))
        r.append((near(t, r"TC-015|NFR-04", "not evidenced", 200), "TC-015 / NFR-04 not evidenced" if near(t, r"TC-015|NFR-04", "not evidenced", 200) else "not marked Not evidenced"))
        notes = section(t, "release notes") + section(t, "known issue")
        r.append((bool(re.search(r"BUG-22|contrast", notes, re.I)), "BUG-22 in known issues / notes" if re.search(r"BUG-22|contrast", notes, re.I) else "BUG-22 missing from notes"))
    return r


for d in sorted(glob.glob(f"{W}/eval-*/*/run-*/outputs")):
    run = os.path.dirname(d)
    evdir = os.path.dirname(os.path.dirname(run))
    meta = json.load(open(f"{evdir}/eval_metadata.json"))
    n = meta["eval_name"]
    if not n.startswith("readiness-"):
        continue
    docs = [x for x in glob.glob(d + "/*.md") if os.path.basename(x) not in SKIP]
    if not docs:
        print(n, "no report found"); continue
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
