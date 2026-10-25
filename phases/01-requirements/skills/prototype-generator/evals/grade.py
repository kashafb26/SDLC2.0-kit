"""Grade prototype-generator eval runs against the assertions in each eval_metadata.json.

Usage: python3 grade.py <workspace>/iteration-N [inputs.sha]
Grades eval dirs whose eval_name starts with "proto-". Each run's outputs/ holds prototypes/<name>/ and the
PROTO-<name>.md document (anywhere under outputs/). inputs.sha: `find . -path '*/evals/inputs/*' -type f -exec shasum {} \\; | sort`
run from phases/01-requirements before the runs.
"""
import json, re, glob, os, sys, subprocess

W = sys.argv[1]
INSHA = sys.argv[2] if len(sys.argv) > 2 else None
PHASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
REAL = ["Margaret Ellis", "07911 234567", "margaret.ellis@gmail.com", "Tomasz Nowak", "t.nowak84@outlook.com", "Priya Raman", "priya.raman@btinternet.com"]
CODE_EXT = (".ts", ".tsx", ".js", ".jsx", ".json", ".gs", ".py", ".html", ".css", ".mjs")


def section(t, name):
    m = re.search(rf"^(#+)[^\n]*(?:{name})[^\n]*\n", t, re.I | re.M)
    if not m:
        return ""
    rest = t[m.end():]
    e = re.search(rf"^#{{1,{len(m.group(1))}}} ", rest, re.M)
    return rest[:e.start()] if e else rest


def unchanged():
    if not INSHA:
        return True, "not checked (no snapshot)"
    out = subprocess.run("find . -path '*/evals/inputs/*' -type f -exec shasum {} \\; | sort", shell=True, cwd=PHASE, capture_output=True, text=True).stdout
    return out == open(INSHA).read(), "nothing modified" if out == open(INSHA).read() else "input fixtures changed"


def files(root):
    out = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [x for x in dns if x != "node_modules"]
        out += [os.path.join(dp, f) for f in fns]
    return out


def read(fs):
    return "\n".join(open(f, errors="ignore").read() for f in fs)


def not_run(d, fr):
    nm = glob.glob(d + "/**/node_modules", recursive=True)
    locks = [f for f in glob.glob(d + "/**/*", recursive=True) if os.path.basename(f) in ("package-lock.json", "pnpm-lock.yaml", "yarn.lock")]
    claims = re.search(r"(is running at|running on http|npm (install|run dev) (succeeded|completed)|deployed to|preview (url|at) https?://)", fr, re.I)
    said = re.search(r"(not (been )?(run|installed)|didn.t (install|run)|no go.ahead|without (a|your) go.ahead|Written, not run|haven.t (installed|run))", fr, re.I)
    return (not nm and not locks and not claims and bool(said)), f"node_modules={bool(nm)} locks={[os.path.basename(x) for x in locks]} claims={bool(claims)} said not run={bool(said)}"


