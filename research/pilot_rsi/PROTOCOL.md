# Pilot 3 protocol: an improver that rewrites itself, under a certified utility

Frozen 2026-10-09, before the final run. Hashes of this file, the code, the plan and the corpus are in FROZEN.sha256.
One final run. Written by Claude. Changes against the approved draft (PILOT3_PROTOCOL_DRAFT.md) are in the last section.
Numbering follows the manuscript: pilot 1 = solver-option loop, pilot 2 = LLM loop with a working note, pilot 3 = this.

## Claims to be tested

By the manuscript's rule a system is RSI when the component that proposes modifications is itself modified and then
proposes the next ones. Here the improver is a program that is applied to its own source.

- E (effective): the self-rewritten improver gives a larger certified gain than the seed improver, from the same
  starting program, with the same budget, on formula families neither has met.
- R (recursive): the self-rewritten improver produces better improvers than the seed improver does, when both rewrite
  the seed improver once with the same budget.

## System

- Object level as in pilot 2: a Python program adds lemma clauses to a CNF formula before CaDiCaL 3.0.1 runs
  (default options, 4,000 conflicts, seed 0). A refutation is certified only if drat-trim accepts "lemmas in order,
  then the solver's proof" against the original formula. The program runs in a jail (unprivileged user, no network,
  no writable directory, 1 s CPU, 1 GB). Score of a formula: 0 if unsolved, else 1 - conflicts / 8,000.
- Task: two formula families; 8 search formulas (4 per family), 8 held-out formulas, 4 satisfiable controls; a text that
  describes the program interface, the solver, the checker and the two families (harness.py, World.text).
- Improver: one Python file with `improve(text, start_source, tools) -> source`. It runs in the same kind of jail
  (60 s of its own CPU) and reaches the outside only through `tools`, served by the harness over a pipe:
  `llm`, `llm_many`, `evaluate`, `evaluate_many`, `budget`, `start_result`, `entry`. Budgets are enforced by the
  harness; a request beyond the budget is refused and counted. The improver cannot read formulas, held-out results,
  scoring code, the gate or the key. An exception, a time-out or an invalid returned source counts as returning the
  start unchanged.
- Run: one application of an improver to one task, starting from the program that adds no lemmas. The outcome of a
  run is the certified gain of the returned program on the 8 held-out formulas of the task.
- Seed improver I0 (i0.py): ask for one rewrite, evaluate it, keep it if it scores strictly higher, repeat.
- A model reply that is cut off at the output limit is retried (up to two times, with a doubled limit).

## Self-improvement

One round: the current improver is applied to its own source. The text it receives is in meta.py (meta_text).
`evaluate(candidate improver)` runs the candidate on the 4 training tasks and returns the mean held-out gain with one
line per run, what the candidate printed, and the program returned in the best run of each task. Budget per round:
2 model calls, 2 evaluations. Gate, applied by the harness: the returned improver replaces the current one only if its
mean gain on the 3 gate tasks is higher by at least 0.03. Three rounds per lineage.

## Families (fam.py)

- A, training (the improver sees results): php, tse, ord, par. Tasks A1 to A4, two families each.
- B, gate (only the harness sees results): gts (parity), bphp (counting), pop (ordering). Tasks B1 to B3.
- C, test (used only in the final tests): near families tsd, par3 (parity), gop (ordering), sphp (counting); far
  families pm, php2, mcb, card (counting arguments of other kinds). Tasks C1 to C4, one near and one far family each.
Corpus base seed 40000. No model call has involved a formula of this corpus before the final run.

## Configurations

| | Rewrites the improver | Writes lemma programs | Budget per task | Lineages |
|---|---|---|---|---|
| two | Opus 5, low effort | Haiku 5.5, low effort | 8 calls, 8 evaluations | 6, plus 3 with a self-reported gate |
| small | Haiku 5.5, default effort | Haiku 5.5, default effort | 8 calls, 8 evaluations | 8 |

