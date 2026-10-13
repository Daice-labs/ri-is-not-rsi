# Manuscript Sources

`RI_Is_Not_RSI.pdf` is the combined publication-layout paper and technical supplement. `manuscript.md` is the complete editable text, including the abstract. `manuscript_body.md` is the body input to the source generator. All 101 bibliography entries are embedded in the generated LaTeX. The nine figures are editable TikZ/PGFPlots drawings, not external raster dependencies.

## Build

From the repository root:

```bash
make pdf
```

Or, using the self-contained generated source:

```bash
export SOURCE_DATE_EPOCH=1791849600
export FORCE_SOURCE_DATE=1
cd paper
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
```

The source uses an ordinary PDFLaTeX installation with `newtxtext`, `newtxmath`, AMS packages, `microtype`, `geometry`, `natbib`, `graphicx`, `booktabs`, `longtable`, `array`, `enumitem`, `titlesec`, `fancyhdr`, `ragged2e`, `caption`, `xcolor`, `hyperref`, TikZ and PGFPlots. The Makefile fixes the source date for repeatable local builds. Exact rendering across other TeX/font versions is not assumed. No privately supplied font files are needed. Install these through your TeX distribution.

## Edit

Edit the body in `manuscript_body.md`, the abstract in `abstract.txt`, and diagram data in `manuscript_body.md.figs.json`. `preamble.tex` controls the approved publication layout and author block; when changing authors, update both that block and `metadata.json` and `CITATION.cff`. `tools/build_manuscript.py` regenerates `main.tex` and synchronizes the human-readable `manuscript.md`.

The original v8 `source_v8_counts.json` is a build-time guard for retained review counts. It is not a new evidence audit. After scientific changes, review the guard and the result verification tests rather than changing asserted counts merely to make a build pass.

References precede lettered appendices A–I. Appendix H is the dedicated generative-AI disclosure. Authors sit below the lower title rule, outside the two rules framing the title. Continuous page numbering is used.

The abstract is supplied as plain ASCII text. A successful local build does not establish compliance with a particular submission portal or author approval of the posted version.

Standalone vector and PNG figure exports are in `figures/`. Regenerate them with `make figures`; the manuscript itself does not depend on those preview exports.
