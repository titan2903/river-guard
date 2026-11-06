"""Fill the empty TOC field that pandoc writes into a .docx with real entries.

Pandoc only inserts a TOC field code; Word fills it after "Update field", while
Google Docs / OnlyOffice / LibreOffice show it empty. This script writes the
entries as the field's cached result (hyperlinked, dotted leader, page number),
so the TOC is visible everywhere and Word can still refresh it.

Usage: python3 fill-docx-toc.py in.docx out.docx [pages.json]
pages.json maps heading text -> page number (from a rendered PDF); without it
the page column shows "0".
"""
import html
import json
import re
import sys
import zipfile
from xml.sax.saxutils import escape

src, dst = sys.argv[1], sys.argv[2]
pages = json.load(open(sys.argv[3], encoding="utf8")) if len(sys.argv) > 3 else {}

with zipfile.ZipFile(src) as z:
    files = {n: z.read(n) for n in z.namelist()}
doc = files["word/document.xml"].decode("utf8")
styles = files["word/styles.xml"].decode("utf8")

HEAD = re.compile(r'<w:p><w:pPr><w:pStyle w:val="Heading([1-3])" />(.*?)</w:p>', re.S)
entries = []


def mark(m):
    level, rest = m.group(1), m.group(2)
    text = "".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", rest))
    text = html.unescape(text)
    n = len(entries)
    name = f"_TocRG{n:03d}"
    entries.append((int(level), text, name))
    return (f'<w:p><w:pPr><w:pStyle w:val="Heading{level}" />'
            f'<w:bookmarkStart w:id="{9000 + n}" w:name="{name}" />'
            f'{rest.replace("</w:pPr>", "</w:pPr>", 1)}<w:bookmarkEnd w:id="{9000 + n}" /></w:p>')


# bookmark must sit after </w:pPr>; move it there
doc = HEAD.sub(mark, doc)
doc = re.sub(r'(<w:pStyle w:val="Heading[1-3]" />)(<w:bookmarkStart [^>]*/>)(.*?</w:pPr>)',
             r"\1\3\2", doc, flags=re.S)

FIELD = '<w:fldChar w:fldCharType="separate" /><w:fldChar w:fldCharType="end" /></w:r></w:p>'
assert doc.count(FIELD) == 1, "pandoc TOC field not found"

rows = []
for level, text, name in entries:
    page = str(pages.get(text, 0))
    rows.append(
        f'<w:p><w:pPr><w:pStyle w:val="TOC{level}" /></w:pPr>'
        f'<w:hyperlink w:anchor="{name}" w:history="1">'
        f'<w:r><w:t xml:space="preserve">{escape(text)}</w:t></w:r>'
        f'<w:r><w:tab /></w:r><w:r><w:t>{page}</w:t></w:r></w:hyperlink></w:p>')
# first entry shares the paragraph that opens the field; last closes it
first = rows[0].replace("<w:p><w:pPr>", "", 1).split("</w:pPr>", 1)[1]
body = first[:-len("</w:p>")] + "</w:p>" + "".join(rows[1:-1])
last = rows[-1][:-len("</w:p>")] + '<w:r><w:fldChar w:fldCharType="end" /></w:r></w:p>'
doc = doc.replace(FIELD, '<w:fldChar w:fldCharType="separate" /></w:r>' + body + last)
# give the field-opening paragraph the TOC1 style
doc = doc.replace('<w:p><w:r><w:fldChar w:fldCharType="begin" w:dirty="true" />',
                  '<w:p><w:pPr><w:pStyle w:val="TOC1" /></w:pPr><w:r><w:fldChar w:fldCharType="begin" w:dirty="true" />', 1)

if 'w:styleId="TOC1"' not in styles:
    toc = "".join(
        f'<w:style w:type="paragraph" w:styleId="TOC{i}"><w:name w:val="toc {i}" />'
        f'<w:basedOn w:val="Normal" /><w:next w:val="Normal" /><w:uiPriority w:val="39" /><w:unhideWhenUsed />'
        f'<w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9060" /></w:tabs>'
        f'<w:spacing w:before="0" w:after="60" /><w:ind w:left="{(i - 1) * 240}" /></w:pPr>'
        f'{"<w:rPr><w:b /></w:rPr>" if i == 1 else ""}</w:style>'
        for i in (1, 2, 3))
    styles = styles.replace("</w:styles>", toc + "</w:styles>")

files["word/document.xml"] = doc.encode("utf8")
files["word/styles.xml"] = styles.encode("utf8")
with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
    for n, data in files.items():
        z.writestr(n, data)
print(f"{len(entries)} TOC entries")
