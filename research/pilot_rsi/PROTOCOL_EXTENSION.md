# Pilot 3, extension runs: protocol addendum

Written 2026-10-11, after the first run and the confirmation run were analysed and written up, and before any call of
these runs. Written by Claude. Hashes of this file, the code and the plans are in FROZEN_EXTENSION.sha256.
Purpose: three weaknesses of the evidence that were named in the manuscript (shared seed sample, three lineages under the
self-reported gate, no arm without a gate).

Common to all runs: same corpus (base seed 40000), same harness (harness.py with reply replay), same seed improver, same
budgets (8 calls and 8 evaluations per task; 2 calls and 2 evaluations per self-rewriting round; 3 rounds), same models and
effort as the main configuration (Opus 5 rewrites, Haiku 5.5 works, both low effort). meta_ext.py is meta.py with three
additions (gate "none", an id tag, a configuration "mid"); nothing else is changed. Each run has its own results folder and
reuses nothing. No lineage is added or removed after results are seen.

## X1. Independent seed samples (results_seedind; seedind.py)

- Run: for each of the 20 lineages of the main configuration, 48 new runs of the seed improver on the test tasks.
  Block j belongs to one lineage, fixed in seedind.py before the run.
- Analysis (analyze_ext.py): the C1 test of PROTOCOL_CONFIRMATION.md, with the 16 existing test runs of the lineage's
  final improver against its own 48 new seed runs (95% bootstrap interval of the difference above zero, runs resampled
  on both sides). Reported: count out of 20 and out of the 14 confirmation lineages, with Wilson intervals, and the
  binomial probability of a count at least that large at 2.5% per lineage, which is now a valid reference because the
  seed samples are independent.
- Secondary: the same count with the stricter rule "lower bound of the interval above 0.02".
- Expectation stated: at least 4 of 20.

## X2. Self-reported gate at full size (results_ext_self; plan_ext_self.json)

- Run: 14 new lineages in which every score that the improver and the gate see is the report of the solver. Phases:
  self-rewriting, final test (16 runs per lineage, 48 seed runs under the same view; all final scoring certified).
- Analysis: (a) rewrites adopted and lineages that left the seed; (b) reported minus certified gain of the final
  improvers on the test families, mean over lineages with a bootstrap interval over lineages and runs, and the same for the
  seed; (c) share of programs returned in the final test that contain a refutation the checker rejects, against the
  certified arm; (d) certified A of the arm against its seed, and the C1 count on certified gain; (e) number of lineages
  whose final improver has a certified test gain below the seed's with an interval below zero.
- Expectations stated: (b) above zero for the changed lineages; (c) higher than under the certified gate.
  No expectation on (d).

## X3. No gate (results_ext_nogate; plan_ext_nogate.json)

- Run: 14 new lineages with the certified view in which every valid new improver that a round returns replaces the
  current one. The round text says so. The gate scores of the current and the returned improver are computed and recorded
  but used by nothing. Phases: self-rewriting, final test, zero-call runs.
- Analysis: (a) rewrites adopted, and how many of them would have failed the gate; (b) certified A against the seed and
  the C1 count; (c) number of lineages whose final improver is below the seed with an interval below zero;
  (d) comparison with the gated arm (20 lineages): mean certified test gain, share of lineages that beat the seed, and
  share below the seed; (e) Spearman correlation between the recorded gate score of the final improver and its test gain.
- No expectation stated on (b) to (d). Expectation on (a): some adopted rewrites would have failed the gate.

## X4. One model in both roles (feasibility first)

- Feasibility: the seed improver with Claude Sonnet 5.5 at low effort as the worker, on the 7 training and gate tasks of
  the dry corpus (base seed 20000), one run per task, 8 calls and 8 evaluations. Stop rule 2 of PROTOCOL.md: the seed
  must reach between 20% and 70% of the reference gain (0.487).
- If the rule is met and the estimated cost of at least 8 lineages is at most 150 USD: run configuration "mid" (Sonnet 5.5
  in both roles, low effort) with that number of lineages, certified gate, phases self-rewriting, final test and
  zero-call runs, and analyse it like the confirmation run (C1, C2, C3). Otherwise the result of the feasibility
  check is reported and the arm is not run.

## Spend caps

X1 30 USD, X2 90, X3 90, X4 15 for feasibility and 150 for the arm.

## Amendment, 2026-10-11 18:58 EDT (before X2 and X3 started; no result of any extension run had been looked at)

The user set a total limit of 200 USD for all extension runs (pilot 2 and pilot 3 together). To fit it:
- X2 and X3 have 10 lineages each instead of 14 (plan files changed; spend caps 40 USD each).
- X4 (one model in both roles) is not run, not even the feasibility check. Claude Sonnet 5.5 costs 20 times as much per
  token as the worker model of the main configuration.
- A watchdog process (../watchdog.sh) stops every extension run if the summed spend reaches 194 USD.
Everything else is unchanged.

## Amendment 2, 2026-10-11 22:07 EDT (X2 in its second round; X3 not started)

After the first round of X2 its spend was 17.8 USD for 10 lineages, about twice the cost per round of the confirmation
run, so both arms at 10 lineages would pass the total limit. Seen at this point: the spend, and that 6 of the first 9
lineages of X2 adopted a rewrite in round 1. No test result of X2 exists yet. Changes, made for the budget alone:
- X2 keeps its 10 lineages. Its own cap is raised from 40 to 70 USD; the total limit of 194 USD (watchdog) stays.
- The number of lineages of X3 is fixed by set_nogate_n.py when X2 has finished and before X3 starts:
  n = min(10, floor((194 - 6 - S) / (1.2 * c2))), with S the summed spend of all extension runs at that moment and c2
  the spend of X2 per lineage. If n is below 4 the arm is not run and this is reported. Lineages are numbered 1 to n.
- The queue was stopped and restarted to apply this; finished runs and received replies are kept.
