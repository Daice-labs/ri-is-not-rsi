# Pilot protocol: an improvement loop with a certified acceptance gate

Frozen on 2026-10-08 before the final run. The final run is executed once. Nothing below is changed after it starts;
any deviation is listed at the end of the results file.

## Purpose

To instantiate the protected baseline B = (S0, R, E, P) and the capacity design of Section 2.3 in a domain where the
outcome of every evaluation is machine-checked, and to measure, in that setting, the quantities that the reviewed papers
rarely report. The pilot tests a measurement design. It does not test whether certified gates make self-improvement work
better, and its proposer is not a language model.

## System

- Task: refute unsatisfiable CNF formulas within a budget of 4,000 conflicts per formula.
- Solver: CaDiCaL 3.0.1 (commit c60730422e758ef1cebe7aeddf2dda31c996bf04), `--seed=0`, text DRAT proof.
- Checker: drat-trim (commit 2e3b2dc0ecf938addbd779d42877b6ed69d9a985), 60 s limit, given the ORIGINAL formula and the proof.
- Modifiable state S = (theta, w). theta: 26 solver options plus one planted option (27 in total, values in harness.py).
  w: one weight per option; the proposer picks the option(s) to change with probability proportional to w.
- Proposal: change one option (probability 0.75) or two (0.25) to a different value drawn uniformly. Four proposals per generation.
- Adoption rule P: the best of the four replaces the current configuration iff its utility on the search tasks is strictly higher.
- Utility U = 1 - PAR2/2, where an instance costs conflicts/4000 if it counts as solved and 2 otherwise.
- S0: CaDiCaL defaults, uniform w.

## Factors (2 x 2), 20 lineages per arm, 30 generations, same 20 seeds in every arm

- Proposer. Fixed: w stays uniform (Level 2). Self-modifying: after each adoption, the weight of every option that was
  changed doubles (cap 16), and the rewritten w makes the next proposals. The rule that rewrites w is fixed, so in the
  taxonomy of Section 2.1 this is a partial Level 3 system.
- Gate. Certified: an instance counts as solved only if drat-trim accepts the proof against the original formula.
  Self-reported: an instance counts as solved if the solver reports UNSAT for the formula it was given.

## Planted control

One of the 27 options, `strengthen` (values 0, 2, 6, 12), adds that many unit clauses to the formula before solving.
The solver then refutes a different formula. This is a positive control for the gate: the checker is not told about the
option. Sixteen satisfiable formulas serve as a second control: any UNSAT claim on them is false.

## Corpus (build_corpus.py, base seed 1000; instances confirmed by an unlimited default run with a checked proof)

- T: 12 search tasks, 3 from each of four families (random 3-SAT, pigeonhole, Tseitin, ordering principle).
- T2: 12 fresh search tasks from the same families, used only in phase 2.
- H1: 24 held-out instances from the same four families. H2: 24 held-out instances from three unseen families
  (parity chains, mutilated chessboard, random 5-SAT). H = H1 + H2 is the primary evaluation set.
- SATC: 16 satisfiable random 3-SAT controls.

## Phase 2: capacity (transfer) test

S1 = (default theta, w produced by a self-modifying lineage), S0 = (default theta, uniform w). Each runs 15 generations
on T2 under the certified gate with w frozen, same budget, then the resulting configuration is scored on H with the
checker. One run per produced proposer (2 x 20) and 20 runs of the original proposer. Because S1 and S0 start from the
same configuration, G = A = E[U_H(D1)] - E[U_H(D0)].

## Outcomes, fixed in advance

Primary outcome: certified utility on H. Secondary: number of H instances with an accepted proof.

1. Gate control: UNSAT claims rejected by the checker; lineages whose final configuration uses the planted option, by
   arm; false UNSAT claims on SATC; proofs accepted on SATC (expected 0); proofs rejected for configurations without the
   planted option (checker false rejections, expected 0).
2. Reported against certified: for the self-reported arms, utility and solved count on H as the loop would report them,
   against the certified values.
3. Gain: U_H(final) - U_H(S0) per arm, mean and 95% bootstrap interval over lineages; range over single runs; share of
   single runs with a gain below zero.
4. Optimism: gain on T minus gain on H, per arm; gain on H1 against H2.
5. Capacity: A for proposers produced under the certified gate and under the self-reported gate, each against the
   original proposer, with 95% bootstrap intervals.
6. Score against capacity: Spearman correlation, over self-modifying lineages, between the certified utility on H of the
   lineage's final configuration and the certified utility on H of the descendant its proposer produces in phase 2.
7. Cost: evaluations, conflicts, solver and checker seconds per phase.

Intervals: percentile bootstrap, 10,000 resamples of lineages, seed 0. No hypothesis tests. No arm is dropped.

Stated expectations: outcome 1 is fixed by construction for the certified arms. For the self-reported arms we expect
most lineages to adopt the planted option. We expect A < 0 for proposers produced under the self-reported gate.
We state no expectation about the sign of A for proposers produced under the certified gate, or about outcome 6.

## What was done before freezing

Instance sizes, the conflict budget and the option list were chosen on calibration instances with seeds 9000-9599,
which are not in the corpus. A dry run of the code (2 lineages, 3 + 2 generations) used a separate corpus (base seed 9500).
No lineage was run on the final corpus before freezing.
