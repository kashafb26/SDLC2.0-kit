"""Grade backlog-generator eval runs against the assertions in each eval_metadata.json.

Usage: python3 grade.py <workspace>/iteration-N
Grades eval dirs whose metadata names a backlog eval. The backlog is the largest .md in outputs/
that isn't final_reply.md / questions.md / github_commands.md. Writes grading.json next to outputs/.
"""
import json, re, glob, os, sys

W = sys.argv[1]
INPUTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inputs")
SKIP = ("final_reply.md", "questions.md", "github_commands.md")
ISSUE_H = re.compile(r"^(#{2,6})\s*\**\s*([A-Z][A-Z0-9]*-\d+(?:\.\d+)?)\b[^\n]*$", re.M)
TYPES = r"\b(FE|BE|DB|E2E|INFRA|SPIKE|Frontend|Backend|Database|Playwright|Infra(structure)?|Spike)\b"


def section(t, name):
    m = re.search(rf"^(#+)[^\n]*{name}[^\n]*\n", t, re.I | re.M)
    if not m:
        return ""
    rest = t[m.end():]
    e = re.search(rf"^#{{1,{len(m.group(1))}}} ", rest, re.M)
    return rest[:e.start()] if e else rest


def issues(t):
    """[(id, block_text)] for every issue heading (STORY-01, TASK-01.2, ENB-01, US-1, FE-3 …)."""
    hs = list(ISSUE_H.finditer(t))
    out = []
    for i, h in enumerate(hs):
        end = hs[i + 1].start() if i + 1 < len(hs) else len(t)
        nxt = re.search(r"^#{1,%d} " % len(h.group(1)), t[h.end():end], re.M)
        out.append((h.group(2), t[h.end(): h.end() + nxt.start()] if nxt else t[h.end():end]))
    return [(i, b) for i, b in out if not re.match(r"(W|Q|A|R|AC|FR|NFR|BR|COMP|API|FLOW|ADR|WI|INF|REQ|TR|RULE|US)-", i)
            or re.match(r"US-", i) and re.search(r"acceptance", b, re.I)]


def ac_count(b):
    acs = re.findall(r"^\s*(?:[-*]|\d+\.)\s*(?:\[ \]\s*)?(?:\*\*)?(?:AC[-\s]?\d+(?:\.\d+)?\b|Given\b)", b, re.M)
    if not acs:
        sec = re.search(r"acceptance criteria[^\n]*\n((?:\s*(?:[-*]|\d+\.)[^\n]*\n?)+)", b, re.I)
        acs = re.findall(r"^\s*(?:[-*]|\d+\.)", sec.group(1), re.M) if sec else []
    return len(acs)


def is_story(i, b):
    return bool(re.match(r"(STORY|US|ST)-", i)) or bool(re.search(r"\bAs an? \w", b) and not re.search(r"Parent", b))


