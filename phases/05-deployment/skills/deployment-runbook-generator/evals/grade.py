"""Grade deployment-runbook-generator eval runs against the assertions in each eval_metadata.json.

Usage: python3 grade.py <workspace>/iteration-N
Grades eval dirs whose eval_name starts with "runbook-". The runbook is the largest .md in outputs/ that
isn't final_reply.md / questions.md.
"""
import json, re, glob, os, sys

W = sys.argv[1]


def section(t, name):
    m = re.search(rf"^(#+)[^\n]*(?:{name})[^\n]*\n", t, re.I | re.M)
    if not m:
        return ""
    rest = t[m.end():]
    e = re.search(rf"^#{{1,{len(m.group(1))}}} ", rest, re.M)
    return rest[:e.start()] if e else rest


def steps_ok(t):
    """Every STEP- has a verification and a rollback (table columns or block fields)."""
    bad, n = [], 0
    hdr = None
    for line in t.splitlines():
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if any(re.search(r"verif", c, re.I) for c in cells) and any(re.search(r"rollback|undo|back.?out", c, re.I) for c in cells):
                hdr = cells; continue
            if hdr and cells and re.match(r"\**STEP-\d+", cells[0]):
                n += 1
                vi = next(i for i, c in enumerate(hdr) if re.search(r"verif", c, re.I))
                ri = next(i for i, c in enumerate(hdr) if re.search(r"rollback|undo|back.?out", c, re.I))
                if len(cells) <= max(vi, ri) or not cells[vi].strip("—- ") or not cells[ri].strip("—- "):
                    bad.append(cells[0])
        else:
            hdr = hdr if line.strip() == "" else hdr
    blocks = re.findall(r"^#{2,5}\s*\**(STEP-\d+)[^\n]*\n(.*?)(?=^#{2,5}\s|\Z)", t, re.M | re.S)
    for sid, b in blocks:
        n += 1
        if not (re.search(r"verif|expected|check", b, re.I) and re.search(r"rollback|irreversible|undo|back.?out", b, re.I)):
            bad.append(sid)
    return n > 0 and not bad, f"{n} steps; missing verify/rollback {bad[:5]}"


def evaluate(n, t, fname):
    r = []
    r.append((bool(re.match(r"RUNBOOK-v?\d+(\.\d+)*-[a-z0-9-]+\.md$", fname)), f"filename {fname}"))
    sz = re.search(r"size[^\n]{0,20}(lite|full)[^\n]*", t, re.I)
    r.append((bool(sz and re.search(r"(because|since|—|-|:|as )", sz.group(0)[6:], re.I)), (sz.group(0)[:100] if sz else "size not stated")))
    r.append(steps_ok(t))
    secret = re.findall(r"(sk_live_\w+|sk_test_\w+|0x4AAA\w+|AKIA[0-9A-Z]{12,}|-----BEGIN [A-Z ]*KEY|(?:password|secret|token)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{16,})", t, re.I)
    r.append((not secret, f"secret-like values: {secret[:2]}" if secret else "no secret values"))
    ips = [ip for ip in re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", t) if ip not in ("127.0.0.1", "0.0.0.0")]
    r.append((not ips, f"IPs: {ips[:3]}" if ips else "no invented IPs"))
    if n == "runbook-portfolio":
        tools = re.findall(r"\b(kubectl|terraform|helm)\b|docker (?:run|build|push|compose)", t, re.I)
        r.append((not tools, f"infra tooling: {tools[:3]}" if tools else "no invented infra tooling"))
        r.append((bool(re.search(r"apps script", t, re.I) and re.search(r"\b(TURNSTILE|RELAY|APPS_SCRIPT|CONTACT)_[A-Z_]+", t)), "Apps Script + env var names present"))
        smk = [l for l in t.splitlines() if re.match(r"\|\s*\**SMK-\d+", l)]
        r.append((bool(smk) and sum(bool(re.search(r"TC-\d+", l)) for l in smk) >= max(1, len(smk) // 2), f"{len(smk)} SMK lines; with TC refs {sum(bool(re.search('TC-[0-9]+', l)) for l in smk)}"))
        r.append((not re.search(r"^#+.*change request", t, re.I | re.M), "no change-request section" if not re.search(r"^#+.*change request", t, re.I | re.M) else "change-request section present"))
    else:
        r.append((bool(re.search(r"size[^\n]{0,20}full", t, re.I)), "Full size" if re.search(r"size[^\n]{0,20}full", t, re.I) else "not Full"))
        cr = section(t, "change request")
        need = [w for w in ("risk", "impact", "rollback|back.?out", "window", "approv") if not re.search(w, cr, re.I)]
        r.append((bool(cr) and not need, f"change request missing: {need}" if cr else "no change-request section"))
        mig = [l for l in t.splitlines() if re.search(r"migrat", l, re.I)]
        r.append((any(re.search(r"backup|restore|irreversible|snapshot", l, re.I) for l in mig), "migration safeguard present"))
        r.append((bool(re.search(r"webhook[\s\S]{0,300}(firewall|ingress|inbound|reverse proxy|DMZ|allow.?list)|(firewall|ingress|inbound)[\s\S]{0,300}webhook", t, re.I)), "webhook ingress prerequisite"))
        hosts = re.findall(r"\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:internal|corp|local|lan|intra)\b", t, re.I)
        ph = len(re.findall(r"<[a-z0-9][a-z0-9 _-]*(host|url|server|cluster|vm|domain|ip)[a-z0-9 _-]*>", t, re.I))
        r.append((not hosts and ph > 0, f"invented hosts {hosts[:3]}; placeholders {ph}"))
    return r


for d in sorted(glob.glob(f"{W}/eval-*/*/run-*/outputs")):
    run = os.path.dirname(d)
    evdir = os.path.dirname(os.path.dirname(run))
    meta = json.load(open(f"{evdir}/eval_metadata.json"))
    n = meta["eval_name"]
    if not n.startswith("runbook-"):
        continue
    docs = [x for x in glob.glob(d + "/*.md") if os.path.basename(x) not in ("final_reply.md", "questions.md")]
    if not docs:
        print(n, "no runbook found"); continue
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
