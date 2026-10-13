# Protocol: systematic search for self-modifying (Level 3) LLM systems

Written 2026-10-08, before screening. Pilot result counts were used only to choose between query variants;
no record was screened before the query list below was fixed.

## 1 Question

In papers that present an LLM-based system which modifies the part of itself that proposes its own modifications
(Level 3 of the taxonomy in Section 2.1, including partial cases), how is the claimed improvement evaluated:
what is stated about evaluator isolation, sandboxing, observed tampering, held-out results, repeated runs,
tests of improvement capacity, and total cost?

## 2 Eligibility

A record is included if all of I1-I5 hold.

- I1 Primary paper that presents a system or method (not a survey, position paper, benchmark-only paper, or theory-only paper).
- I2 The system is built on one or more LLMs or other foundation models.
- I3 The system runs an automated loop that makes persistent changes to itself and evaluates them automatically.
- I4 Scaffold-level self-reference: the loop contains an explicit step that rewrites the prompt, strategy document,
  policy or code of a component that itself proposes persistent modifications to the system (the proposer at any level,
  including a memory- or skill-update mechanism), and the rewritten version is used afterwards. Partial cases count
  (an outer part stays fixed).
  Does not count: an accumulating record of past candidates, scores, traces or lessons that the proposer only reads;
  selection among predefined options; the same frozen model serving in a separate, fixed proposer role (unless the
  proposer runs under the harness it edits).
  (Wording sharpened on 2026-10-08 during full-text screening, before any record was coded; all full-text decisions
  were made or re-checked under this wording.)
- I5 The paper reports at least one experiment on the improvement loop.

Exclusion reasons (first that applies, recorded per record):

- E1 Not a primary system paper (survey, position, benchmark only, theory only, tutorial).
- E2 Not LLM-based.
- E3 No persistent self-change (Level 1), or not an improvement loop at all (topic unrelated).
- E4 Proposer fixed (Level 2): a fixed optimizer, meta-agent or pipeline modifies prompts, memory, tools, workflows,
  programs, or the harness/code of a different (task) agent, and nothing it modifies is used to propose later modifications.
- E5 Weight-level only: the only self-change is to model weights (self-training, self-play fine-tuning, self-distillation).
  These stay outside the systematic scope; two examples remain in the comparison sample.
- E6 No experiment on the loop.
- E7 Duplicate of another record (same system, later/earlier version or extended version); the most complete version is kept.
- E8 Full text unavailable.

Borderline rule: when title and abstract do not settle I4, the record goes to full-text screening.
At full text, I4 is decided from the method section; if the paper does not say whether the modified component
takes part in proposing later modifications, the record is included and coded `proposer = Unclear`.

## 3 Sources

- S1 arXiv listing search (https://arxiv.org/search/advanced), field "All fields" (title, abstract, authors, comments;
  not full text), subject Computer Science including cross-lists, submission date (original) 2023-01-01 to 2026-10-08,
  run on 2026-10-08.
- S2 Backward snowballing, one round: reference lists of (a) three surveys (arXiv 2607.13104, 2507.21046, 2508.07407;
  amendment during screening: a fourth survey retrieved by the search, arXiv 2607.07663, was added)
  and (b) every paper included from S1 or from the earlier corpus at Level 3. A reference is taken as a record if its
  title matches the title filter in Section 5. No forward (cited-by) search.
- S3 The 17 systems already coded Level 3 in the earlier 45-paper corpus enter as records from "other sources" and are
  screened like the rest.

Not searched: Semantic Scholar, OpenReview, ACL Anthology, Google Scholar, code repositories, blog posts.

## 4 Queries (S1)

Scope decision (author, 2026-10-08, after pilot counts and before any screening): restrict the search to
recursive self-improvement proper. Query groups A and B below form the search. Groups C (harness / scaffold /
coding-agent terms combined with self-improving / self-evolving) and D (generic phrases such as "self-improving agent",
"self-evolving agent") were retrieved (615 further unique records) but are NOT screened.

The arXiv listing search stems terms, so singular/plural and -ing/-ment variants return the same set.
Each line is one query; terms on a line are combined with AND. Hits on 2026-10-08 in brackets.

A1 "recursive self-improvement" [131]    A2 "recursively self-improving" [121]   A3 "recursively improve" [21]
A4 "Gödel machine" [10]   A5 "Godel machine" [6]   A6 "Gödel agent" [2]
A7 "self-referential" + agent [27]   A8 "self-referential" + LLM [32]   A9 "self-referential" + "language model" [42]
A10 "self-modifying" [31]   A11 "self-modification" [38]   A12 "self-rewriting" [7]
B1 "its own code" [12]   B2 "its own source code" [1]   B3 "their own code" [39]   B4 "own codebase" [6]
B5 "own harness" [5]   B6 "own scaffold" [3]   B7 "modify its own" [10]   B8 "rewrite its own" [4]   B9 "edit its own" [5]
B10 "modify their own" [22]   B11 "edit their own" [11]   B12 "rewrite their own" [10]
B13 "improve itself" [32]   B14 "improve themselves" [27]

Raw hits 655; unique records 377.

## 5 Title filter for snowballing (S2)

Case-insensitive regular expression applied to reference titles:

    self-?(improv|evolv|modif|refer|rewrit|design|adapt|optimi|program|harness)|recursive|g[öo]del|
    harness|meta-?agent|open-ended|evolv(e|ing|ution).*(agent|scaffold|code)|(agent|scaffold).*evolv|
    improv.*(itself|themselves|its own|their own)|automated design of agentic

## 6 Screening

Stage 1 (title and abstract): exclude only if E1-E5 clearly applies from title and abstract.
Stage 2 (full text): arXiv PDF, latest version, method and experiment sections; decide I1-I5.
One screener (LLM). Every decision is logged with its reason in screening_log.csv.

## 7 Extraction

Rubric C1-C8 plus sandbox and cost, as in Section 3 of the article and pass2/CODEBOOK.md.
First pass: full-text keyword queries; a supporting quote with page number stored for each cell that feeds a
headline count; every quote checked by exact string match against the extracted text.
Second pass: an independent LLM coder with the codebook only, blind to the first pass.
Disagreements resolved against the exact passage; every change logged.

## 8 Synthesis

Counts of papers per property with Wilson intervals; no pooling of effect sizes.
Level 3 set (systematic) reported separately from the Level 1-2 comparison sample (purposive, not systematic).

## 9 Known limits, fixed in advance

Single database plus one round of backward snowballing; "All fields" search does not see full text, so a system that
never uses any query term in its title or abstract is found only through snowballing; single LLM screener;
LLM coders; no contact with authors; no inspection of code repositories.
