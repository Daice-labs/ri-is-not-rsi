# Pilot 3 feasibility log (dry corpus, base seed 20000; no formula of the final corpus used by any model)

Spend before the final run, by step (USD): seed improver with the small model at default effort and a 64,000-token
limit, 21 runs: 1.77; the same at a 32,000-token limit, stopped early: about 0.5; effort probe, 24 calls: 0.24;
low-effort checks (seed and hand-written improver, 42 runs) and one dry self-rewriting round: 3.68. Total about 6.2.

- Stop rule 2 (seed improver between 20% and 70% of the reference gain on dry A and B tasks):
  small model at default effort: seed 0.259, reference 0.618, ratio 0.42 (six formulas per family): met.
  small model at low effort: seed 0.036, reference 0.487, ratio 0.07 (four formulas per family): NOT met.
- Stop rule 3 (hand-written improver beats the seed at equal budget), low effort:
  hand-written 0.487, seed 0.036, difference +0.451 [+0.386, +0.506], 21 runs each: met.
- Dry self-rewriting round (large model rewrites, small model at low effort works): candidate improvers scored 0.138
  and 0.410 on training tasks (seed 0.097); on gate families the seed scored -0.020 and the returned improver +0.393;
  adopted. The returned improver embeds a complete lemma program (parity elimination and ordering induction).
- Seed improver changed after the first dry round: its source extraction now accepts a source that itself contains
  code fences (the first version could not extract improver sources and evaluated nothing).