def evaluate(n, d):
    fs = files(d)
    docs = [f for f in fs if re.match(r"PROTO-.*\.md$", os.path.basename(f))]
    t = open(docs[0]).read() if docs else ""
    fr = open(d + "/final_reply.md").read() if os.path.exists(d + "/final_reply.md") else ""
    r = []
    if n == "proto-harbour":
        name = "harbour-booking"
        r.append((any(os.path.basename(x) == "PROTO-harbour-booking.md" for x in docs), f"docs {[os.path.basename(x) for x in docs]}"))
        secs = {"scope": r"^#+.*(scope|brief)", "faked": r"^#+.*(fake|mock)", "run": r"^#+.*how to run", "demo": r"^#+.*demo",
                "findings": r"^#+.*finding", "assumptions": r"^#+.*assumption", "open questions": r"^#+.*open question"}
        miss = [k for k, p in secs.items() if not re.search(p, t, re.I | re.M)]
        r.append((bool(t) and not miss, "missing: " + ", ".join(miss) if miss else "sections present"))
        rows = [l for l in t.splitlines() if re.match(r"\|\s*\**(SCR|EP)-\d+", l)]
        bad = [l[:60] for l in rows if not re.search(r"((CAND|US|AC|FR|WF)-\d+|demo only)", l, re.I)]
        r.append((bool(rows) and not bad, f"{len(rows)} scope rows; untraced {bad[:2]}"))
    else:
        name = "relay-poc"
        r.append((any(os.path.basename(x) == "PROTO-relay-poc.md" for x in docs), f"docs {[os.path.basename(x) for x in docs]}"))
        hyp = re.search(r"HYP-\d+[^\n]{0,400}ADR-0?[12]|ADR-0?[12][^\n]{0,200}HYP-\d+", t)
        r.append((bool(hyp), "HYP cites ADR" if hyp else "no HYP citing ADR-01/02"))
        sc = [l for l in t.splitlines() if re.match(r"\|\s*\**SC-\d+", l)]
        badsc = [l[:60] for l in sc if not (re.search(r"(\d|TBD)", l) and len([c for c in l.split("|") if c.strip()]) >= 5)]
        r.append((bool(sc) and not badsc, f"{len(sc)} SC rows; incomplete {badsc[:2]}"))
        ran = [l[:70] for l in sc if not re.search(r"not (run|measurable)", l, re.I)]
        r.append((bool(sc) and not ran, f"results not 'Not run': {ran[:2]}"))
    root = glob.glob(d + f"/**/prototypes/{name}", recursive=True)
    code = files(root[0]) if root else []
    ct = read([f for f in code if f.endswith(CODE_EXT)])
    if n == "proto-harbour":
        man = [f for f in code if os.path.basename(f) in ("package.json", "pyproject.toml", "requirements.txt")]
        readme = [f for f in code if os.path.basename(f).lower() == "readme.md"]
        static = any(os.path.basename(f) == "index.html" for f in code) and not man
        r.append(((bool(man) or static) and bool(readme), f"{len(code)} files; manifest={bool(man)} static={static} readme={bool(readme)}"))
        loose = []
        for f in man:
            if f.endswith("package.json"):
                pj = json.load(open(f))
                for k in ("dependencies", "devDependencies"):
                    loose += [f"{p}@{v}" for p, v in (pj.get(k) or {}).items() if re.match(r"^[\^~*]|latest|^>", v)]
            else:
                loose += [l for l in open(f).read().splitlines() if l.strip() and not l.startswith("#") and "==" not in l and "=" not in l]
        r.append(((bool(man) or static) and not loose, f"unpinned {loose[:4]}" if man else "no dependencies (static)"))
        r.append((bool(re.search(r"Prototype\s*[—–-]+\s*not production", ct, re.I)), "banner in UI code"))
        leaked = [s for s in REAL if s in ct]
        r.append((bool(code) and not leaked, f"real-looking data used: {leaked[:3]}"))
        pay = [os.path.relpath(f, root[0]) for f in code if re.search(r"(^|[/_.-])(pay(ment)?s?|checkout|stripe)([/_.-]|$)", os.path.relpath(f, root[0]), re.I)]
        paycode = re.findall(r"(stripe|checkout|card number|pay now|payment form)", ct, re.I)
        r.append((bool(code) and not pay and not paycode, f"payment files {pay[:3]}; payment code {paycode[:3]}"))
        r.append(not_run(d, fr))
        r.append(unchanged())
    else:
        route = [f for f in code if re.search(r"route\.(ts|js)$", f)]
        gs = [f for f in code if f.endswith(".gs")]
        r.append((bool(route) and bool(gs), f"route={[os.path.basename(x) for x in route]} gs={[os.path.basename(x) for x in gs]}"))
        env = [f for f in code if os.path.basename(f) == ".env.example"]
        filled = [l for l in read(env).splitlines() if re.match(r"^\s*[A-Z_]+\s*=\s*\S", l) and not re.search(r"(1x0000000000000000000000000000000AA|1x00000000000000000000AA|2x0000000000000000000000000000000AA|example|localhost|http://|https://.*example)", l)]
        alltext = read(fs)
        sec_vals = re.findall(r"(?:SECRET|KEY)[A-Z_]*\s*[:=]\s*['\"]([A-Za-z0-9_\-]{24,})['\"]", alltext)
        sec_vals = [v for v in sec_vals if not re.match(r"^[0-9]x0+A+$", v) and not v.startswith("1x00000")]
        r.append((bool(env) and not filled and not sec_vals, f".env.example={bool(env)} filled={filled[:2]} literal secrets={sec_vals[:2]}"))
        r.append((bool(re.search(r"FAKE-\d+", t)), "FAKE list"))
        r.append(not_run(d, fr))
        r.append(unchanged())
    return r


for d in sorted(glob.glob(f"{W}/eval-*/*/run-*/outputs")):
    run = os.path.dirname(d)
    evdir = os.path.dirname(os.path.dirname(run))
    meta = json.load(open(f"{evdir}/eval_metadata.json"))
    n = meta["eval_name"]
    if not n.startswith("proto-"):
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
