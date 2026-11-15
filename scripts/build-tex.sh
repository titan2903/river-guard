#!/usr/bin/env bash
# Build the proposal .tex and .pdf from the .md: pandoc + Unicode fixes + content-sized table columns.
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$(getent passwd "$(id -un)" | cut -d: -f6)/bin:$PATH"  # pandoc lives in ~/bin
P="docs/proposal/Proposal Proyek AIoT - RIVER-GUARD"
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT

cat > "$T/header.tex" <<'TEX'
\usepackage{newunicodechar}
\newunicodechar{≥}{\ensuremath{\geq}}
\newunicodechar{≤}{\ensuremath{\leq}}
\newunicodechar{≈}{\ensuremath{\approx}}
\newunicodechar{₂}{\textsubscript{2}}
\newunicodechar{₃}{\textsubscript{3}}
\newunicodechar{₄}{\textsubscript{4}}
\newunicodechar{₅}{\textsubscript{5}}
\newunicodechar{↔}{\ensuremath{\leftrightarrow}}
\newunicodechar{⁻}{\textsuperscript{\textminus}}
\newunicodechar{σ}{\ensuremath{\sigma}}
\newunicodechar{τ}{\ensuremath{\tau}}
\newunicodechar{ε}{\ensuremath{\varepsilon}}
\newunicodechar{λ}{\ensuremath{\lambda}}
\newunicodechar{Λ}{\ensuremath{\Lambda}}
\newunicodechar{⁰}{\textsuperscript{0}}
\newunicodechar{−}{\ensuremath{-}}
\newunicodechar{⟦}{[\kern-0.15em[}
\newunicodechar{⟧}{]\kern-0.15em]}
\newunicodechar{₀}{\textsubscript{0}}
\newunicodechar{₁}{\textsubscript{1}}
\newunicodechar{¹}{\textsuperscript{1}}
\newunicodechar{⁵}{\textsuperscript{5}}
\newunicodechar{⁹}{\textsuperscript{9}}
\newunicodechar{⁴}{\textsuperscript{4}}
\newunicodechar{⁺}{\textsuperscript{+}}
\newunicodechar{κ}{\ensuremath{\kappa}}
\newunicodechar{µ}{\ensuremath{\mu}}
\renewcommand{\contentsname}{Daftar Isi}
TEX
pandoc -f markdown-smart+lists_without_preceding_blankline+autolink_bare_uris "$P.md" -s --toc --toc-depth=3 \
  -M title="Proposal Proyek Inovasi IoT & Edge AI" -M author=RIVER-GUARD \
  -V fontsize=11pt -V geometry:margin=2.5cm -H "$T/header.tex" \
  --lua-filter scripts/render-mermaid.lua -o "$T/raw.tex"
python3 -I scripts/fit-tex-tables.py "$P.md" "$T/raw.tex" "$P.tex"
cd docs/proposal
for i in 1 2; do pdflatex -interaction=nonstopmode -halt-on-error -output-directory "$T" "$(basename "$P").tex" >/dev/null; done
cp "$T/$(basename "$P").pdf" .
grep -c "Overfull" "$T/$(basename "$P").log" | sed 's/^/overfull boxes: /' || true
echo "wrote $P.tex and .pdf"
