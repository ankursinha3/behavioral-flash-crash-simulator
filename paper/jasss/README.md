# JASSS submission files

- `main.tex` – the article, written for the official JASSS LaTeX template (v0.6)
- `references.bib` – BibTeX references (JASSS asks for the .bib, not only the .bbl)
- `figures/` – the five figures as vector PDFs
- `preview.pdf` – a local preview only; the real JASSS class sets the font, the numbered paragraphs and the layout

## Compile with the official template

1. On Overleaf, open the "JASSS Article Template" and choose "Open as template".
2. Replace its `main.tex` with this one. Upload `references.bib` and the `figures` folder.
3. Compile with pdfLaTeX.

The copy is anonymised (`\reviewcopy{true}`) and the code link is withheld. For the final version, set
`\reviewcopy{false}` and switch `\coderepo` to the GitHub line (both are marked at the top of `main.tex`).
