#!/usr/bin/env bash
# Build the proposal .docx from the .md: pandoc + house style + filled TOC.
# Page numbers in the TOC come from an OnlyOffice render (x2t); Word may differ slightly.
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$(getent passwd "$(id -un)" | cut -d: -f6)/bin:$PATH"  # pandoc lives in ~/bin
P="docs/proposal/Proposal Proyek AIoT - RIVER-GUARD"
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT

python3 -I scripts/make-reference-docx.py "$T/reference.docx"
pandoc -f markdown-smart+lists_without_preceding_blankline+autolink_bare_uris "$P.md" --toc \
  -M toc-title="Daftar Isi" -M title="Proposal Proyek Inovasi IoT & Edge AI" -M author=RIVER-GUARD \
  --reference-doc="$T/reference.docx" --lua-filter scripts/render-mermaid-docx.lua -o "$T/raw.docx"
python3 -I scripts/polish-docx.py "$T/raw.docx" "$T/polished.docx"
python3 -I scripts/fill-docx-toc.py "$T/polished.docx" "$T/pass1.docx"

X=/opt/onlyoffice/desktopeditors/converter
FONTS="${ONLYOFFICE_FONTS:-$(getent passwd "$(id -un)" | cut -d: -f6)/.local/share/onlyoffice/desktopeditors/data/fonts}"
if [[ -x "$X/x2t" && -f "$FONTS/AllFonts.js" ]]; then
  cat > "$T/x2t.xml" <<XML
<?xml version="1.0" encoding="utf-8"?>
<TaskQueueDataConvert><m_sFileFrom>$T/pass1.docx</m_sFileFrom><m_sFileTo>$T/pass1.pdf</m_sFileTo><m_nFormatTo>513</m_nFormatTo><m_sAllFontsPath>$FONTS/AllFonts.js</m_sAllFontsPath><m_sFontDir>$FONTS</m_sFontDir></TaskQueueDataConvert>
XML
  LD_LIBRARY_PATH=$X "$X/x2t" "$T/x2t.xml" >/dev/null 2>&1
  python3 -I scripts/docx-toc-pages.py "$T/pass1.docx" "$T/pass1.pdf" "$T/pages.json"
  python3 -I scripts/fill-docx-toc.py "$T/polished.docx" "$P.docx" "$T/pages.json"
else
  echo "OnlyOffice x2t not found: TOC page numbers left as 0 (update the field in Word)" >&2
  cp "$T/pass1.docx" "$P.docx"
fi
echo "wrote $P.docx"
