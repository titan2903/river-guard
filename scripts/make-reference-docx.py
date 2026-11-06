"""Build scripts/reference.docx: the pandoc style template for the proposal .docx.

Starts from pandoc's default reference.docx and sets A4 page, 2.5 cm margins,
page-number footer, Calibri body / Cambria headings, bordered tables with a
shaded header row, and a shaded block for formulas (code blocks).

Usage: python3 make-reference-docx.py out.docx
"""
import re
import subprocess
import sys
import zipfile

out = sys.argv[1]
raw = subprocess.run(["pandoc", "--print-default-data-file", "reference.docx"],
                     capture_output=True, check=True).stdout
src = zipfile.ZipFile(__import__("io").BytesIO(raw))
files = {n: src.read(n) for n in src.namelist()}

ACCENT = "0B5563"  # deep teal: water / environment
LIGHT = "E3EFF1"
GRID = "9DB8BE"


styles = files["word/styles.xml"].decode("utf8")


def replace_style(sid, new):
    global styles
    pat = re.compile(r'<w:style [^>]*w:styleId="%s".*?</w:style>' % sid, re.S)
    assert pat.search(styles), sid
    styles = pat.sub(lambda m: new, styles, count=1)


def font(name):
    return f'<w:rFonts w:ascii="{name}" w:hAnsi="{name}" w:eastAsia="{name}" w:cs="{name}" />'


styles = re.sub(r"<w:docDefaults>.*?</w:docDefaults>", f"""<w:docDefaults>
<w:rPrDefault><w:rPr>{font("Calibri")}<w:sz w:val="22" /><w:szCs w:val="22" /><w:lang w:val="id-ID" w:eastAsia="en-US" w:bidi="ar-SA" /></w:rPr></w:rPrDefault>
<w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="276" w:lineRule="auto" /></w:pPr></w:pPrDefault>
</w:docDefaults>""", styles, flags=re.S)

replace_style("BodyText", """<w:style w:type="paragraph" w:styleId="BodyText"><w:name w:val="Body Text" /><w:basedOn w:val="Normal" /><w:link w:val="BodyTextChar" /><w:qFormat />
<w:pPr><w:spacing w:before="0" w:after="140" /><w:jc w:val="both" /></w:pPr></w:style>""")
replace_style("FirstParagraph", """<w:style w:type="paragraph" w:customStyle="1" w:styleId="FirstParagraph"><w:name w:val="First Paragraph" /><w:basedOn w:val="BodyText" /><w:next w:val="BodyText" /><w:qFormat /></w:style>""")
replace_style("Compact", """<w:style w:type="paragraph" w:customStyle="1" w:styleId="Compact"><w:name w:val="Compact" /><w:basedOn w:val="BodyText" /><w:qFormat />
<w:pPr><w:spacing w:before="20" w:after="40" w:line="252" w:lineRule="auto" /><w:jc w:val="left" /></w:pPr></w:style>""")

replace_style("Title", f"""<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title" /><w:basedOn w:val="Normal" /><w:next w:val="BodyText" /><w:link w:val="TitleChar" /><w:uiPriority w:val="10" /><w:qFormat />
<w:pPr><w:spacing w:before="1800" w:after="240" w:line="240" w:lineRule="auto" /><w:jc w:val="center" /></w:pPr>
<w:rPr>{font("Cambria")}<w:b /><w:color w:val="{ACCENT}" /><w:sz w:val="48" /><w:szCs w:val="48" /></w:rPr></w:style>""")
replace_style("Author", f"""<w:style w:type="paragraph" w:customStyle="1" w:styleId="Author"><w:name w:val="Author" /><w:basedOn w:val="Normal" /><w:next w:val="BodyText" /><w:qFormat />
<w:pPr><w:keepNext /><w:spacing w:before="120" w:after="120" /><w:jc w:val="center" /></w:pPr>
<w:rPr><w:caps /><w:color w:val="404040" /><w:spacing w:val="20" /><w:sz w:val="26" /><w:szCs w:val="26" /></w:rPr></w:style>""")

for lvl, size, before, after, extra in [
        (1, 32, 360, 160, f'<w:pBdr><w:bottom w:val="single" w:sz="8" w:space="4" w:color="{ACCENT}" /></w:pBdr>'),
        (2, 28, 320, 120, ""),
        (3, 24, 240, 80, ""),
        (4, 22, 200, 60, "")]:
    color = ACCENT if lvl < 4 else "404040"
    replace_style(f"Heading{lvl}", f"""<w:style w:type="paragraph" w:styleId="Heading{lvl}"><w:name w:val="heading {lvl}" /><w:basedOn w:val="Normal" /><w:next w:val="BodyText" /><w:link w:val="Heading{lvl}Char" /><w:uiPriority w:val="9" /><w:unhideWhenUsed /><w:qFormat />
<w:pPr><w:keepNext /><w:keepLines />{extra}<w:spacing w:before="{before}" w:after="{after}" /><w:outlineLvl w:val="{lvl - 1}" /></w:pPr>
<w:rPr>{font("Cambria")}<w:b /><w:color w:val="{color}" /><w:sz w:val="{size}" /><w:szCs w:val="{size}" /></w:rPr></w:style>""")

replace_style("TOCHeading", f"""<w:style w:type="paragraph" w:styleId="TOCHeading"><w:name w:val="TOC Heading" /><w:basedOn w:val="Heading1" /><w:next w:val="BodyText" /><w:uiPriority w:val="39" /><w:unhideWhenUsed /><w:qFormat />
<w:pPr><w:pageBreakBefore /><w:outlineLvl w:val="9" /></w:pPr></w:style>""")

