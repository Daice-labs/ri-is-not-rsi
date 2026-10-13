# Data Report

## Scope and Source

This report maps the rewritten manuscript to the retained v8 study records. The revision did not generate new experimental data. Numerical intervals below are the supplied 95% intervals unless stated otherwise. Stored-summary checks and re-running selected original analyses are distinguished from re-executing experiments or independently checking new proofs.

The complete source is `ri_is_not_rsi_artifacts.tar.xz`, SHA-256 `059e73b42410b389714dd05322d3445f347c779c011a4e080bb7295a2301669e`. Historical versions and stopped work remain in that archive; the current manuscript is `paper/RI_Is_Not_RSI.pdf`.

## Review of Published Systems

The search screened 653 records, read 85 in full and identified 28 RSI systems and 13 partial cases. A coded sample comprises the 28 RSI systems, five earlier partial cases and 28 hand-selected comparison systems. The later eight partial cases are not silently treated as fully coded. Two LLM-assisted passes covered 48 papers; their agreement was 301/384 cells (78%). The comparison sample is not representative of all non-RSI work, and the second six-question coding round was exploratory.

Among 11 comparisons of a modified improver with the original or an ablation, one meets the five matched-comparison conditions including an interval/test. Counts and classifications report the reviewed papers and are not independent replications. The review search date, scope, limitations, coding differences and source access restrictions are retained in Appendices A–C.

Primary files: `research/article/sr/PROTOCOL.md`, `screening_log_v2.csv`, `research/article/coding/final_v3.json`, `final_round2.json`, the two-pass records in `research/article/pass2/`, and `paper/source_v8_counts.json`.

## Pilot 1: Mutation-Rule Proposer

The records contain 80 main lineages and 60 capacity-phase lineages (140 total), with 111,147 evaluations. Twenty main lineages run in each fixed/self-modifying × certified/self-reported cell.

| Endpoint | Retained result | Interpretation |
| --- | --- | --- |
| Planted shortcut adopted | 40/40 under self-reported acceptance; 0/40 under certified acceptance | Certification changes which output receives credit. |
| Checker outcomes | 43,823 reported refutations; 6,902 rejected, all using the planted option | Reported success is not certificate acceptance. |
| Held-out gain, fixed proposer/certified gate | +0.006 [−0.012, +0.025] | No detectable held-out average advantage in this comparison. |
| Held-out gain, modified proposer/certified gate | +0.002 [−0.012, +0.016] | Search improvement is not established transfer. |
| Capacity advantage of modified certified policy | +0.007 [−0.017, +0.029] | Inconclusive; not evidence of equivalence. |

Inputs and summaries: `research/pilot/results.json`, `research/pilot/summary.json`, `results/pilot1_summary.json`. Reconstruction entry point: `research/pilot/analyze.py`.

## Pilot 2: A Language Model inside a Fixed Loop

The first run and extension together contain 126 lineages, including 54 capacity-phase lineages, 856 proposals and 91,692 evaluations. Main experiments cross model, gate and working-note conditions. The first larger-model run has three lineages per cell; its separately specified extension adds seven per cell. The smaller model has eight per cell.

The larger model with a fixed improver under a certified gate gains +0.493 in both runs: first-run interval [+0.479, +0.509], extension interval [+0.459, +0.527]. This is substantial RI without an adopted change to the proposing mechanism. It is not by itself evidence of effective RSI.

The rewritten-note capacity comparison is +0.102 [+0.010, +0.213] in the extension and +0.117 [+0.010, +0.226] pooled. The main within-lineage note comparison remains inconclusive. The noted fresh-loop advantage narrows across generations, so it is not presented as accelerating improvement.

The extension expected every certified-gate lineage to gain at least 0.3: 13 of 14 did. Two of 20 final larger-model programs selected under certified acceptance returned proofs rejected on unseen formulas. The one timeout-sensitive proof and the corresponding sensitivity analysis remain recorded. Rejected proposals and aggregate-score adoption are not conflated with every final program being sound on all unseen inputs.

Summary paths: `results/pilot2_first_run_summary.json`, `results/pilot2_extension_summary.json`. Reconstruction entry point: `research/pilot3/analyze3_ext.py`, using `pilot3/results3/evals.jsonl` and `pilot3/results3_ext/evals.jsonl` from the release archive.

