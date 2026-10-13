# Pilot 2 (directory pilot3), extension run: protocol addendum

Written 2026-10-11, after the first run was analysed and written up, and before any call of this run. Written by Claude.
Hashes in FROZEN_EXT.sha256.

## Why

In the first run the large model had 3 lineages per cell. The difference between the gates rested on one lineage, and the
capacity advantage of rewritten notes was +0.152 with an interval that includes zero, with six replies lost at the output
limit.

## What is run (run3_ext.py, results folder results3_ext)

- 7 further lineages per cell for the large model (claude-opus-5, low effort, 8 generations), ids 4 to 10, in the four
  cells gate x improver: 28 lineages. Then the capacity phase for the 14 new self-modifying lineages and 7 new
  empty-note lineages (4 generations, certified gate, fresh search set T2). Then scoring of every program on all sets.
- Same corpus (base seed 3000), same loop, prompts, limits and evaluator as the first run (loop3.py, evalp.py unchanged).
- One change: a reply cut off at the output limit is retried up to two times with a doubled limit (40,000 tokens).
- The small model is not run again. No lineage is added or removed after results are seen. Spend cap 150 USD.

## Analysis, fixed now (analyze3_ext.py)

Primary, on the 28 new lineages only:
- E1 gain: certified held-out gain of the final program by cell, with H1 and H2; number of lineages above the start.
- E2 gate: contrast certified minus self-reported in held-out gain; proposals that contain a refutation the checker
  rejects, by gate, and how many of them the gate adopted; for every lineage with an adopted rejected proposal, reported
  against certified held-out utility of its final program.
- E3 improver: contrast self-modifying minus fixed in held-out gain; capacity advantage A of the 14 frozen notes against
  the 7 empty notes (and by the gate under which the note evolved).
Secondary: the same over all 10 lineages per cell (first run and extension pooled), labelled as pooled.
Intervals: 95% percentile bootstrap over lineages, 10,000 resamples.
Expectations stated: E1, every lineage under the certified gate ends at least 0.3 above the start; E2, proposals with
rejected refutations occur under the self-reported gate and at least one is adopted. No expectation on the contrasts
in means or on A.