replace_style("BlockText", f"""<w:style w:type="paragraph" w:styleId="BlockText"><w:name w:val="Block Text" /><w:basedOn w:val="BodyText" /><w:next w:val="BodyText" /><w:uiPriority w:val="9" /><w:unhideWhenUsed /><w:qFormat />
<w:pPr><w:pBdr><w:left w:val="single" w:sz="18" w:space="8" w:color="{ACCENT}" /></w:pBdr><w:shd w:val="clear" w:color="auto" w:fill="{LIGHT}" /><w:ind w:left="240" w:right="240" /></w:pPr></w:style>""")

replace_style("Table", f"""<w:style w:type="table" w:default="1" w:styleId="Table"><w:name w:val="Table" /><w:basedOn w:val="TableNormal" /><w:uiPriority w:val="59" /><w:qFormat />
<w:pPr><w:spacing w:before="0" w:after="0" /></w:pPr><w:rPr><w:sz w:val="19" /><w:szCs w:val="19" /></w:rPr>
<w:tblPr><w:tblInd w:w="0" w:type="dxa" />
<w:tblBorders><w:top w:val="single" w:sz="4" w:space="0" w:color="{GRID}" /><w:left w:val="single" w:sz="4" w:space="0" w:color="{GRID}" /><w:bottom w:val="single" w:sz="4" w:space="0" w:color="{GRID}" /><w:right w:val="single" w:sz="4" w:space="0" w:color="{GRID}" /><w:insideH w:val="single" w:sz="4" w:space="0" w:color="{GRID}" /><w:insideV w:val="single" w:sz="4" w:space="0" w:color="{GRID}" /></w:tblBorders>
<w:tblCellMar><w:top w:w="60" w:type="dxa" /><w:left w:w="100" w:type="dxa" /><w:bottom w:w="60" w:type="dxa" /><w:right w:w="100" w:type="dxa" /></w:tblCellMar></w:tblPr>
<w:tblStylePr w:type="firstRow"><w:rPr><w:b /><w:color w:val="FFFFFF" /></w:rPr><w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="{ACCENT}" /><w:vAlign w:val="center" /></w:tcPr></w:tblStylePr>
</w:style>""")

# code blocks hold the design formulas: shade them like a formula box
styles = styles.replace("</w:styles>", f"""<w:style w:type="paragraph" w:customStyle="1" w:styleId="SourceCode"><w:name w:val="Source Code" /><w:basedOn w:val="Normal" /><w:link w:val="VerbatimChar" /><w:qFormat />
<w:pPr><w:shd w:val="clear" w:color="auto" w:fill="F2F5F6" /><w:spacing w:before="60" w:after="160" w:line="240" w:lineRule="auto" /><w:ind w:left="240" w:right="240" /></w:pPr>
<w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas" /><w:sz w:val="19" /></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Footer"><w:name w:val="footer" /><w:basedOn w:val="Normal" /><w:pPr><w:spacing w:after="0" /><w:jc w:val="center" /></w:pPr><w:rPr><w:color w:val="808080" /><w:sz w:val="18" /></w:rPr></w:style>
</w:styles>""")
styles = re.sub(r'(<w:style [^>]*w:styleId="VerbatimChar">.*?<w:rPr>).*?(</w:rPr>)',
                r'\1<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" /><w:sz w:val="19" />\2', styles, flags=re.S)
styles = re.sub(r'(<w:style [^>]*w:styleId="Hyperlink">.*?<w:rPr>).*?(</w:rPr>)',
                rf'\1<w:color w:val="{ACCENT}" />\2', styles, flags=re.S)
files["word/styles.xml"] = styles.encode("utf8")

# page: A4, 2.5 cm margins, centred page number in the footer
files["word/footer1.xml"] = b"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:p><w:pPr><w:pStyle w:val="Footer" /></w:pPr>
<w:r><w:fldChar w:fldCharType="begin" /></w:r><w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate" /></w:r><w:r><w:t>1</w:t></w:r><w:r><w:fldChar w:fldCharType="end" /></w:r></w:p></w:ftr>"""
rels = files["word/_rels/document.xml.rels"].decode("utf8")
rels = rels.replace("</Relationships>", '<Relationship Id="rIdFooter1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml" /></Relationships>')
files["word/_rels/document.xml.rels"] = rels.encode("utf8")
ct = files["[Content_Types].xml"].decode("utf8")
ct = ct.replace("</Types>", '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml" /></Types>')
files["[Content_Types].xml"] = ct.encode("utf8")
doc = files["word/document.xml"].decode("utf8")
sect = ('<w:sectPr><w:footerReference w:type="default" r:id="rIdFooter1" />'
        '<w:pgSz w:w="11906" w:h="16838" />'
        '<w:pgMar w:top="1418" w:right="1418" w:bottom="1418" w:left="1418" w:header="709" w:footer="567" w:gutter="0" />'
        '</w:sectPr>')
doc, n = re.subn(r"<w:sectPr\b.*?</w:sectPr>|<w:sectPr\s*/>", sect, doc, flags=re.S)
if not n:
    doc = doc.replace("</w:body>", sect + "</w:body>")
if 'xmlns:r=' not in doc[:2000]:
    doc = doc.replace("<w:document ", '<w:document xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" ', 1)
files["word/document.xml"] = doc.encode("utf8")

with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for name, data in files.items():
        z.writestr(name, data)
print("wrote", out)
