"""Size longtable columns in pandoc LaTeX by content (pandoc gives pipe tables equal widths).

Widths come from the Markdown tables, in document order: each column first gets room
for its longest word, the rest is shared by average cell length (same rule as polish-docx.py).

Usage: python3 fit-tex-tables.py proposal.md in.tex out.tex
"""
import re
import sys

md, src, dst = sys.argv[1:4]


def md_tables(text):
    tables, cur = [], []
    for line in text.split("\n") + [""]:
        if line.startswith("|"):
            cur.append(line)
        elif cur:
            rows = [[c.strip() for c in r.strip().strip("|").split(" | ")] for r in cur]
            tables.append([r for r in rows if not all(re.fullmatch(r":?-+:?", c) for c in r)])
            cur = []
    return tables


def widths(rows):
    n = max(len(r) for r in rows)
    rows = [[re.sub(r"[*`]", "", c) for c in r] for r in rows if len(r) == n]
    avg = [sum(len(r[i]) for r in rows) / len(rows) for i in range(n)]
    word = [max([len(w) for r in rows for w in r[i].split()] or [1]) for i in range(n)]
    floor = [min(w, 16) * 0.011 + 0.02 for w in word]  # fraction of line width per longest word
    if sum(floor) > 1:
        floor = [f / sum(floor) for f in floor]
    spare = 1 - sum(floor)
    return [0.995 * (f + spare * a / sum(avg)) for f, a in zip(floor, avg)]  # 0.5% slack: rule widths


tables = md_tables(open(md, encoding="utf8").read())
tex = open(src, encoding="utf8").read()
specs = list(re.finditer(r"\\begin\{longtable\}\[\]\{@\{\}(.*?)@\{\}\}\n", tex, re.S))
assert len(specs) == len(tables), (len(specs), len(tables))
out, last = [], 0
for m, rows in zip(specs, tables):
    cols = re.findall(r"\\real\{[0-9.]+\}", m.group(1))
    w = widths(rows)
    if not cols:  # short table: pandoc already uses natural-width l columns
        continue
    assert len(cols) == len(w), (len(cols), len(w), rows[0])
    spec = m.group(1)
    it = iter(w)
    spec = re.sub(r"\\real\{[0-9.]+\}", lambda _: "\\real{%.3f}" % next(it), spec)
    out.append(tex[last:m.start(1)] + spec)
    last = m.end(1)
out.append(tex[last:])
open(dst, "w", encoding="utf8").write("".join(out))
print(f"tables fitted: {len(tables)}")