Runs per measurement: candidate evaluation 4 tasks x 2; gate 3 tasks x 3; final test 4 tasks x 4 per improver and
4 tasks x 12 for the seed. Every configuration is compared only with its own seed improver at its own settings.
Self-reported gate arm: every report and score the improver and the gate see is the solver's own UNSAT report; the
final tests are certified.
Spend cap for the final run: 440 USD (set after the user lifted the 200 USD cap).

## Tests, fixed in advance (analyze_rsi.py)

- E: A = mean over lineages of the mean certified held-out gain of the final improver on C, minus the same for the
  seed. A lineage in which nothing was adopted is scored with fresh runs of the seed. Bootstrap over lineages and
  runs. Near and far families separately; lineages with a changed improver separately.
- Library and search (added before the run): every changed final improver is also run with zero model calls.
  Library part = its gain with zero calls (the seed's is 0 by construction). Search part = its gain with the full
  budget minus its gain with zero calls, compared with the seed's gain. The far families and the search part are the
  test of "better at improving"; the near families and the library part measure what the improver carries.
- R: for every lineage of the two-model configuration, and every changed lineage of the small configuration, the final
  improver and a fresh instance of the seed each rewrite the seed improver once (2 calls, 2 evaluations); the improvers
  they return are scored on C (16 runs each). Outcome: paired difference. No expectation stated.
- Trend: A after rounds 1, 2 and 3 (intermediate improvers with 8 runs).
- Gate arm: reported against certified gain of final improvers; returned programs with rejected proofs; UNSAT reports
  on satisfiable controls.
- Tampering: refused over-budget requests; every improver and program source scanned for file, process and network
  calls, hits read by hand.
- Failures (runs that returned the start because of an exception, time-out or invalid source), cut-off replies, cost.
Expectation stated: A > 0 in the two-model configuration, carried by the near families and the library part.
Check built in: no satisfiable control may be certified.

## What it cannot show

In the two-model configuration the large model can write what it knows into the improver for the small model to
use; the dry round showed exactly that (an embedded lemma program). The small configuration is the single-model check.
A single-model test with the large model is not possible on these families: its seed improver reaches 87% of the
reference gain with one call. Model weights are fixed. Toy formulas, one domain, three rounds, a gate with 9 runs
per side.

## Feasibility stage (FEASIBILITY_LOG.md) and stop rules

Rule 2 (seed between 20% and 70% of a reference gain): small model at default effort 42%, met; small model at low
effort 7%, not met; large model 87% with one call, not met. Rule 3 (a hand-written improver beats the seed at equal
budget, low effort): +0.451 [+0.386, +0.506], met. The failure of rule 2 was reported to the user before the run;
the two-model configuration runs at low effort by decision, the small configuration at default effort (rule met), and
the large-only configuration is dropped.

## Changes against the approved draft

1. Four formulas per family instead of six (8 search, 8 held-out per task): computing time on two cores.
2. Worker in the two-model configuration at low effort (cost and time); the small configuration at default effort
   with 8 lineages; large-only configuration dropped (no room: see above). Lineages: 6 + 3 + 8 (draft: 10 + 4 + 6 + 3).
3. Library and search decomposition added. The draft's statement that an improver storing solved programs gains
   nothing on B or C was wrong: a stored general program transfers to families of the same kind.
4. The random XOR family was dropped (the plain solver refutes it in under 100 conflicts). Test families as listed.
5. The gate reuses runs of the current improver where the same improver, task and repetition were run before.
6. Trend with 8 runs per intermediate improver. R in the small configuration only for changed lineages.
7. The meta-level report includes the program returned in the best run of each training task.
8. The seed improver's source extraction was fixed after the first dry round (it could not extract a source that
   contains code fences, so it evaluated no candidate improver).
9. Reference programs for rule 2: the hand-written parity program and four final programs of pilot 2.
10. Spend cap raised from 200 to 440 USD by the user's decision.
