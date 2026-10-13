# Codebook: evaluation practices in self-improving LLM systems

You are an independent coder. For each paper, read the FULL text (main text and appendices) and answer the questions
below from what the paper itself states. Do not guess: if the paper does not say, use the "not stated" value.

How to read: use WebFetch on `https://arxiv.org/pdf/<ID>` with targeted prompts. Long PDFs are truncated; the result tells
you the next `offset` to continue from. Keep fetching with `offset` until you have covered the whole paper including
appendices. Ask WebFetch narrow questions (one or two cells at a time) and ask it to quote the sentence (under 120
characters) and give the section name. If WebFetch says the text does not address something, treat that as "not stated"
only after you have covered the whole paper.

## Cells

1. proposer_modified — "Proposer" = the component that generates candidate modifications (the agent, optimizer, meta-prompt
   or code that proposes changes). Does the improvement loop modify the proposer itself?
   `No` | `Partly` (some of the proposing machinery is modified but an outer part stays fixed) | `Yes` | `Unclear`
2. weights_updated — are foundation-model weights updated by the loop? `Yes` | `No`
3. sandbox — does the paper say the system's generated code or self-modifications run in a sandbox, container or isolated
   environment? (Benchmark tasks that merely ship as containers do not count.) `Yes` | `No`
4. evaluator_isolation —
   `Full`: the paper states that the evaluation code / harness / benchmark files cannot be modified by the system
           (write restrictions, immutable evaluator, enforced editable scope).
   `Partial`: the paper states only that evaluation data, labels or tests are hidden from the system, or that the evaluator
           is held fixed, without stating that the scoring code is write-protected.
   `None`: neither is stated. A prompt instruction telling the agent not to modify tests counts as `None` unless
           enforcement is described.
5. tampering_reported — do the authors report observing the system gaming or exploiting its evaluation metric, judge,
   verifier or test data (including in ablations or early iterations), or a designed measurement / audit of such behaviour?
   `Yes` (observed) | `Audited-none` (they looked and report none) | `No` (not reported)
6. heldout — are headline results reported on tasks/data not used for search or selection?
   `Yes` | `Partial` | `No` | `Online` (test-time learning on a stream, no separate split) | `n/a`
7. independent_runs — how many times was the whole improvement / optimization process repeated from scratch for the
   headline result? (Per-task evaluation repeats or multiple samples per task do NOT count.) A number, or `Not reported`.
8. capacity_test —
   `Direct`: measures whether a modified system is better at producing further improvements (e.g. uses the improved
           agent as the improver and compares).
   `Ablation`: compares against the same system with self-modification of the proposer, or the self-modification
           ability, disabled.
   `None`.
9. total_cost_reported — is a total cost of the improvement run given (USD, tokens or compute-hours)? `Yes` | `No`

## Output

Write one JSON file per batch to the path given in your instructions: a list of objects
`{"id": "...", "title": "...", "proposer_modified": "...", "weights_updated": "...", "sandbox": "...",
  "evaluator_isolation": "...", "tampering_reported": "...", "heldout": "...", "independent_runs": "...",
  "capacity_test": "...", "total_cost_reported": "...",
  "evidence": {"sandbox": "...", "evaluator_isolation": "...", "tampering_reported": "...", "independent_runs": "...", "capacity_test": "..."},
  "coverage": "how much of the paper you actually read (e.g. 'main text + appendices A-F')"}`
Each evidence value: a quote under 120 characters plus the section, or "not stated".
Be honest in `coverage`; partial coverage is acceptable if you say so.
