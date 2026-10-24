#!/usr/bin/env python3
"""Report where a document's words go, and what repeats. Informational: always exits 0.

Usage:
  python3 doc_stats.py <doc.md> [<doc2.md> ...] [--source <file>]

For each document: total words, words per H2 section (with % of the document), words inside table cells
vs prose. With --source, the ratio of document size to source size. With several documents: table rows
whose first cell (an entity or term name) appears in more than one document, and long lines repeated
verbatim. Warnings (WARN) point at likely bloat; they are prompts to look, not failures.
"""
import re, sys, collections

ID_ONLY = re.compile(r"^[A-Z]{1,6}-?\d+(\.\d+)*$")
# Document Control fields and other boilerplate labels: repeating these is expected, not a duplicated definition
BOILERPLATE = {"document id", "date", "prepared by", "project", "source", "version", "status", "initiative",
               "discovery mode", "report id", "owner", "author", "name", "role", "decision", "pending"}


def words(s):
    return len(s.split())


def read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def sections(text):
    out, cur, buf = [], "(before first heading)", []
    for line in text.splitlines():
        m = re.match(r"##\s+(.*)", line)
        if m and not line.startswith("###"):
            out.append((cur, "\n".join(buf)))
            cur, buf = m.group(1).strip(), []
        else:
            buf.append(line)
    out.append((cur, "\n".join(buf)))
    return [(n, b) for n, b in out if words(b)]


def table_words(text):
    t = 0
    for line in text.splitlines():
        if line.lstrip().startswith("|") and not re.match(r"^\s*\|[\s:|-]+\|\s*$", line):
            t += words(line.replace("|", " "))
    return t


def first_cells(text):
    """First-column values of table body rows (header rows and version-like values skipped)."""
    cells, in_table, header_seen = set(), False, False
    for line in text.splitlines():
        is_row = line.lstrip().startswith("|")
        if not is_row:
            in_table = header_seen = False
            continue
        if re.match(r"^\s*\|[\s:|-]+\|\s*$", line):  # the |---| separator: next rows are body rows
            header_seen = True
            continue
        if not header_seen:  # the header row of this table
            continue
        c = [x.strip().strip("*`") for x in line.strip().strip("|").split("|")]
        v = c[0] if c else ""
        if v and not ID_ONLY.match(v) and not re.match(r"^[\d.\-/: ]+$", v) and len(v) < 60 and v.lower() not in BOILERPLATE and v not in ("—", "-", "TBD"):
            cells.add(v)
    return cells


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__); return
    source = None
    if "--source" in argv:
        i = argv.index("--source")
        source = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    docs = {p: read(p) for p in argv}
    for p, t in docs.items():
        total = words(t)
        tw = table_words(t)
        print(f"\n{p}\n  total {total} words; {tw} in tables ({100 * tw // max(total, 1)}%), {total - tw} in prose")
        for name, body in sorted(sections(t), key=lambda x: -words(x[1]))[:8]:
            w = words(body)
            flag = "  WARN >25% of document" if total and w / total > 0.25 else ""
            print(f"  {w:6d}  {100 * w // max(total, 1):3d}%  {name[:60]}{flag}")
        if source:
            sw = words(read(source))
            ratio = total / max(sw, 1)
            note = "  WARN longer than its source: look for restated rules, design detail, repeated definitions" if ratio > 1 else ""
            print(f"  source {sw} words -> document is {ratio:.2f}x the source{note}")
    if len(docs) > 1:
        if source:
            sw = words(read(source)); tot = sum(words(t) for t in docs.values())
            print(f"\nall {len(docs)} documents together: {tot} words = {tot / max(sw, 1):.2f}x the source ({sw} words)")
        owners = collections.defaultdict(set)
        for p, t in docs.items():
            for c in first_cells(t):
                owners[c].add(p)
        dup = sorted(k for k, v in owners.items() if len(v) > 1)
        print(f"\nterms defined in the first column of tables in 2+ documents: {len(dup)}")
        for k in dup[:25]:
            print(f"  - {k}  ({len(owners[k])} documents)")
        if dup:
            print("  WARN define each once and cite it elsewhere (or merge the documents)")
        seen = collections.defaultdict(set)
        for p, t in docs.items():
            for line in t.splitlines():
                s = line.strip()
                if words(s) >= 8 and not re.match(r"^\|[\s:|-]+\|$", s):
                    seen[s].add(p)
        rep = [s for s, v in seen.items() if len(v) > 1]
        print(f"long lines (8+ words) repeated verbatim across documents: {len(rep)} ({sum(words(s) for s in rep)} words)")


if __name__ == "__main__":
    main(sys.argv[1:])
