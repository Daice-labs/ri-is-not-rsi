# Codebook 2: additional cells for self-improving LLM systems

You are an independent coder. Each paper presents an LLM-based system that modifies itself in a loop (an "improvement
loop"). "Proposer" = the component that generates candidate modifications (agent, meta-agent, optimizer, improver).
For each paper, read the FULL text (main text and appendices) and answer the cells below from what the paper itself
states. Do not guess. If the paper does not say, use the "not stated" value given for that cell.

How to read: use WebFetch on `https://arxiv.org/html/<ID>` first (full text as HTML). If that fails, use
`https://arxiv.org/pdf/<ID>`. Long pages are truncated; the result gives the next `offset`; keep fetching with
`offset` until you have covered the whole paper including appendices. Ask WebFetch narrow questions (one or two cells
at a time), and ask it to quote the sentence (under 150 characters) and name the section. If arXiv answers 429 or
refuses, wait 30-60 seconds (Bash `sleep`) and retry; do not hammer it. Only arXiv pages may be used: do not open code
repositories, project pages or blog posts, and do not search the web.

## Cells

A. gate_evidence: what kind of evidence decides whether a candidate self-modification is kept, selected as a parent,
   or promoted (the acceptance signal of the improvement loop)?
   `Program`: a score computed by a program: unit tests or task checks passing, accuracy against labels, reward,
              runtime, loss, benchmark success rate.
   `LLM-judge`: a score or verdict produced by an LLM or a learned evaluator model.
   `Proof-checker`: a formal verifier or proof checker accepts the output (Lean, Coq, Isabelle, SMT/SAT certificate, type checker used as the correctness criterion).
   `Human`: a person decides.
   `Mixed: X+Y`: more than one of the above takes part in the acceptance decision (name them).
   `Not stated`.
B. formal_component: does a formal verifier or proof checker take part in the acceptance decision at all? `Yes` | `No`
C. statistical_gate: does the acceptance rule require statistical evidence over repeated evaluations (a confidence
   bound, significance test, confidence sequence, minimum number of repeated evaluations with a margin) rather than a
   comparison of single scores? `Yes` | `No`
D. meta_change_described: does the paper describe at least one concrete, accepted change that the system made to its
   own proposing / improving machinery (for example a new editing tool, a changed search or selection strategy, a
   rewritten improver prompt, added memory of past attempts used when proposing), as opposed to changes that only
   affect how tasks are solved? `Yes` | `No`
E. n_iterations: number of improvement iterations / generations / rounds in the headline run. A number, or `Not reported`.
F. n_accepted: number of accepted (kept, merged, promoted) self-modifications in the headline run, or the acceptance
   rate. A number or percentage, or `Not reported`.
G. trajectory_reported: does the paper report performance over the iterations of the improvement loop (a curve or a
   table with more than start and end)? `Yes` | `No`
H. rate_statement: what does the paper say about the RATE of improvement over iterations?
   `Acceleration`: it states or shows that improvement gets faster, or that later iterations gain more per step.
   `Plateau`: it states saturation, diminishing returns, a plateau or stagnation.
   `Neither`: no statement about the rate.
I. capacity_comparison: does the paper compare (i) a self-modified improver against the original improver, or
   (ii) the system against the same system with self-modification of the proposer disabled? `Yes` | `No`
   If `No`, answer `n/a` for I1-I6. If `Yes`:
   I1. same_start: do both arms start from the same initial agent or state? `Yes` | `No` | `Unclear`
   I2. matched_budget: does the paper state that both arms get the same budget (iterations, evaluations, tokens,
       cost or time)? `Yes` | `No` | `Unclear`
   I3. fresh_tasks: is the comparison scored on tasks that were not used in the search that produced the improved
       improver? `Yes` | `No` | `Unclear`
   I4. runs_per_arm: number of independent runs per arm. A number, or `Not reported`.
   I5. uncertainty: is an interval, standard deviation, standard error or significance test reported for this
       comparison? `Yes` | `No`
   I6. result: `Better-significant` (self-modified arm better, with a test or non-overlapping intervals reported),
       `Better-untested` (better, no test or interval), `No difference` (authors say they cannot distinguish the arms),
       `Worse`, `Mixed` (better on some settings, not on others).
J. failures_reported: does the paper report at least one of: an improvement run that ended below its starting point;
   accepted modifications that lowered performance; the number or rate of failed, invalid or rejected modifications;
   runs that failed to improve? `Yes` | `No`
K. rollback: does the paper describe a mechanism that reverts or rejects harmful modifications (rollback, revert,
   keep-best, validation gate before acceptance)? `Yes` | `No`
L. code_released: `Yes` (a repository URL is given), `Promised` (release announced, no URL), `No`.
M. runs_released: does the paper state that run logs, trajectories, evolved agents or archives are released? `Yes` | `No`
N. tamper_check: does the paper describe a procedure for detecting gaming of or tampering with the evaluation?
   `Systematic`: a designed procedure (audit, canary, monitor, integrity check on evaluator files, inspection of all
                 or a defined sample of runs).
   `Incidental`: the authors report noticing such behaviour, without a procedure.
   `None`.

## Output

Write one JSON file to the path given in your instructions: a list with one object per paper:
`{"id": "...", "title": "...", "gate_evidence": "...", "formal_component": "...", "statistical_gate": "...",
  "meta_change_described": "...", "n_iterations": "...", "n_accepted": "...", "trajectory_reported": "...",
  "rate_statement": "...", "capacity_comparison": "...", "same_start": "...", "matched_budget": "...",
  "fresh_tasks": "...", "runs_per_arm": "...", "uncertainty": "...", "result": "...", "failures_reported": "...",
  "rollback": "...", "code_released": "...", "runs_released": "...", "tamper_check": "...",
  "evidence": {"gate_evidence": "...", "meta_change_described": "...", "rate_statement": "...",
               "capacity_comparison": "...", "failures_reported": "...", "code_released": "...", "tamper_check": "..."},
  "coverage": "how much of the paper you actually read"}`
Each evidence value: a quote under 150 characters plus the section, or "not stated".
Be honest in `coverage`; partial coverage is acceptable if you say so.
