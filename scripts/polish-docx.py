"""Tidy a pandoc-generated proposal .docx (run before fill-docx-toc.py).

- table columns sized by content (pandoc gives pipe tables equal widths)
- horizontal rules ("---") removed: headings already separate sections
- body starts on a new page after the table of contents

Usage: python3 polish-docx.py in.docx out.docx
"""
import html
import re
import sys
import zipfile

TEXT_WIDTH = 11906 - 2 * 1418  # A4 minus margins from make-reference-docx.py, in twips

src, dst = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(src) as z:
    files = {n: z.read(n) for n in z.namelist()}
doc = files["word/document.xml"].decode("utf8")


def cell_text(tc):
    return html.unescape(" ".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", tc)))


def fit(tbl):
    rows = re.findall(r"<w:tr>.*?</w:tr>", tbl, re.S)
    cells = [re.findall(r"<w:tc>.*?</w:tc>", r, re.S) for r in rows]
    n = max(len(c) for c in cells)
    cells = [c for c in cells if len(c) == n]
    texts = [[cell_text(c) for c in row] for row in cells]
    avg = [sum(len(r[i]) for r in texts) / len(texts) for i in range(n)]
    word = [max([len(w) for r in texts for w in r[i].split()] or [1]) for i in range(n)]
    # every column first gets room for its longest word (~105 twips/char at 9.5 pt
    # plus cell margins); the remaining width is shared by average content length
    floor = [min(wd, 16) * 105 + 260 for wd in word]
    if sum(floor) > TEXT_WIDTH:
        floor = [f * TEXT_WIDTH // sum(floor) for f in floor]
    spare = TEXT_WIDTH - sum(floor)
    tw = [int(f + spare * a / sum(avg)) for f, a in zip(floor, avg)]
    grid = "<w:tblGrid>" + "".join(f'<w:gridCol w:w="{x}" />' for x in tw) + "</w:tblGrid>"
    tbl = re.sub(r"<w:tblGrid>.*?</w:tblGrid>", grid, tbl, count=1, flags=re.S)
    tbl = tbl.replace('<w:tblW w:type="pct" w:w="5000" />', f'<w:tblW w:type="dxa" w:w="{TEXT_WIDTH}" />')

    def fix_row(r):
        k = iter(tw)
        return re.sub(r"<w:tc><w:tcPr\s*/>|<w:tc><w:tcPr>",
                      lambda m: f'<w:tc><w:tcPr><w:tcW w:w="{next(k)}" w:type="dxa" />'
                      + ("</w:tcPr>" if m.group(0).endswith("/>") else ""), r)
    return re.sub(r"<w:tr>.*?</w:tr>", lambda m: fix_row(m.group(0)) if len(re.findall("<w:tc>", m.group(0))) == n else m.group(0), tbl, flags=re.S)


MAX_CX = TEXT_WIDTH * 635                # twips -> EMU
MAX_CY = int((16838 - 2 * 1418) * 635 * 0.55)  # tall flowcharts: at most ~55% of the text height


def shrink(m):
    cx, cy = int(m.group(1)), int(m.group(2))
    k = min(1.0, MAX_CX / cx, MAX_CY / cy)
    return f'cx="{int(cx * k)}" cy="{int(cy * k)}"'


# images: same scale on wp:extent and a:ext so the picture is not cropped by the page
doc = re.sub(r'cx="(\d+)" cy="(\d+)"', shrink, doc)

doc, ntab = re.subn(r"<w:tbl>.*?</w:tbl>", lambda m: fit(m.group(0)), doc, flags=re.S)
doc, nhr = re.subn(r'<w:p><w:r><w:pict><v:rect [^>]*o:hr="t"[^>]*/></w:pict></w:r></w:p>', "", doc)
# first heading after the TOC opens the body on a fresh page
doc = doc.replace('<w:p><w:pPr><w:pStyle w:val="Heading1" />',
                  '<w:p><w:pPr><w:pStyle w:val="Heading1" /><w:pageBreakBefore />', 1)

files["word/document.xml"] = doc.encode("utf8")
ct = files["[Content_Types].xml"].decode("utf8")
if 'Extension="jpg"' not in ct:  # pandoc only adds per-file overrides; strict validators want the extension default
    ct = ct.replace('<Default Extension="xml"', '<Default Extension="jpg" ContentType="image/jpeg" /><Default Extension="xml"', 1)
    files["[Content_Types].xml"] = ct.encode("utf8")
with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
    for name, data in files.items():
        z.writestr(name, data)
print(f"tables fitted: {ntab}, rules removed: {nhr}")
