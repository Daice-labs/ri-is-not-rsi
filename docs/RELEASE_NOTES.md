# Editorial Revision of RI Is Not RSI v8

Prepared 13 October 2026. This release changes presentation and package organization, not the experimental dataset.

The abstract, Introduction, literature-review framing, definitions, experimental rationale, Discussion and Conclusion were revised to develop a connected argument. Results and supplementary explanations were edited while retaining the quantitative comparisons, negative findings, selection analyses and protocol limitations. The 17 table numeric sequences, two displayed estimand equations and 101 bibliography entries were preserved. Nine figures retain the supplied diagram and plotted-data content, with caption and typography improvements.

The manuscript uses publication-style serif typography, title-only horizontal rules, authors below the title block, a corresponding-author asterisk, black heading hierarchy, readable figures/tables, continuous pagination and References before Appendices A–I. New sections explain records-first reconstruction, code/data availability, generative-AI assistance and competing interests. Editorial queries are outside the manuscript.

The record-to-source map identifies the compact repository files. The full v8 execution archive is unchanged and checksum-verified; historical drafts, stopped runs and merged records remain there rather than becoming the current README or an additional scientific cohort.

Important inference boundaries remain explicit: inconclusive averages are not evidence of equivalence; selected positive lineages are not average or higher-order acceleration; no-gate results do not establish that gates are unnecessary; the self-reported extension has a shared-initialization caveat; and the literature review is not independent replication.

## Document and Package Validation

A clean-directory `make pdf` build reproduced the supplied 43-page PDF byte-for-byte using the recorded PDFLaTeX environment. The final build log had no undefined references, missing glyphs, overfull boxes or warnings. All 43 rendered pages were reviewed, including individual checks of the title page, dense results/review tables, code examples and disclosure. All PDF fonts are embedded outline fonts.

The archive extractor was also tested against the original checksum-verified archive: it extracted 667 data files without materializing symlinks or executing generated code. These checks concern this delivered package; they do not establish public release, a cross-platform build guarantee or author approval.
