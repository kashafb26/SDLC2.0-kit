#!/usr/bin/env python3
"""Export test cases written in the test-case-generator Markdown format to CSV.

Usage:
  python3 to_csv.py <TEST-CASES-….md> <out.csv> [--format generic|testrail|xray]

Each case starts with "### TC-NNN: Title" and has "- **Field:** value" lines, a "**Steps**" numbered
list and an "**Expected result**" list. Steps and expected results are joined with newlines inside one cell.
Exits non-zero (and lists the problems) if a case is missing a required field, so a broken document is
noticed instead of silently exported.
"""
import csv, re, sys

FIELDS = ["Traces", "Level", "Type", "Priority", "Automate", "Status", "Preconditions", "Test data"]
REQUIRED = ["Traces", "Level", "Type", "Priority", "Preconditions"]
COLUMNS = {
    "generic": ["ID", "Title", "Traces", "Level", "Type", "Priority", "Automate", "Status", "Preconditions", "Test data", "Steps", "Expected result"],
    "testrail": ["ID", "Title", "References", "Type", "Priority", "Automation Type", "Preconditions", "Steps", "Expected Result", "Custom Level", "Custom Status", "Custom Test Data"],
    "xray": ["Test ID", "Summary", "Requirement", "Test Type", "Priority", "Labels", "Precondition", "Action", "Expected Result", "Data"],
}


def parse(md):
    cases, problems = [], []
    blocks = re.split(r"(?m)^###\s+(?=TC-\d+)", md)[1:]
    for b in blocks:
        head, _, body = b.partition("\n")
        m = re.match(r"(TC-\d+)\s*[:—-]\s*(.+)", head.strip())
        if not m:
            problems.append(f"unparseable heading: {head[:60]}"); continue
        case = {"ID": m.group(1), "Title": m.group(2).strip()}
        for f in FIELDS:
            fm = re.search(rf"^\s*-\s*\*\*{re.escape(f)}:\*\*\s*(.+)$", body, re.M | re.I)
            case[f] = fm.group(1).strip() if fm else ""
        steps = re.search(r"\*\*Steps\*\*\s*\n(.*?)(?=\n\*\*Expected|\Z)", body, re.S)
        exp = re.search(r"\*\*Expected results?\*\*\s*\n(.*?)(?=\n###|\n## |\Z)", body, re.S | re.I)
        case["Steps"] = "\n".join(l.strip() for l in (steps.group(1) if steps else "").strip().splitlines() if l.strip())
        case["Expected result"] = "\n".join(l.strip().lstrip("-* ").strip() for l in (exp.group(1) if exp else "").strip().splitlines() if l.strip())
        missing = [f for f in REQUIRED if not case[f]] + [f for f in ("Steps", "Expected result") if not case[f]]
        if missing:
            problems.append(f"{case['ID']}: missing {', '.join(missing)}")
        cases.append(case)
    return cases, problems


def row(c, fmt):
    if fmt == "testrail":
        return [c["ID"], c["Title"], c["Traces"], c["Type"], c["Priority"], "Automated" if c["Automate"].lower().startswith("yes") else "None",
                c["Preconditions"], c["Steps"], c["Expected result"], c["Level"], c["Status"], c["Test data"]]
    if fmt == "xray":
        return [c["ID"], c["Title"], c["Traces"], "Manual" if c["Level"].lower().startswith("manual") else "Generic", c["Priority"],
                " ".join(filter(None, [c["Level"], c["Type"]])).replace(" ", "_"), c["Preconditions"], c["Steps"], c["Expected result"], c["Test data"]]
    return [c[k] for k in COLUMNS["generic"]]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    fmt = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--format=")), None)
    if "--format" in sys.argv:
        fmt = sys.argv[sys.argv.index("--format") + 1]
        args = [a for a in args if a != fmt]
    fmt = fmt or "generic"
    if len(args) != 2 or fmt not in COLUMNS:
        sys.exit(__doc__)
    cases, problems = parse(open(args[0], encoding="utf-8").read())
    if not cases:
        sys.exit("No test cases found (expected '### TC-NNN: Title' headings).")
    with open(args[1], "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLUMNS[fmt])
        for c in cases:
            w.writerow(row(c, fmt))
    print(f"Exported {len(cases)} cases to {args[1]} ({fmt}).")
    if problems:
        print("Problems:\n  " + "\n  ".join(problems), file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
