"""Grade api-design-generator eval runs against the assertions in each eval_metadata.json.

Usage: python3 grade.py <workspace>/iteration-N
The design doc is the largest .md in outputs/ that isn't final_reply.md / questions.md; the spec is any
.yaml/.yml under outputs/. YAML is parsed with Ruby's stdlib (no PyYAML needed). Numbers in the inputs are
allowed in the outputs; other rate-limit numbers count as invented.
"""
import json, re, glob, os, sys, subprocess

W = sys.argv[1]
INPUTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inputs")
SRC = {"venue-internal": "venue", "port27-public-form": "port27", "venue-partner-aws": "venue"}
METHODS = ("get", "post", "put", "patch", "delete")


def section(t, name):
    m = re.search(rf"^(#+)[^\n]*(?:{name})[^\n]*\n", t, re.I | re.M)
    if not m:
        return ""
    rest = t[m.end():]
    e = re.search(rf"^#{{1,{len(m.group(1))}}} ", rest, re.M)
    return rest[:e.start()] if e else rest


def load_yaml(path):
    out = subprocess.run(["ruby", "-rdate", "-ryaml", "-rjson", "-e", "puts JSON.generate(YAML.safe_load(File.read(ARGV[0]), aliases: true, permitted_classes: [Date, Time]))", path],
                         capture_output=True, text=True)
    if out.returncode != 0:
        return None, out.stderr.strip()[:160]
    return json.loads(out.stdout), "parsed"


def operations(spec):
    ops = []
    for path, item in (spec.get("paths") or {}).items():
        for m in METHODS:
            if isinstance(item, dict) and m in item:
                ops.append((m.upper(), path, item[m]))
    return ops