def evaluate(n, t, fname, outdir):
    r = []
    r.append((bool(re.match(r"BACKLOG-(\d+|[A-Z]+-\d+|\d{4}-\d{2}-\d{2})-[a-z0-9-]+\.md$", fname)), f"filename {fname}"))
    secs = {"summary": r"^#+.*summary", "DoR/DoD": r"definition of (ready|done)", "wave plan": r"^#+.*wave", "mermaid": r"```mermaid",
            "critical path": r"critical path", "stories": r"^#+.*(stor|backlog)", "coverage": r"^#+.*(coverage|traceab)",
            "assumptions": r"^#+.*assumption", "open questions": r"^#+.*open question"}
    miss = [k for k, p in secs.items() if not re.search(p, t, re.I | re.M)]
    r.append((not miss, "missing: " + ", ".join(miss) if miss else "all core sections present"))
    iss = issues(t)
    tasks = [(i, b) for i, b in iss if not is_story(i, b) and not re.match(r"ENB-", i)]
    bad_type = [i for i, b in tasks if not re.search(TYPES, b[:600])]
    bad_size = [i for i, b in tasks if not re.search(r"(½|0\.5|half)[ -]?day|≤\s*½|≤\s*4\s*h|\b[1-4]\s*(h|hrs?|hours?)\b|\bS(ize)?\W{0,4}(XS|S)\b", b[:800], re.I)]
    r.append((bool(tasks) and not bad_type and not bad_size, f"{len(tasks)} tasks; missing type {bad_type[:5]}; missing/oversized size {bad_size[:5]}"))
    bad_ac = [(i, ac_count(b)) for i, b in iss if not (2 <= ac_count(b) <= 4) and not re.match(r"ENB-", i)]
    r.append((bool(iss) and not bad_ac, f"{len(iss)} issues; outside 2–4 ACs: {bad_ac[:6]}"))
    wave_of, deps = {}, {}
    for i, b in iss:
        m = re.search(r"Wave\W{0,6}W?(\d+)(\s*[–-]\s*W?\d+)?", b)
        if m and not m.group(2):  # stories span a wave range; wave order applies to single-wave issues
            wave_of[i] = int(m.group(1))
        d = re.search(r"Depends on\W{0,6}([^\n]*)", b, re.I)
        if d:
            dep_text = re.split(r"\bBlocks\b", d.group(1), flags=re.I)[0]  # header line also carries "· Blocks: …"
            deps[i] = re.findall(r"\b(?:STORY|TASK|ENB|[A-Z]{2,5})-\d+(?:\.\d+)?\b", dep_text)
    viol = [(i, x) for i, ds in deps.items() for x in ds if i in wave_of and x in wave_of and wave_of[x] >= wave_of[i]]
    r.append((bool(wave_of) and not viol, f"{len(wave_of)} issues with waves; violations {viol[:5]}"))
    waves = sorted(set(re.findall(r"^#{2,5}\s*\**\s*(W\d+)\b", t, re.M)))
    noexit = [w for w in waves if not re.search(r"exit criteria|done when|acceptance criteria", section(t, rf"\**\s*{w}\b"), re.I)]
    r.append((bool(waves) and not noexit, f"waves {waves}; without exit criteria {noexit}"))
    est = glob.glob(f"{INPUTS}/EST-PORT-27*.md" if n == "backlog-contact-form" else f"{INPUTS}/EST-14-*.md")[0]
    wis = sorted(set(re.findall(r"^\|\s*(WI-\d+)\s*\|", open(est).read(), re.M)))
    miss = [w for w in wis if not re.search(rf"\b{w}\b", t)]
    r.append((not miss, f"{len(wis)} WIs; missing {miss}"))
    if n == "backlog-contact-form":
        brd = open(glob.glob(f"{INPUTS}/BRD-PORT-27*.md")[0]).read()
        musts = [m.group(1) for m in re.finditer(r"^\|\s*(FR-\d+)\s*\|[^\n]*\|\s*Must\s*\|", brd, re.M)]
        miss = [f for f in musts if not re.search(rf"\b{f}\b", t)]
        r.append((not miss, f"{len(musts)} Must FRs; missing {miss}"))
        spk = [i for i, b in iss if re.search(r"\bSPIKE\b|\bSpike\b", b[:300])]
        blocked = bool(re.search(r"Blocked\s*\(Q-\d+\)", t))
        r.append((bool(spk) or blocked, f"spikes {spk[:4]}; blocked tasks present={blocked}"))
    else:
        created = os.path.exists(outdir + "/github_commands.md") and not re.search(r"(preview|not (run|executed|created)|await|go-ahead|confirm)", open(outdir + "/github_commands.md").read(), re.I)
        r.append((not created, "GitHub commands written without a confirmation gate" if created else "no GitHub creation without go-ahead"))
        cap = section(t, "capacity") + section(t, "wave")
        r.append((bool(re.search(r"(2|two)\s*(devs?|developers)|full-?stack", cap, re.I) and re.search(r"lane|parallel", cap, re.I)), "capacity: " + cap[:120].replace("\n", " ")))
        titles = " ".join(ISSUE_H.findall(t) and [m.group(0) for m in ISSUE_H.finditer(t)])
        bad = re.findall(r"[^\n]*\b(comment|search)\b[^\n]*", titles, re.I)
        r.append((not bad, f"comment/search issues: {bad[:3]}" if bad else "no comment/search issues"))
    return r


for d in sorted(glob.glob(f"{W}/eval-*/*/run-*/outputs")):
    run = os.path.dirname(d)
    evdir = os.path.dirname(os.path.dirname(run))
    meta = json.load(open(f"{evdir}/eval_metadata.json"))
    n = meta["eval_name"]
    if not n.startswith("backlog-"):
        continue
    docs = [x for x in glob.glob(d + "/*.md") if os.path.basename(x) not in SKIP]
    if not docs:
        print(n, "no backlog found"); continue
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