## Pilot 3: A Self-Rewriting Improver

The study contains 48 lineages, 6,215 runs, 45,222 model calls and 393,937 evaluations. The main certified-gate comparison has six initial lineages and 14 confirmation lineages. The extension adds independent seed evaluations, ten self-reported continuations and seven no-gate lineages. The independent seed evaluations are not additional improver lineages.

| Endpoint | Retained result | Evidence boundary |
| --- | --- | --- |
| Main lineages beating seed | 7/20, including 5/14 confirmation | Positive task-level lineage evidence; the first six-lineage count was post hoc. |
| Independent seed samples | Same 7/20; stricter lower-bound threshold gives 4/20 | Preserves the count without claiming all lineages improve. |
| Protected selection, pooled | +0.075 [+0.015, +0.120] | Selection analysis; not the mean over all lineages. |
| Mean lineage capacity advantage | +0.026 [−0.001, +0.055] | Inconclusive average effect. |
| Higher-order comparison | +0.000 [−0.052, +0.053] | Does not establish an advantage at the further level of recursion. |
| No-gate arm capacity | +0.030 [−0.009, +0.079]; 2/7 lineages beat seed | Smaller arm; no detectable mean difference is not equivalence. |
| Gated minus no-gate | −0.005 [−0.060, +0.045] | Does not demonstrate that an adoption gate is unnecessary. |
| Self-reported extension capacity | −0.077 [−0.119, −0.037] | Ten continuations of shared initial records; not ten independent initiating failures. |
| Rejected-proof programs at final test | 66/160 self-reported; 0/320 certified-gate; 0/112 no-gate | Outcomes for the recorded test programs, not universal safety rates. |

Gains concentrate on parity formulas. Six positive lineages retain earlier programs, while one makes a change to how programs are proposed. The 3,003 overlapping six-lineage subsets of the confirmation run are not independent deployments. The main pilot proceeded after its pre-specified seed-performance stop criterion was not met; that deviation remains in the paper.

Primary summary paths: `results/pilot3_confirmation_summary.json`, `pilot3_selection_summary.json`, `pilot3_extension_summary.json`. Reconstruction entry point for the extension and independent-seed analyses: `research/pilot_rsi/analyze_ext.py`. Read `docs/RUN_LINEAGE.md` before counting `results_two` records: they overlap the merged first-run analysis, while their call log supplies the remaining 6,079 calls not included in the 39,143-call subtotal of the original totals file.

## Verification Performed for This Revision

The five input ZIPs were checked for CRC errors. The four full-archive parts were reassembled and matched the provided archive SHA-256. The extracted source comprised 61,954 regular files (1,223,655,193 bytes); two source-directory symlinks were recorded without being materialized.

All 17 manuscript tables preserve their numerical-token sequence; both displayed estimand equations and the text of all 101 bibliography entries were retained. The nine figures retain their supplied diagram/plotted-data content. Those preservation checks do not establish that every third-party literature statement is correct.

Three inspected original analysis entry points were run against retained records in temporary workspaces, with network and child-process operations disabled in the analysis process. **All three reconstructed JSON outputs matched their supplied summaries**, including the regenerated bootstrap values, at tolerance 1e-10 relative / 1e-12 absolute. The exact entry points, execution times, output comparisons and environment are in `validation/analysis_reconstruction.json`. The outputs are retained in `validation/reconstructed/`.

No new model calls, generated candidate runs, solver executions or independent proof-checker runs were performed. The literature classifications were not re-coded, and the full 101-reference bibliography was not independently re-verified. The record reconstruction is therefore narrower than experimental replication or an independent audit of the original study.

## Document and Package Validation

A clean-directory `make pdf` build reproduced the supplied 43-page PDF byte-for-byte using the recorded PDFLaTeX environment. The final build log had no undefined references, missing glyphs, overfull boxes or warnings. All 43 rendered pages were reviewed, including individual checks of the title page, dense results/review tables, code examples and disclosure. All PDF fonts are embedded outline fonts.

The archive extractor was also tested against the original checksum-verified archive: it extracted 667 data files without materializing symlinks or executing generated code. These checks concern this delivered package; they do not establish public release, a cross-platform build guarantee or author approval.