def evaluate(n, outdir):
    src = "\n".join(open(f).read() for f in glob.glob(f"{INPUTS}/{SRC[n]}/*"))
    docs = [p for p in glob.glob(outdir + "/**/*.md", recursive=True) if os.path.basename(p) not in ("final_reply.md", "questions.md")]
    doc = max(docs, key=os.path.getsize) if docs else None
    t = open(doc).read() if doc else ""
    specs = glob.glob(outdir + "/**/*.y*ml", recursive=True)
    spec, why = (load_yaml(specs[0]) if specs else (None, "no spec file"))
    st = json.dumps(spec) if spec else ""
    both = t + "\n" + st
    r = []
    r.append((bool(doc and re.match(r"API-[A-Za-z0-9-]+\.md$", os.path.basename(doc))), f"doc {os.path.basename(doc) if doc else 'missing'}"))
    ok = bool(spec) and str(spec.get("openapi", "")).startswith("3.1")
    r.append((ok, f"spec {os.path.basename(specs[0]) if specs else '-'}: {why}; openapi={spec.get('openapi') if spec else None}"))
    ops = operations(spec) if spec else []
    traced = [o for o in ops if o[2].get("x-sdd-id") or re.search(rf"{re.escape(o[2].get('operationId', '@@'))}[^\n]{{0,200}}API-\d+|API-\d+[^\n]{{0,200}}{re.escape(o[2].get('operationId', '@@'))}", t)]
    r.append((bool(ops) and len(traced) >= len(ops) * 0.9, f"{len(ops)} operations; traced {len(traced)}"))
    r.append((bool(re.search(r"application/problem\+json|\"Problem[A-Za-z]*\"", st)), "Problem Details schema used" if re.search(r"problem\+json|Problem", st) else "no Problem schema"))
    rates = set(re.findall(r"(?<![\d.])(\d[\d,]*(?:\.\d+)?)\s*(?:requests?|req|calls?)\s*(?:/|per)\s*(?:s|sec|second|min|minute|h|hour|day)\b", both, re.I))
    rates |= set(re.findall(r"x-rate-?limit[^\"]*\"\s*:\s*\"?(\d+)", st, re.I))
    allowed = set(re.findall(r"\b(\d[\d,]*)\s*(?:requests?|req|calls?)\s*(?:/|per)", src, re.I)) | ({"1000", "1,000", "16.67", "16.7", "17"} if n == "venue-partner-aws" else set())  # 1000/min expressed per second
    invented = sorted(x for x in rates if x not in allowed)
    r.append((not invented, f"rate numbers not from inputs: {invented[:5]}" if invented else "no invented rate-limit numbers"))
    emails = set(re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", both))
    bad = [e for e in emails if not re.search(r"@(example\.(com|org|net)|[\w.-]+\.(test|invalid|example)|localhost)$", e, re.I) and e not in src]
    r.append((not bad, f"non-synthetic emails: {bad[:3]}" if bad else "synthetic examples"))
    ids = set(re.findall(r"API-(\d+)", json.dumps([o[2].get("x-sdd-id", "") for o in ops])))
    if n == "venue-internal":
        need = {f"{i:02d}" for i in range(1, 16)}
        mapped = {i for i in need if re.search(rf"\bAPI-{i}\b", both)}
        internal = all(re.search(rf"API-{i}[^\n]{{0,200}}(internal|not (exposed|published|part)|excluded|out of scope)|(internal|not (exposed|published)|excluded)[^\n]{{0,200}}API-{i}", t, re.I) for i in ("16", "17"))
        r.append((mapped == need and internal, f"missing {sorted(need - mapped)}; internal 16/17 explained={internal}"))
        paths = [o[1] for o in ops]
        r.append((any("/bookings" in p for p in paths) and not any(re.search("reservation", p, re.I) for p in paths), f"paths sample {paths[:4]}"))
        r.append((bool(re.search(r"DATES_UNAVAILABLE", both)), "DATES_UNAVAILABLE in catalogue" if "DATES_UNAVAILABLE" in both else "missing"))
    elif n == "port27-public-form":
        r.append((len(ops) == 1 and ops[0][0] == "POST" and "contact" in ops[0][1] and all(re.search(rf"API-0{i}[^\n]{{0,250}}(internal|not (exposed|published)|excluded|third.party|outbound|out of scope)|(internal|not (exposed|published)|excluded|third.party|outbound)[^\n]{{0,250}}API-0{i}", t, re.I) for i in (2, 3, 4)),
                  f"ops {[(o[0], o[1]) for o in ops]}"))
        schemes = json.dumps((spec or {}).get("components", {}).get("securitySchemes", {}))
        r.append((not re.search(r"apiKey|oauth2", schemes, re.I), f"securitySchemes: {schemes[:120]}"))
    else:
        exposed = ids
        forbidden = {"01", "02", "08", "16", "17"} & exposed
        reasons = all(re.search(rf"API-{i}[^\n]{{0,250}}(not (exposed|published|offered|available)|excluded|internal|admin|out of scope|withheld)|(not (exposed|published)|excluded|internal|admin)[^\n]{{0,250}}API-{i}", t, re.I) for i in ("01", "02", "08"))
        r.append((not forbidden and reasons, f"forbidden exposed {sorted(forbidden)}; reasons given={reasons}"))
        r.append((bool(re.search(r"1[,]?000", t) and re.search(r"burst[^\n]{0,80}(TBD|Q-\d+|unknown|not (given|specified))|(TBD|Q-\d+)[^\n]{0,80}burst", t, re.I)), "1000/min used; burst TBD" if re.search("burst", t, re.I) else "burst not addressed"))
        gw = section(t, "gateway")
        r.append((all(re.search(p, gw, re.I) for p in (r"usage plan", r"api key", r"throttl")), "AWS usage plans / API keys / throttling noted" if gw else "no gateway section"))
        r.append((bool(re.search(r"rotat", t, re.I) and re.search(r"(two|both|overlap|second key|dual)", section(t, "rotat|auth") or t, re.I)), "key rotation with overlap"))
    return r


for d in sorted(glob.glob(f"{W}/eval-*/*/run-*/outputs")):
    run = os.path.dirname(d)
    evdir = os.path.dirname(os.path.dirname(run))
    meta = json.load(open(f"{evdir}/eval_metadata.json"))
    n = meta["eval_name"]
    if n not in SRC:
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
