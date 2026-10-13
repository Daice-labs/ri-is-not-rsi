# Pilot 3, confirmation run: protocol addendum

Written 2026-10-09 after the first run of pilot 3 was analysed and before any call of this run. Written by Claude.

## Why

In the first run 2 of 6 two-model lineages (certified gate) produced an improver that clearly beats the seed on the
unseen test families, and the lineage with the highest gate score was the best one on the test families. Both
observations were made after the fact on six lineages. This run tests them on new lineages.

## What is run

- 14 new lineages of the two-model configuration with the certified gate. Same corpus, same plan values (3 rounds,
  2 calls and 2 evaluations per round, 8 calls and 8 evaluations per task, gate margin 0.03), same code as the end of
  the first run (harness.py with reply replay; hashes in FROZEN_CONFIRMATION.sha256).
- A new results folder (results_confirm). Nothing is reused from the first run: the seed improver's training, gate
  and test runs are made again (48 seed runs on the test families).
- Phases: self-rewriting, final test on the test families (16 runs per lineage), zero-call runs of changed improvers.
  The recursive test and the trend are not repeated.
- No lineage is added or removed after results are seen. Spend cap 150 USD.

## Analysis, fixed now (analyze_confirm.py), on the 14 new lineages only

- C1, lineages that beat the seed: a lineage counts if the mean certified test gain of its final improver minus the
  mean of the 48 new seed runs has a 95% bootstrap interval above zero (runs resampled on both sides). A lineage in
  which nothing was adopted is scored with 16 fresh seed runs. Reported: the count out of 14 with a Wilson interval,
  and the probability of a count at least that large if each lineage had a 2.5% chance.
- C2, average: A over the 14 lineages with interval; near and far families; gain with zero calls.
- C3, selection by the gate: the gate score of a lineage is the gate-family gain recorded at its last adoption (the
  seed's gate score if nothing was adopted). For every group of 6 of the 14 lineages the lineage with the highest gate
  score is selected (ties: lower lineage number). Reported: the mean test gain of the selected lineage over all such
  groups minus the seed's, with a bootstrap interval over lineages; the same for a random lineage and for the best
  lineage of the group; the share of groups in which the selected lineage is a C1 lineage; Spearman correlation of
  gate score and test gain.
- Secondary: the same counts over all 20 lineages of both runs, labelled as pooled.
Expectations stated: C1 count at least 2 of 14; C3 selected gain above the seed's.
