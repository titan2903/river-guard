"""Find the page of each Heading1-3 of a .docx in its rendered PDF.

Usage: python3 docx-toc-pages.py doc.docx rendered.pdf pages.json
Writes {heading text: page number} for fill-docx-toc.py.
"""
import html
import json
import re
import subprocess
import sys
import zipfile

docx, pdf, out = sys.argv[1:4]
doc = zipfile.ZipFile(docx).read("word/document.xml").decode("utf8")
heads = [html.unescape("".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", m.group(1))))
         for m in re.finditer(r'<w:pStyle w:val="Heading[1-3]" />(.*?)</w:p>', doc, re.S)]

info = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True, check=True).stdout
n = int(re.search(r"Pages:\s+(\d+)", info).group(1))


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


pages = [norm(subprocess.run(["pdftotext", "-f", str(i), "-l", str(i), "-layout", pdf, "-"],
                             capture_output=True, text=True, check=True).stdout) for i in range(1, n + 1)]
# skip the TOC pages, then find headings in document order
start = max(i for i, t in enumerate(pages) if "Daftar Isi" in t) + 1
res, p = {}, start
for h in heads:
    key = norm(h)[:40]
    q = p
    while q < n and key not in pages[q]:
        q += 1
    if q == n:
        print("not found:", h, file=sys.stderr)
        continue
    res[h], p = q + 1, q
json.dump(res, open(out, "w", encoding="utf8"), ensure_ascii=False)
print(f"{len(res)}/{len(heads)} headings located")
