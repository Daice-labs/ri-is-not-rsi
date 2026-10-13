# Pilot materials: an improvement loop with a certified acceptance gate

- PROTOCOL.md: protocol, frozen before the final run (hashes and time in FROZEN.sha256).
- gen.py, harness.py, build_corpus.py, run.py: instance generators, evaluation harness, corpus builder, driver.
- analyze.py: analysis script, written before the results file existed. analyze_prefix.py is the version as first written.
- corpus/corpus.json: the 88 instances (split, family, size, seed, sha256). Rebuild with `python3 build_corpus.py corpus 1000`.
- results.json: raw results of the single final run (`python3 run.py corpus results.json 20 30 15`). summary.json: output of analyze.py.
- run.log: progress log of the final run.

Solver: CaDiCaL 3.0.1, commit c60730422e758ef1cebe7aeddf2dda31c996bf04 (github.com/arminbiere/cadical), built with ./configure && make.
Checker: drat-trim, commit 2e3b2dc0ecf938addbd779d42877b6ed69d9a985 (github.com/marijnheule/drat-trim), built with gcc -O2.
Expected paths: src/cadical/build/cadical and src/drat-trim/drat-trim.

## Deviations from the protocol

1. analyze.py crashed on the first call after the run, in the bootstrap of a Spearman correlation whose first variable was constant
   (all self-reported-gate lineages have a certified held-out utility of 0). One guard was added; no other line was changed.
2. The stated expectation that proposal policies rewritten under the self-reported gate would be worse improvers (A < 0) was not
   borne out: A = +0.009, 95% interval -0.013 to +0.032.
3. Solver and checker seconds are sums of per-call wall time with two worker processes on a machine that ran other jobs; they are
   approximate. Conflict counts and all outcomes are deterministic.
