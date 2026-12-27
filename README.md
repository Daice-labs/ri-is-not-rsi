# RI Is Not RSI
## Why Self-Improving Systems Require a Baseline

**Sarah Anthony, Aneesh Durai, Connor White, Lida Guerrero, Rita Kao, Annany Mathur, and Leandro Z. Agudelo**  
Daice Labs, Boston, USA  
Correspondence: leandro.agudelo@daicelabs.com

This package accompanies the revised manuscript. It distinguishes improvement of a system from improvement of the mechanism that proposes its subsequent changes. The literature review and three SAT-refutation pilots connect those claims to a protected baseline, matched improvement-capacity comparisons, and a nine-item reporting checklist.

[Read the paper and technical supplement](paper/RI_Is_Not_RSI.pdf) · [Editable manuscript](paper/manuscript.md) · [Data report](results/DATA_REPORT.md) · [Reconstruction guide](docs/REPRODUCIBILITY.md)

## What the Evidence Supports

Certification prevented rejected refutations from earning credit, but did not guarantee transfer of search gains. A fixed language-model loop produced substantial held-out improvement without changing its proposing mechanism. A self-rewriting improver produced positive task-level capacity in selected lineages, while the average lineage advantage and the higher-order comparison were inconclusive. The smaller no-gate arm showed no detectable mean difference; this does not establish equivalence or that adoption gates are unnecessary. Self-reported feedback produced a negative certified advantage in continuations with shared initial training records.

The paper retains the unsuccessful cases, protocol amendments, shared-initialization limitation, and differences between pre-specified and post-hoc analyses. The review reports what the reviewed papers document; it is not independent replication of those systems.

[Section 3.2](paper/manuscript.md#32-recursive-improvement-and-recursive-self-improvement) relates RI and RSI to [Duan et al.](https://arxiv.org/abs/2609.11873) and their distinction between structural and effective recursion. For a practical guide to what to hold fixed when comparing two proposers, see Section 6.3 of [Wang et al., *Diving into Reliable Self-Evolving Agents*](https://doi.org/10.20944/preprints202609.0913.v1).

## Start Here

```bash
python3 tools/verify_package.py
python3 tools/verify_results.py
make pdf
```

The first two commands require Python 3.10 or later and only its standard library and make no model calls. The PDF build requires PDFLaTeX with the packages listed in `paper/README.md`; figures are embedded as editable TikZ/PGFPlots source in `paper/main.tex`.

To reconstruct selected original statistical analyses from records:

```bash
# Pilots 1 and 3 are reconstructable from the compact package.
python3 tools/reconstruct_records.py --pilots 1 3

# Pilot 2 additionally needs evaluation logs from the full release archive.
python3 tools/extract_records.py /path/to/ri_is_not_rsi_artifacts.tar.xz --out /path/to/ri-rsi-records
python3 tools/reconstruct_records.py --archive-root /path/to/ri-rsi-records
```

These commands reconstruct recorded analyses. They do not re-run generated programs, re-check proofs with a solver, independently validate the literature coding, or reproduce hosted-model requests.

## Repository Layout

| Path | Contents |
| --- | --- |
| `paper/` | Publication PDF, complete Markdown, generated LaTeX, abstract, metadata, figure sources, and build settings. |
| `research/pilot/` | **Manuscript Pilot 1**: mutation-rule experiment, protocol, corpus, code and records. |
| `research/pilot3/` | **Manuscript Pilot 2**: language model inside a fixed loop, first run and extension. |
| `research/pilot_rsi/` | **Manuscript Pilot 3**: self-rewriting improver, confirmation, independent-seed tests and extensions. |
| `research/article/` | Literature-search, coding and reconciliation records; original aggregate counts. |
| `results/` | Descriptively named summary snapshots, data report and verification receipts. |
| `provenance/` | Source-to-repository map, original-archive checksum and curation decisions. |
| `docs/` | Reconstruction, publication preparation, security, AI disclosure, and rights notes. |
| `tools/` | Manuscript build, package verification and records-first reconstruction entry points. |

Historical directory names are preserved to keep the scientific scripts and their relative paths interpretable. The original `pilot2/` directory is a stopped precursor, **not** manuscript Pilot 2. It remains in the historical release archive and contributes no reported experimental result. See `docs/RUN_LINEAGE.md` before aggregating records.

## Full Execution Archive

Keep the complete execution snapshot out of the Git tree. Attach `ri_is_not_rsi_artifacts.tar.xz` and `SHA256SUMS` to a repository release. The archive is 100,794,896 bytes and its SHA-256 is:

```text
059e73b42410b389714dd05322d3445f347c779c011a4e080bb7295a2301669e
```

It preserves v8 raw model calls, evaluations, generated programs and improvers, draft history and interrupted execution records. Those historical documents are not the current manuscript. Generated source is untrusted research material: do not execute it outside the intended isolation boundary.

## Version, Citation and Rights

This is an editorial and repository-organization revision of the supplied v8 study, not a new experiment. Cite the author list and title in `CITATION.cff`; add a DOI and repository URL only after they actually exist. The bibliography and review classifications were retained from v8, not independently re-verified during this editing pass.

No new code, data or manuscript license has been granted by preparation of this package. The authors must select the appropriate licenses and confirm redistribution rights before public publication; see `docs/LICENSE_AND_RIGHTS.md`. Author-confirmation items are in `docs/AUTHOR_FINALIZATION.md`. No remote repository was created or uploaded as part of this revision.
