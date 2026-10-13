# Run and Directory Lineage

The historical paths are retained, even where their numbers differ from the paper.

| Manuscript group | Historical path | Evidence role |
| --- | --- | --- |
| Pilot 1 | `pilot/` | Mutation-rule proposer; 80 main lineages and 60 capacity comparisons; 140 total. |
| Pilot 2, first run | `pilot3/results3/` | 77 lineages including capacity phase. Three larger-model lineages per main cell, eight smaller-model lineages per cell. |
| Pilot 2, extension | `pilot3/results3_ext/` | 49 lineages including capacity phase; seven new larger-model lineages per main cell. |
| Pilot 3, first execution | `pilot_rsi/results_rsi/` | Merged analytical record: 17 lineages, including six main certified lineages, three self-reported lineages and eight smaller-model lineages. |
| Pilot 3, rerun directory | `pilot_rsi/results_two/` | Contains part of the execution subsequently merged into `results_rsi/`; **not an additional set of experimental lineages**. |
| Pilot 3, confirmation | `pilot_rsi/results_confirm/` | 14 new main-configuration lineages. |
| Pilot 3, independent seed samples | `pilot_rsi/results_seedind/` | 960 fresh seed evaluations; no new improver lineages. |
| Pilot 3, self-reported extension | `pilot_rsi/results_ext_self/` | Ten continuations from shared initial training records; not ten independently initialized demonstrations of the initiating failure. |
| Pilot 3, no-gate extension | `pilot_rsi/results_ext_nogate/` | Seven lineages under certified feedback without the adoption margin. |
| Stopped precursor | `pilot2/`, archive only | About 1,080 model calls; not a reported experiment and not manuscript Pilot 2. |

## Counting Without Double Counting

Pilot 2 totals are 126 lineages and 91,692 evaluations across `results3` and `results3_ext`. The article reports 856 proposals; proposals, generated programs, API calls and evaluations are different units.

Pilot 3 totals are 48 lineages, 6,215 runs and 393,937 evaluations. Do **not** add the `results_two` run, lineage or evaluation records to `results_rsi`, because they were merged there. API calls are an exception to this storage layout: `totals_v8.json` counts 39,143 logged calls in the five analytical directories, while 6,079 additional call records remain in `results_two/calls.jsonl`. Together they account for the manuscript total of 45,222 calls. This distinction is retained instead of silently rewriting the historical totals file.

The 3,003 groups of six lineages drawn from the 14-lineage confirmation run overlap. They describe a selection analysis, not 3,003 independent deployments. The lineage-wise confirmation and the analysis using independent seed samples also do not create additional improver lineages.

Protocols are preserved with their original names, including the confirmation and extension protocols. File hashes identify recorded states; they do not constitute independent public preregistration, proof of non-interference, or an independent audit of author decisions.
