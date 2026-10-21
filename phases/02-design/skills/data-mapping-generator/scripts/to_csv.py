#!/usr/bin/env python3
"""Export the field-mapping and value-map tables of a data-mapping-generator document to CSV.

Usage: python3 to_csv.py <MAP-….md> <out.csv>

Writes one CSV with a "Table" column: "field" rows come from the "Field Mappings" table (rows whose first
cell is FM-nn) and "value" rows from the "Value Maps" tables (a "Value map" heading name is carried in the
"Group" column). Exits non-zero, listing the problems, if a mapping row has an empty required cell, so a broken
document is noticed instead of silently exported.
"""
import csv, re, sys

FIELD_COLS = ["ID", "Source", "Target", "Transform / cleansing rule", "Required? Default", "Validation", "Sensitivity", "Lossy?", "Status", "Decides"]
VALUE_COLS = ["Source value", "Meaning (source)", "Target value", "Status", "Decides"]


def cells(line):
    parts = line.strip().strip("|").split("|")
    return [p.strip() for p in parts]


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    md = open(sys.argv[1], encoding="utf-8").read()
    rows, problems = [], []
    group = ""
    section = ""
    for line in md.splitlines():
        h = re.match(r"^(#{2,3})\s+(.*)", line)
        if h:
            if h.group(1) == "##":
                section = h.group(2).lower()
                group = ""
            elif "value map" in section:
                group = h.group(2).strip()
            continue
        if not line.lstrip().startswith("|"):
            continue
        c = cells(line)
        if "field mapping" in section and re.match(r"FM-\d+", c[0] if c else ""):
            if len(c) != len(FIELD_COLS):
                problems.append(f"{c[0]}: expected {len(FIELD_COLS)} cells, found {len(c)}"); continue
            miss = [FIELD_COLS[i] for i in (1, 2, 3, 8) if not c[i] or c[i] in ("…", "-")]
            if miss:
                problems.append(f"{c[0]}: missing {', '.join(miss)}")
            rows.append(["field", "", *c])
        elif "value map" in section and len(c) == len(VALUE_COLS) and not set(c[0]) <= set("-: ") and c[0] != VALUE_COLS[0]:
            if not c[2] and "needs decision" not in c[3].lower():
                problems.append(f"value {c[0]}: no target value and not 'Needs decision'")
            rows.append(["value", group, "", c[0], c[2], f"Meaning (source): {c[1]}", "", "", "", "", c[3], c[4]])
    if not rows:
        sys.exit("no FM- rows or value-map rows found")
    with open(sys.argv[2], "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Table", "Group", *FIELD_COLS])
        w.writerows(rows)
    print(f"wrote {len(rows)} rows to {sys.argv[2]}")
    if problems:
        print("PROBLEMS:\n- " + "\n- ".join(problems), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
