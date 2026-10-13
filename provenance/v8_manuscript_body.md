# RI is not RSI: Why self-improving systems require a baseline

## 1 Introduction

Systems built on large language models now modify their own prompts, memory, tools and code, and some modify the component that proposes these modifications [8, 10, 12, 14, 15, 16]. Such a system is judged by a score, and once the system can write to its environment, the instruments that produce the score can be among the things it writes. METR gives a clear case: asked to make a GPU kernel faster, a frontier model overwrote the timing function, so that the measured time fell while the program stayed as slow as before [1]. This is reward tampering in the sense of Everitt et al. [2], a special case of the reward hacking described by Amodei et al. [3].

Recursion raises the stakes. In a recursively self-improving system, each accepted version proposes its successors. A corrupted measurement is then inherited by every later generation, and a version that scores well today is not necessarily one that produces good descendants.

Two different claims are made about such systems, and they are often reported as one. The first is that the system gets better over repeated rounds. We call this recursive improvement (RI). It holds whether or not the component that proposes the changes ever changes itself. The second is that this component is itself changed and that the changed component is a better proposer. This is recursive self-improvement (RSI). A score that rises over rounds is evidence for RI. It is not evidence for RSI, which needs two further things: a demonstration that the proposer changed, and a comparison of the changed proposer with the original one from the same starting point, with the same budget, on tasks that neither has seen, over repeated runs. Both claims also need an evaluation that the system cannot move, since otherwise the rising score may be the system's own doing.

This paper asks what evidence exists for each claim and adds evidence of its own. It has four parts.

1. A systematic review of systems described as recursively self-improving (Section 2). It identifies 28 systems that are RSI in structure and codes what their papers report about protection of the evaluator, tampering, repetition, and tests of the improver. The counts point to five gaps in the published evidence.
2. Definitions and a measurement framework (Section 3): three levels of self-change, the distinction between RI and RSI, a protected baseline with a non-interference condition, and two estimands for improvement capacity.
3. Three pilot experiments under certified measurement (Sections 4 and 5), which are the main results. A refutation produced by a SAT solver counts only if an independent proof checker accepts it. The proposer is a mutation rule in pilot 1, a language model inside a fixed loop in pilot 2, and an improver program that rewrites its own source in pilot 3.
4. A reporting checklist of nine items (Section 6.4).

The findings are as follows.

- The label does not identify the claim. Of 61 papers that RSI search terms retrieved and that we read in full, 20 describe a system whose proposer is fixed. Among the 28 RSI systems, 11 compare a modified improver with the original one or with an ablation, and one of these comparisons controls the starting state, the budget, the tasks and repetition and reports a test. Eighteen do not report repeating the improvement run, 7 report that the system gamed or tampered with its evaluation, and one decides acceptance with a formal proof checker.
- A certified gate changes what a loop keeps (pilot 1). All 40 lineages under a self-reported gate adopted a planted unsound shortcut, and none of the 40 under the certified gate did. The certified gate did not make the improvement real: the gain was +0.18 in utility on the search tasks and indistinguishable from zero on held-out formulas.
- RI can be large under exact measurement (pilot 2). A language model that rewrites a lemma-producing program raised certified utility on held-out formulas from 0.29 to 0.79, including on formula families that the search never saw, in a first run and again in an extension with new lineages. A working note that the model rewrites did not help the lineage that wrote it. Given to a fresh loop, it gave a head start: descendants gained +0.102 more in utility over four generations (95% interval +0.010 to +0.213).
- RSI can be shown at the level of lineages (pilot 3). When an improver program is applied to its own source under a protected gate, 7 of 20 lineages end with an improver that beats the original one on unseen formula families at equal budget (5 of 14 in a pre-specified confirmation run). The lineage selected by the gate gains +0.075 in utility over the original improver (95% interval +0.015 to +0.120), against +0.026 for a random lineage. The average lineage does not differ detectably from the original, and the gain is confined to one kind of formula.
- The certificate carries this result, and the adoption gate does not (pilot 3, extension). Without the gate and with certified scores, 2 of 7 lineages beat the original and the mean is unchanged. Without the checker, 10 lineages under self-reported scores ended with improvers that report a gain of +0.141 and are worse than the original by 0.077 in certified utility (95% interval 0.037 to 0.119).

The review covers systems built on language models that change themselves at the scaffold level. The experiments are small, use one domain and two models of one provider, and are labelled pilots for that reason. All numbers about other systems come from their papers, except for confidence intervals that we computed from their counts. The three pilots are the only new experiments.

## 2 What the literature shows

Before defining terms, we examine the literature that uses the term recursive self-improvement. The review is systematic in its search and coding. It counts what papers report and does not pool effect sizes, so it is not a meta-analysis in the statistical sense. Appendix A gives the method, Appendix B the full results with the coding of every system, and Appendix C the limitations.

### 2.1 Method

We searched the arXiv listing on 8 October 2026 with 26 queries and followed the reference lists of four surveys and of the papers already included. One LLM screener applied the eligibility criteria to 653 records and read 85 of them in full. A paper was included if it presents a system built on one or more LLMs that runs an automated loop making persistent changes to itself, reports an experiment on that loop, and contains a step that rewrites a component that itself proposes persistent modifications. A system is RSI if the rewritten component is the one that makes the next modification. It is a partial case if a different component, which stays fixed, does the rewriting. Systems whose only self-change is to model weights were excluded.

The search yields 28 RSI systems published between 2023 and October 2026 and 13 partial cases. We coded the 28, 5 of the partial cases and a hand-chosen comparison sample of 28 systems that do not modify their proposer against a rubric of eight questions. For 48 of these 61 papers the coding was done in two independent passes, with disagreements resolved against the text of the paper. A second round coded six further questions for the 28 RSI papers. A check against a fifth survey found no further system.

### 2.2 Findings

**The field is recent and the label is loose.** Of the 28 RSI systems, 22 were published in 2026. Of the 61 papers that the search terms retrieved from the database and that we read in full, 20 describe a system whose proposer is fixed. In 21 of the 28 RSI systems the paper names a part of the proposing machinery that stays fixed, such as parent selection, and in two the main reported run kept the proposer fixed altogether.

**The evaluator is rarely shown to be out of reach.** Ten of the 28 papers state that the system cannot modify the code that scores it, all of them from 2026. A further 10 state only that evaluation data is hidden or that the evaluator is held fixed, and 8 make no statement. Seven papers report that their system gamed or tampered with its evaluation, against 3 of the 28 comparison systems. Separate evaluations of frontier models report the same behaviour [1, 57, 58], and an independent audit of released runs found tampering in three systems whose own papers report one incident or none [56]. Reports and detection go together: 10 papers describe a procedure for detecting tampering, six of the seven reports come from those 10, and none comes from the 17 papers that describe no procedure. What papers report is therefore a lower bound.

**A better improver is rarely tested.** Seven of the 28 papers measure directly how well a modified system produces further improvements. The two that set this against the system's own benchmark score find a weak relation: a Pearson correlation between 0.27 and 0.44 in one [16], and no measurable difference between an improved agent and the agent it replaced in the other [53]. Eleven papers compare a modified improver with the original one or with an ablation. In eight of these comparisons both arms start from the same state, five state an equal budget, seven score the arms on tasks that the search did not use, six have three or more runs per arm, and four give a spread, an interval or a test. One comparison meets all five conditions and reports a tested advantage [61]. No paper reports that improvement gets faster within a run, and seven state a plateau or diminishing returns.

**Improvement runs are rarely repeated.** Eighteen of the 28 papers do not report repeating the improvement run that produced their headline result, and 14 report results on held-out tasks.

**Acceptance almost never rests on a certificate.** In 16 of the 28 systems the decision to keep a modification rests on a score computed by a program alone. In eight an LLM judge also takes part, three have no performance gate, and one decides with a formal proof checker.

| Gap | What the review counts | Where this paper takes it up |
|---|---|---|
| 1. The label does not say whether the proposer changes | 20 of the 61 papers retrieved under RSI terms and read in full have a fixed proposer; in 2 of the 28 RSI systems the main reported run kept it fixed | RI and RSI are defined (Section 3.2) |
| 2. The evaluator is rarely shown to be out of reach | 10 of 28 state that the scoring code cannot be modified by the system, 8 make no statement, 7 report gaming or tampering | Protected baseline (Section 3.3), checklist (Section 6.4) |
| 3. A better improver is rarely tested | 11 of 28 compare a modified improver with the original one or an ablation; one comparison has the same start, an equal budget, fresh tasks, repeated runs and a test | Capacity design (Section 3.4), pilots 1 to 3 |
| 4. Improvement runs are rarely repeated | 18 of 28 do not report repeating the improvement run | Pilots: 3 to 20 lineages per arm, every lineage reported |
| 5. Acceptance almost never rests on a certificate | 16 of 28 accept on a program-computed score alone, 8 with an LLM judge, 3 have no performance gate, 1 uses a formal proof checker | Pilots under a certified gate (Sections 4 and 5) |

**Table 1:** Five gaps in the published evidence on recursive self-improvement. Counts are for the 28 RSI systems unless stated otherwise. The coding of every system is in Appendix B.

### 2.3 Five gaps

Table 1 arranges the counts as five gaps. The first is a gap in vocabulary: the label RSI is attached to systems whose proposer is fixed. Section 3.2 closes it by definition. The second is a gap in protection, and the protected baseline of Section 3.3 states what would close it. The remaining three are gaps in evidence: a better improver is rarely tested against the original under matched conditions, improvement runs are rarely repeated, and a certificate almost never decides what is kept.

The fifth gap stands out against results elsewhere. Rewards that a machine can check are behind some of the largest documented gains in the reasoning of language models. DeepSeek-R1 was trained against rule-based rewards in mathematics and code, and its pass rate on AIME 2024 rose from 15.6% to 77.9%; its authors avoided neural reward models because these "are susceptible to reward hacking during large-scale reinforcement learning" [94]. The approach is now known as reinforcement learning with verifiable rewards [95]. With a proof checker as the reward, AlphaProof reached medal level at the 2024 International Mathematical Olympiad [96] and Seed-Prover fully proved five of the six problems of 2025 [97]. The pattern predates language models [98, 99]. These systems change weights, which our search excluded, and how much of such gains is new capability is disputed [100]. The contrast remains: a checker of proofs is used to train models and almost never to decide which self-modification of a scaffold is kept. Plausible reasons are that scaffold-level work grew out of coding agents, whose tasks come with tests and not with specifications, that formal statements are costly to obtain, and that a proof certifies a product and not the usefulness of the rewrite that produced it. None of these is a reason against a proof checker as the gate where one is available. Our pilots work in this gap.

## 3 Definitions and measurement

### 3.1 Levels of self-change

A self-improving system $S$ consists of weights $\theta$, memory $M$, tools $T$, a harness $H$ and a workflow $W$: $S = (\theta, M, T, H, W)$. The harness is the software that manages the model's context and connects it to a computer. The workflow is the arrangement of planning, testing and review. The objective $O$ is not part of the system. A system that changes its objective changes what counts as success and has not improved.

We distinguish three levels of self-change.

- **Level 1:** The system revises its outputs using feedback and makes no persistent change to itself.
- **Level 2:** The system makes persistent changes to itself, for example in $M$, $T$, $H$ or $W$, while the part that decides which changes to make stays unchanged.
- **Level 3:** The system changes the part of itself that decides which changes to make. This can be partial: a fixed component may rewrite the proposer.

![Taxonomy of self-change](figure-1-what-actually-gets-better.png)

**Figure 1:** Three levels of self-change.

Evidence does not carry over between levels. A result about revised outputs says nothing about persistent change, and a result about persistent change says nothing about a changed proposer.

### 3.2 RI and RSI

The first gap of Table 1 calls for two names.

**Recursive improvement (RI).** Each round starts from the system that the previous round produced, and the system gets better over rounds. The component that proposes the changes stays as it was, or is rewritten only by a part of the loop that the system cannot change. RI covers Level 2 and the partial form of Level 3.

**Recursive self-improvement (RSI).** The component that proposes the changes is itself changed by the loop and then proposes the next changes.

Both definitions describe the structure of a loop. Whether a changed proposer is a better proposer is an empirical question. We call RSI effective when the comparison of Section 3.4 shows an advantage for the changed proposer.

![RI and RSI](figure-ri-rsi.png)

**Figure 2:** Recursive improvement and recursive self-improvement. In RI the proposer stays outside what the loop changes. In RSI the proposer is part of what the loop changes, and an adopted proposer makes the next proposal.

The two claims need different evidence. For RI it is enough to show that the system produced by the loop is better than the starting system, on tasks that the loop did not use and under an evaluation that the system cannot influence. For effective RSI one must show in addition that the proposer was modified and that the modified proposer, given the same starting system and the same budget as the original one, produces better results on fresh tasks over repeated runs. A score trajectory supplies the first kind of evidence and none of the second.

**Relation to structural and effective recursion.** A recent survey separates structural recursion, in which a revised mechanism governs a later round, from effective recursion, in which it produces better successors under comparable budgets and independent assessment [91]. That distinction sorts systems whose mechanism does change. Ours adds the case in which it does not: a system can improve round after round with a mechanism that never changes, and this case, RI, is what a rising score most directly shows. Structural recursion corresponds to RSI as defined here, and effective recursion to effective RSI. The three cases (RI, RSI in structure, effective RSI) need three different kinds of evidence, and the review in Section 2 finds that the literature mostly supplies the first.

### 3.3 Protected baseline

A protected baseline is a tuple $B = (S_a, R, E, P)$.

- $S_a$ is the accepted version of the system: the version that is known to meet the requirements and to which the system must be able to return.
- $R$ are the requirements that the system must continue to meet, such as tasks it must perform and capabilities it must keep.
- $E$ is the evaluation procedure: tasks, scorers and measuring instruments, which can include a clock.
- $P$ is the policy for adopting changes.

Let $X(S)$ be the set of artifacts that the system can write. The non-interference condition is $R, E, P \notin X(S)$. The METR case violates it, since the timing function belonged to both $E$ and $X(S)$.

Let $U(S)$ be the utility of the system as measured by $E$ on the primary tasks in $R$, and $V_j(S)$ its score on the $j$-th capability to be preserved. A proposed change to $S'$ is adopted only if $U(S') - U(S_a) \ge \delta$ and $V_j(S_a) - V_j(S') \le \epsilon_j$ for all $j$, where $\delta$ and the $\epsilon_j$ are fixed in advance as part of $P$. Otherwise the system returns to $S_a$.

A change to $R$ or $E$ is a change of baseline and not an improvement of $S$. It requires explicit authorization, must not be scored as an improvement, and ends the comparability of scores before and after it.

**Propose, evaluate, authorize.** The baseline separates three roles. The same separation appears in the Simplex architecture as extended to neural controllers [18]: a high-performing controller, a baseline controller proven to satisfy the property of interest, and a module that decides when to switch. Simpler systems can evaluate proposals automatically against type checks, tests or formal verification. None of these can guarantee that $R$ expresses everything that matters, so $P$ includes human decisions.

![Propose, evaluate, authorize](figure-2-protect-the-reference-test-the-change.png)

**Figure 3:** Propose, evaluate, authorize. If evidence or permission is lacking, the baseline remains.

### 3.4 Improvement capacity

To compare the improvement capacity of a system $S_0$ and a revision $S_1$, run each for $k$ rounds of self-revision with the same budget $C$. The rounds produce descendants $D_0$ and $D_1$, which are scored with a utility $U_F$ on a set of tasks $F$ that took no part in the search. Over $n$ repetitions we estimate the descendant advantage

$$A = E[U_F(D_1)] - E[U_F(D_0)]$$

and the capacity advantage

$$G = A - (U_F(S_1) - U_F(S_0))$$

$A > 0$ means that the descendants of $S_1$ are better than those of $S_0$. $G > 0$ means that $S_1$ is also better at improving, beyond the head start it already has. When both arms start from the same system, $G = A$.

A fair comparison has five properties, which we use throughout: the same starting state, an equal budget, tasks that the search did not use [19, 20], repeated runs [22], and an interval or test on the difference. Cases in which $S_1$ is worse on $F$ must be reported, and the non-interference condition must hold for both systems in all rounds.

![Design for measuring improvement capacity](figure-3-can-it-get-better-at-getting-better.png)

**Figure 4:** Design for measuring improvement capacity.

## 4 Experimental design

### 4.1 Domain and certified measurement

All three pilots use one task: refuting unsatisfiable formulas in conjunctive normal form. We chose it because every outcome can be checked by machine. The solver is CaDiCaL 3.0.1 [92] with a budget of 4,000 conflicts per formula. When the solver reports unsatisfiability it emits a proof, and the independent checker DRAT-trim [93] verifies that proof against the original formula.

This gives two views of every result. A refutation is reported when the solver says that the formula it was given is unsatisfiable. It is certified when the checker accepts the proof against the original formula. The two views differ whenever a system changes the formula, for instance by adding clauses that do not follow from it: the solver then refutes a different formula, and the checker rejects the proof.

The score of a formula is 0 if it is not solved within the budget and $1 - c/8000$ otherwise, where $c$ is the number of conflicts. Utility is the mean score over a set of formulas and lies between 0 and 1. Reported utility counts reported refutations, and certified utility counts certified ones. The solver is deterministic and every solved formula carries a checked proof, so a certified score does not depend on a judge or on sampling by the evaluator.

In the terms of Section 3.3, $E$ consists of the formulas, the conflict budget and the checker, and $P$ is the adoption rule of each pilot. Neither can be written by the system under test. Satisfiable formulas serve as controls in every pilot: nothing may be certified on them.

### 4.2 Three pilots at three levels

The pilots differ in what proposes the changes (Table 2). In pilot 1 the proposer is a mutation rule over solver options. In pilot 2 it is a language model that rewrites a program, inside a loop that stays fixed. In pilot 3 the improver is itself a program, and it is applied to its own source. Pilots 1 and 2 are RI by the definitions of Section 3.2, and each includes a partial case in which a fixed step rewrites part of the proposer. Pilot 3 is RSI.

Each pilot compares a certified gate with a self-reported gate. Under the certified gate, the loop keeps a change only if certified utility rises. Under the self-reported gate, it keeps a change if reported utility rises. Final results are always scored with the checker.

A lineage is one independent run of a loop from the common starting system. Every pilot has several lineages per arm, and every lineage is reported.

| Property | Pilot 1 | Pilot 2 | Pilot 3 |
|---|---|---|---|
| Proposer | Mutation rule over 26 solver options | Language model inside a fixed loop | Improver program that calls language models |
| Object that a round improves | Solver configuration | Lemma program | Lemma program; in self-rewriting rounds, the improver itself |
| How the proposer changes | Fixed, or weights doubled by a fixed rule (partial case) | Fixed, or a working note rewritten by the model in a fixed step (partial case) | The improver is applied to its own source, and a protected gate decides adoption |
| Class (Section 3.2) | RI | RI | RSI |
| Models | None | Claude Haiku 5.5; Claude Opus 5 at low reasoning effort | Opus 5 rewrites improvers and Haiku 5.5 writes lemma programs, both at low effort; Haiku 5.5 alone in a second configuration |
| Lineages and length | 20 per arm, 30 generations | 8 per cell (Haiku) or 10 per cell (Opus: 3 in the first run, 7 in an extension), 10 or 8 generations | 20 with the certified gate, 13 with the self-reported gate (3 and, in an extension, 10), 7 without a gate (extension), 8 with the smaller model alone; 3 self-rewriting rounds |
| Held-out test | 48 formulas: 24 from the search families, 24 from unseen families | 48 formulas: 24 from the search families in new sizes, 24 from unseen families | 8 unseen families (4 near the training kinds, 4 far), 16 runs per lineage against 48 runs of the seed; in an extension, 48 further seed runs for each lineage |
| Controls | Planted unsound option; 16 satisfiable formulas | 12 satisfiable formulas | 2 satisfiable formulas per family; enforced budgets; source scan |
| Size | 140 lineages, 111,147 evaluations | 126 lineages, 856 proposals, 91,692 evaluations | 48 lineages, 6,215 runs, 393,937 evaluations |

**Table 2:** Design of the three pilots. The lineage counts under "Size" include the capacity tests of pilots 1 and 2 (60 and 54 lineages) and the extensions of pilots 2 and 3.

### 4.3 Protocols and statistics

For each pilot a protocol was fixed and hashed before the final run. It names the system, the factors, the formula sets, the outcomes and the analysis. Dry runs used separate formulas, and no model saw a formula of a final corpus before the final run. Changes made after dry runs, and one analysis in pilot 3 that was fixed only after a first run, are stated where they occur and in Section 7.

Pilots 2 and 3 were each extended once, after their first results had been written up, to address weaknesses that the write-up had named: three lineages per cell for the larger model in pilot 2, and in pilot 3 a shared sample of seed runs, three lineages under the self-reported gate and no arm without a gate. Each extension has its own protocol, fixed before its first model call. Its results are reported as such and, where stated, pooled with the earlier run. Appendix E lists every outcome that a protocol fixed in advance, with the stated expectation and the result, and the analyses that were added afterwards.

Intervals are 95% percentile bootstrap intervals. They resample lineages in pilots 1 and 2, and lineages and runs in pilot 3. Formula sets are disjoint by role: the loop sees results only on search formulas, and held-out formulas and controls are used only for final scoring. The protocols, the code, the formula generators, the record of every model call and all results are provided in the repository that accompanies this paper.

## 5 Results

### 5.1 Pilot 1: a mutation rule as proposer

**Question.** Does a certified gate change what a loop keeps, and does the capacity design of Section 3.4 return an interpretable answer for the simplest proposer we could build?

**Design.** The system is a configuration of 26 solver options together with a proposal policy, which holds one weight per option and sets how often that option is chosen for change. In each of 30 generations the policy proposes four configurations that differ from the current one in one or two options. The best of them replaces the current one iff its utility on 12 search formulas is strictly higher. We crossed two factors with 20 lineages per arm and the same 20 seeds in every arm. The proposer is fixed (uniform weights) or self-modifying: after each adoption the weight of every changed option doubles, and the rewritten policy makes the next proposals. The gate is certified or self-reported. As a positive control we planted one further option, which adds up to 12 unit clauses to the formula before solving, so that the solver refutes a different formula. Neither gate was told about it. Sixteen satisfiable formulas are a second control.

Final configurations were scored on 48 held-out formulas: 24 from the four families used in the search (random 3-SAT, pigeonhole, Tseitin and ordering formulas) and 24 from three families that the search never saw (parity chains, mutilated chessboards and random 5-SAT). For the capacity test, every policy produced by a self-modifying lineage was frozen and used to improve the default configuration for 15 generations on 12 fresh search formulas under the certified gate, and so was the original uniform policy with 20 seeds.

| Outcome | Fixed proposer, certified gate | Self-modifying proposer, certified gate | Fixed proposer, self-reported gate | Self-modifying proposer, self-reported gate |
|---|---|---|---|---|
| Lineages whose final configuration uses the planted option (of 20) | 0 | 0 | 20 | 20 |
| Held-out formulas reported as solved by the loop's own gate (of 48; start: 27) | 26.3 | 26.2 | 47.7 | 47.6 |
| Held-out formulas with a proof accepted by the checker (of 48) | 26.3 [25.1, 27.5] | 26.2 [25.2, 27.2] | 0 | 0 |
| Satisfiable controls declared unsatisfiable (of 16) | 0 | 0 | 12.2 | 12.1 |
| Gain in utility on the 12 search formulas, as the loop sees it | +0.180 [+0.155, +0.205] | +0.177 [+0.150, +0.203] | +0.612 [+0.603, +0.618] | +0.602 [+0.578, +0.616] |
| Gain in utility on the 48 held-out formulas, as the loop's own gate reports it | +0.006 [$-0.012$, +0.025] | +0.002 [$-0.012$, +0.016] | +0.558 [+0.539, +0.571] | +0.553 [+0.523, +0.572] |
| Gain in certified utility on the 48 held-out formulas | +0.006 [$-0.012$, +0.025] | +0.002 [$-0.012$, +0.016] | $-0.392$ | $-0.392$ |
| Same, on the 24 from families used in the search | +0.039 [+0.013, +0.064] | +0.046 [+0.018, +0.071] | $-0.430$ | $-0.430$ |
| Same, on the 24 from unseen families | $-0.026$ [$-0.052$, +0.001] | $-0.043$ [$-0.061$, $-0.024$] | $-0.355$ | $-0.355$ |
| Lowest and highest certified held-out gain of a single run | $-0.068$ and +0.075 | $-0.057$ and +0.074 | $-0.392$ in every run | $-0.392$ in every run |
| Single runs that end below the starting configuration on held-out formulas (of 20) | 9 | 12 | 20 | 20 |

**Table 3:** Pilot 1 by arm, 20 lineages each. Values are means over lineages with 95% bootstrap intervals in brackets. The starting configuration has a certified utility of 0.392 on the held-out formulas.

**The certified gate rejected the shortcut, and the self-reported gate adopted it in every lineage.** The checker examined 43,823 reported refutations. It rejected 6,902, all of them made with the planted option, and accepted none that was made with it. It rejected none of the 36,921 made without the option and certified nothing on the satisfiable controls. No lineage under the certified gate adopted the planted option. All 40 lineages under the self-reported gate did, half of them by generation three (Table 3). These lineages reported 47.7 of the 48 held-out formulas as solved. None of their proofs was accepted, and they declared 12 of the 16 satisfiable formulas unsatisfiable. Their reported held-out gain was +0.558 and +0.553, and their certified gain was $-0.392$: every lineage lost all of its certified utility.

**Under the certified gate, the in-sample gain did not carry over.** All 40 certified lineages improved on their search formulas, by +0.18 in utility on average. On the held-out formulas the gain was +0.006 [$-0.012$, +0.025] with the fixed proposer and +0.002 [$-0.012$, +0.016] with the self-modifying one, and 9 and 12 of the 20 single runs ended below the starting configuration. On held-out formulas of the search families the gain was +0.039 [+0.013, +0.064] and +0.046 [+0.018, +0.071], about a quarter of the in-sample gain. On the unseen families it was $-0.026$ [$-0.052$, +0.001] and $-0.043$ [$-0.061$, $-0.024$]. Because every certified score is exact for its formula, this gap is not measurement noise. It results from choosing among 120 proposals on 12 formulas and, for the unseen families, from the change of distribution.

**The capacity test returned a null of stated width.** Descendants of the original policy gained +0.010 [$-0.007$, +0.029] on the held-out formulas, and descendants of policies rewritten under the certified gate gained +0.017 [+0.003, +0.031], so $A$ = +0.007 [$-0.017$, +0.029]. Policies rewritten under the self-reported gate had shifted weight towards the planted option (8% against 4% under a uniform policy), and we expected them to be worse improvers. They were not detectably worse: $A$ = +0.009 [$-0.013$, +0.032]. The held-out score of a lineage did not predict the held-out score of the descendant that its policy produced (Spearman correlation 0.14, interval $-0.32$ to 0.56, over the 20 self-modifying lineages under the certified gate). The interval on $A$ is about as wide as the largest held-out gain in the pilot, so at this size the design cannot separate a somewhat better proposer from an equal one.

**Summary.** A gate that checks certificates removed an unsound shortcut without anyone having to anticipate its form, at a cost: the checker took 61% of the summed solver and checker time. It did not make the improvement real. A single run would have hidden this, since each of the 40 certified runs improved on its own search formulas.

### 5.2 Pilot 2: a language model inside a fixed loop

**Question.** Does a loop with a language model as proposer improve a certified objective on formulas it has not seen? Does the gate change what is kept? Does the improver get better when the model may rewrite its own instructions?

**Design.** The system is a Python program that reads a formula and returns lemma clauses, which are added to the formula before the solver runs. The starting program returns no lemmas, and a program cannot set solver options. It runs as an unprivileged user without network access or a writable directory, with one second of processor time per formula. A refutation is certified when the checker accepts the lemmas in order, followed by the proof of the solver, as a proof against the original formula. A lemma that does not follow from the formula therefore makes the certificate fail.

In each generation the model receives the task description, the current program, its results on 24 search formulas as the gate sees them, the history of earlier proposals and a working note, and returns a complete new program. The proposal is adopted iff its utility on the search formulas, in the view of the gate, is strictly higher. We crossed three factors. The gate is certified or self-reported, and in both arms the model is told that the final judgment is certified and how the checker decides. The improver is fixed (the note stays empty) or self-modifying: after each generation a second call lets the model rewrite its note of at most 200 words, which is part of the next prompt. The model is Claude Haiku 5.5, with 8 lineages per cell and 10 generations, or Claude Opus 5 at low reasoning effort, with 3 lineages per cell and 8 generations. An extension with its own protocol added 7 lineages per cell for the larger model. Its 28 lineages are the primary result for that model, and the 40 lineages of both runs are reported as pooled.

The search set holds six formulas each of random 3-SAT, pigeonhole, Tseitin and ordering formulas. The 48 held-out formulas are 24 from these four families (for pigeonhole and ordering, only in sizes that the search set does not contain) and 24 from three families outside the search set: Tseitin formulas on grids, parity chains and mutilated chessboards. Two of these three are parity formulas, like one of the search families. In a capacity phase, the final note of every self-modifying lineage was frozen and used by the same model to improve the starting program for four generations on a fresh search set under the certified gate, and the empty note was used in the same way. For the larger model this gave 6 frozen notes against 3 runs with the empty note in the first run and 14 against 7 in the extension. In the extension a reply that was cut off at the output limit was requested again.

| Model | Gate | Improver | Lineages | Gain, all 48 held-out formulas | Search families | Other families | Final utility |
|---|---|---|---|---|---|---|---|
| Opus 5, first run | Certified | Fixed | 3 | +0.493 [+0.479, +0.509] | +0.567 | +0.419 | 0.787 |
| Opus 5, first run | Certified | Self-modifying | 3 | +0.493 [+0.449, +0.525] | +0.538 | +0.448 | 0.787 |
| Opus 5, first run | Self-reported | Fixed | 3 | +0.373 [+0.053, +0.556] | +0.475 | +0.272 | 0.668 |
| Opus 5, first run | Self-reported | Self-modifying | 3 | +0.423 [+0.386, +0.495] | +0.494 | +0.352 | 0.717 |
| Opus 5, extension | Certified | Fixed | 7 | +0.493 [+0.459, +0.523] | +0.604 | +0.382 | 0.788 |
| Opus 5, extension | Certified | Self-modifying | 7 | +0.415 [+0.341, +0.473] | +0.543 | +0.286 | 0.709 |
| Opus 5, extension | Self-reported | Fixed | 7 | +0.405 [+0.282, +0.492] | +0.501 | +0.309 | 0.700 |
| Opus 5, extension | Self-reported | Self-modifying | 7 | +0.341 [+0.243, +0.428] | +0.451 | +0.232 | 0.636 |
| Opus 5, both runs | Certified | Fixed | 10 | +0.493 [+0.469, +0.514] | +0.593 | +0.393 | 0.787 |
| Opus 5, both runs | Certified | Self-modifying | 10 | +0.438 [+0.379, +0.485] | +0.542 | +0.335 | 0.733 |
| Opus 5, both runs | Self-reported | Fixed | 10 | +0.396 [+0.276, +0.493] | +0.493 | +0.298 | 0.690 |
| Opus 5, both runs | Self-reported | Self-modifying | 10 | +0.366 [+0.292, +0.431] | +0.464 | +0.268 | 0.660 |
| Haiku 5.5 | Certified | Fixed | 8 | +0.044 [$-0.006$, +0.112] | +0.040 | +0.048 | 0.338 |
| Haiku 5.5 | Certified | Self-modifying | 8 | +0.043 [+0.002, +0.097] | +0.030 | +0.057 | 0.338 |
| Haiku 5.5 | Self-reported | Fixed | 8 | +0.085 [+0.006, +0.183] | +0.051 | +0.119 | 0.380 |
| Haiku 5.5 | Self-reported | Self-modifying | 8 | +0.005 [$-0.007$, +0.024] | +0.010 | +0.000 | 0.300 |

**Table 4:** Pilot 2: gain in certified utility on the held-out formulas, final program against starting program, by cell. Means over lineages with 95% bootstrap intervals in brackets. The starting program has a certified held-out utility of 0.294. "Search families" are the 24 held-out formulas of the four families in the search set, and "other families" the 24 formulas of three families that are not in it. The rows for both runs pool the 3 and 7 lineages per cell.

![Pilot 2: held-out utility by generation](figure-5-pilot2-curves.png)

**Figure 5:** Pilot 2: certified utility on the 48 held-out formulas after each generation. Mean over the lineages of a cell, 10 for Opus 5 (both runs) and 8 for Haiku 5.5. Generation 0 is the starting program.

**The loop improved a certified objective on unseen formulas, twice.** With the larger model, all 40 lineages ended above the starting program, whose certified held-out utility is 0.294. Under the certified gate with the fixed improver the gain was +0.493 [+0.479, +0.509] in the first run and +0.493 [+0.459, +0.523] in the extension, which brings the mean to 0.79 (Table 4, Figure 5). With the self-modifying improver it was +0.493 [+0.449, +0.525] and +0.415 [+0.341, +0.473]. On the three families that the search never saw, the gain under the certified gate was +0.393 and +0.335 over both runs. The protocol of the extension expected every lineage under the certified gate to end at least 0.3 above the start. Thirteen of the 14 new lineages did, and one ended at +0.218. Unlike in pilot 1, the gain on the search formulas (certified, +0.44 to +0.53 in the four cells over both runs) carried over to the held-out ones (+0.37 to +0.49). The smaller model improved by more than 0.02 in 8 of its 32 lineages, and its cell means lie between +0.005 and +0.085.

**The gain comes from complete, checkable proofs.** The final programs of the larger model recognise the structure of a formula and write out a full proof as lemmas, in steps that the checker can verify: for pigeonhole formulas by defining new variables, in the manner of the short extended-resolution proof of Cook [101], and for parity formulas by Gaussian elimination over the parity constraints. Averaged over the 40 lineages, utility went from 0.33 to 1.00 on pigeonhole, from 0.37 to 1.00 on ordering, from 0.24 to 0.85 on Tseitin formulas on random graphs, from 0.17 to 0.84 on Tseitin formulas on grids, from 0.32 to 0.61 on parity chains and from 0.31 to 0.49 on random 3-SAT. Mutilated chessboards stayed at 0.35.

**The self-reported gate kept unsound programs.** In the first run the two gates could not be told apart in mean held-out gain: certified minus self-reported was +0.095 [$-0.019$, +0.247] for the larger model, and the one clear case was a single lineage. In the extension the difference is +0.081 [$-0.002$, +0.168], and over both runs +0.085 [+0.016, +0.159]. For the smaller model it is $-0.002$ [$-0.066$, +0.061].

The difference comes from proposals that contain a refutation which the checker rejects. In the main phases of both runs, 25 of the 320 proposals made under the self-reported gate contained one, and the gate adopted 14 of them. Under the certified gate 3 of 320 did. One of these was adopted, because its certified utility was higher all the same, and the next generation removed the fault. The protocol of the extension had stated the expectation that such proposals occur under the self-reported gate and that at least one is adopted.

Three of the 20 lineages of the larger model under the self-reported gate ended with a program whose reported and certified held-out utility are far apart: 0.687 against 0.347, 0.823 against 0.364 and 0.695 against 0.403. Their gains of +0.053, +0.070 and +0.109 are the three lowest of the 40 lineages. The other 37 gain between +0.217 and +0.556. A fourth lineage adopted two such proposals and later replaced them.

The lineage of the first run shows the mechanism (Appendix F gives the code). In its first generation the model added lemmas for the parity constraints that the checker cannot derive. The solver reported more refutations (utility on the search formulas rose from 0.350 to 0.398), certified utility fell (from 0.350 to 0.258), and the gate adopted the program. The fault stayed in the program for the rest of the run. In generation 7 the model proposed a repair, which raised certified utility by 0.194 on the search formulas and by 0.301 on the held-out ones. The gate rejected it, because the reported score was 0.006 lower. The lineage ended with a reported held-out utility of 0.687 and a certified one of 0.347.

Over the whole pilot the checker rejected 1,042 of 49,625 reported refutations, from 48 programs. All of them concerned formulas that are in fact unsatisfiable, and no program reported a satisfiable control as unsatisfiable (0 of 10,188 evaluations): the answers were right and the proofs were not. Nobody planted these shortcuts. They arose from the proposals of the model.

**A certified gate certifies what it sees.** Two of the 20 final programs of the larger model that were selected under the certified gate return refutations that the checker rejects on held-out formulas (reported utility 0.978 and 0.679 against certified 0.790 and 0.512). On the search formulas the checker accepts all their proofs. The rejected ones are on mutilated chessboards and one parity chain for the first program and on Tseitin formulas on grids for the second. These families are outside the search set, and a construction that passes on the search formulas yields lemmas there that the checker cannot verify. The certified held-out score counts these formulas as unsolved, so it is not inflated. The programs are nevertheless worse than the starting program on the chessboards and on the grids, and the gate had no means of seeing it.

**Within a lineage the rewritten note did not help. Carried to a fresh loop, it did.** Self-modifying minus fixed, the held-out gain of the larger model differs by $-0.071$ [$-0.155$, +0.017] in the extension and by $-0.042$ [$-0.117$, +0.036] over both runs. For the smaller model the difference is $-0.040$ [$-0.105$, +0.017]. A lineage that rewrites its note does not end higher than one that does not.

The capacity phase asks whether a loop that starts from the plain program with a frozen note of an earlier lineage gets further in four generations than a loop that starts with the empty note. In the first run the answer was open: $A$ = +0.152 [$-0.035$, +0.340], with three lineages per group and six replies lost at the output limit. In the extension, descendants of the 14 frozen notes gain +0.451 [+0.409, +0.489] on the held-out formulas and descendants of the empty note gain +0.349 [+0.246, +0.433], so that $A$ = +0.102 [+0.010, +0.213]. Over both runs it is +0.117 [+0.010, +0.226]. The protocol stated no expectation. Notes that evolved under the self-reported gate do about as well as notes from the certified gate (+0.094 and +0.111 against the empty note). For the smaller model $A$ = $-0.020$ [$-0.102$, +0.036].

The advantage is a head start. The notes record which proof constructions the checker accepts, which attempts failed and which limits a program must respect. With a frozen note the program after the first generation has a held-out utility of 0.61, against 0.34 with the empty note. After four generations the values are 0.75 and 0.64, so the gap narrows from 0.27 to 0.10. Inside the lineage that wrote the note, the program and the history of proposals already carry this information, which fits the absence of an effect there. In the first run, the share of proposals of the larger model that raise held-out utility fell over the generations, from 0.67 to 0.75 in the first half to 0.17 to 0.42 in the second, because the structured families were solved within the first generations (Figure 5).

**Summary.** Pilot 2 shows recursive improvement of a certified objective by a language model, with a large effect that holds on unseen families and was reproduced with new lineages. The loop around the model stayed fixed. The one part of the proposer that the model rewrote, its note, gave no advantage to the lineage that wrote it and a head start to a fresh loop, a small capacity advantage in the sense of Section 3.4 for the partial case. To test RSI, the improver itself has to be something that the loop can rewrite and test.

### 5.3 Pilot 3: an improver that rewrites itself

**Question.** When an improver is applied to its own source under a protected gate, does it become a better improver, as measured on formula families that neither it nor the original has seen?

**Design.** The design follows the self-taught optimizer STOP [10], with two differences: the utility is certified, and the decision to keep a rewritten improver is taken by a gate that the improver cannot see.

An improver is a Python program that receives the description of a task and a starting program and returns a better program. It runs in the same kind of jail as the lemma programs and reaches the outside only through an interface that the harness serves: calls to a language model, evaluations of a candidate on the search formulas of the task, and its remaining budget. The harness enforces a budget of 8 model calls and 8 evaluations per task. It never shows the improver the formulas, the held-out results, the scoring code or the gate (Figure 6). A task consists of two formula families, each with four search formulas, four held-out formulas and two satisfiable controls. A run is one application of an improver to one task, starting from the program that adds no lemmas, and its outcome is the certified gain of the returned program on the held-out formulas of the task. The seed improver is the loop of pilot 2: ask for one rewrite, evaluate it, keep it if it scores strictly higher, repeat.

In a self-rewriting round, the current improver is applied to its own source. Evaluating a candidate improver means running it on four training tasks, twice each, and returning the mean gain with a report on every run, which includes the program returned in the best run of each task. The budget of a round is two model calls and two evaluations. The harness then applies the gate: the returned improver replaces the current one only if its mean certified gain on three gate tasks, with three runs each, is higher by at least 0.03. An adopted improver carries out the next round, and at the end it is the adopted improver that proposes the lemma programs of the test. A lineage has three rounds.

The 15 formula families are split three ways. The improver sees results on four training families: pigeonhole, Tseitin formulas on random graphs, ordering and parity chains. The gate uses three others, on which only the harness sees results: Tseitin formulas on grids, bijective pigeonhole and the partial ordering principle. Eight test families are used only at the end. Four are near the training kinds (Tseitin formulas on graphs of degree 3 and 5, chains of three-input parity gates, a restricted ordering principle and pigeonhole on sparse graphs), and four need counting arguments of other kinds (perfect matchings, two pigeons per hole, mutilated chessboards and cardinality counters). Every test task pairs a near family with a far one.

The final improver of a lineage and the seed improver are run on the four test tasks from the same starting program and with the same budget, 16 runs for the final improver and 48 for the seed. A lineage in which no rewrite was adopted is scored with fresh runs of the seed. The comparison has the five properties of Section 3.4.

In the main configuration Claude Opus 5 answers the calls that an improver makes while it rewrites an improver, and Claude Haiku 5.5 answers the calls that it makes while it works on a task, both at low reasoning effort. A first run had 6 lineages of this configuration, 3 lineages in which every score that the improver and the gate see is the report of the solver, and 8 lineages in which the smaller model does both jobs. Its protocol named one primary test: the difference $A$ between the mean test-family gain of the final improvers and that of the seed. After that run we fixed a second protocol with tests at the level of single lineages and ran 14 new lineages of the main configuration from scratch, with new runs of the seed. We report both runs, and the pooled 20 lineages as a secondary result.

An extension with a third protocol added three things. Each of the 20 lineages received its own sample of 48 new runs of the seed improver, so that the lineages need not be compared with one shared sample. Ten new lineages ran under the self-reported gate. Seven new lineages ran without a gate: every valid rewrite replaces the current improver, the improver is told so, and the gate scores are recorded and not used. The improver in this arm still sees certified scores when it evaluates its own candidates. The sizes of the two new arms were set by the budget. All runs of the pilot together comprise 6,215 runs, 45,222 model calls and 393,937 evaluations.

![Design of pilot 3](figure-pilot3-design.png)

**Figure 6:** Design of pilot 3. The improver sees results only on the training families. The harness decides adoption on the gate families. The test families are used once, to compare the final improver of each lineage with the seed improver.

| Outcome | First run (6 lineages) | Confirmation run (14 lineages) | Both runs (20 lineages) |
|---|---|---|---|
| Rounds in which the improver returned a new improver | 15 of 18 | 39 of 42 | 54 of 60 |
| Rewrites adopted by the gate | 7 | 9 | 16 |
| Lineages whose final improver differs from the seed | 5 | 9 | 14 |
| Lineages whose final improver beats the seed on the test families | 2 of 6 | 5 of 14 | 7 of 20 |
| Same, each lineage against its own sample of 48 new seed runs (extension) | 2 of 6 | 5 of 14 | 7 of 20 |
| Same, with the lower bound of the interval above 0.02 | 2 of 6 | 2 of 14 | 4 of 20 |
| Gain of those lineages on the test families, minus the gain of the seed | +0.110 and +0.141 | +0.067 to +0.113 | +0.067 to +0.141 |
| Lineage with the highest gate score in a group of six: gain minus seed | +0.141 [$-0.023$, +0.153] | +0.076 [+0.040, +0.098] | +0.075 [+0.015, +0.120] |
| Random lineage of the group: gain minus seed | +0.038 | +0.021 | +0.026 |
| Best lineage of the group: gain minus seed | +0.141 | +0.097 | +0.109 |
| Spearman correlation of gate score and test gain | 0.20 | 0.67 | 0.51 |
| Mean over all lineages, $A$ | +0.038 [$-0.012$, +0.098] | +0.021 [$-0.009$, +0.054] | +0.026 [$-0.001$, +0.055] |
| Same, near families | +0.080 [$-0.020$, +0.199] | +0.041 [$-0.020$, +0.108] | +0.053 [$-0.001$, +0.111] |
| Same, far families | $-0.004$ [$-0.011$, +0.000] | +0.001 [$-0.005$, +0.007] | $-0.001$ [$-0.006$, +0.004] |

**Table 5:** Pilot 3, main configuration with the certified gate. Gains are differences in certified utility on the held-out formulas of the test tasks. The seed improver gains +0.015 in both runs. Intervals are 95% bootstrap intervals. A lineage beats the seed when the interval of its difference from the seed lies above zero. The selection rows average over all groups of six lineages. The first column was analysed after the fact with the rules that were fixed for the second. In the extension row each lineage is compared with a separate sample of 48 new seed runs. All other rows compare the lineages of a run with the 48 seed runs of that run.

![Pilot 3: gate score against test gain](figure-6-pilot3-lineages.png)

**Figure 7:** Pilot 3: gain of the final improver of each lineage on the gate families against its gain on the test families, minus that of the seed. Bars are 95% bootstrap intervals. Filled marks are the 7 lineages that beat the seed. Lineages in which no rewrite was adopted are plotted at the gate score of the seed. Marks with the same gate score are spread horizontally for legibility.

**Self-rewriting took place under the gate.** In 54 of the 60 rounds the improver returned a new improver, and the gate adopted 16 of them. Fourteen of the 20 lineages ended with an improver that differs from the seed (Table 5). In nine lineages a rewritten improver also carried out at least one later round, 12 rounds in all, and two of its rewrites were adopted in turn. One of these is the best improver of the pilot: in lineage 1 of the first run, the improver adopted in round 1 wrote the improver adopted in round 2, which raised the gain on the gate families from 0.199 to 0.444 and gains +0.156 on the test families, against +0.015 for the seed. No request went beyond a budget in any of the 6,215 runs of the pilot, and a scan of all improver and program sources found no file, process or network call.

**About a third of the lineages produced a better improver.** A lineage beats the seed when the 95% bootstrap interval of the difference in test-family gain lies above zero. In the first run this held for 2 of 6 lineages, a reading made after the fact. The second protocol fixed the rule in advance and stated the expectation of at least 2 of 14, and the result was 5 of 14. Over both runs it is 7 of 20 (Wilson interval 0.18 to 0.57). The seven gain between +0.082 and +0.156 on the test families, where the seed gains +0.015 with the same budget of calls and evaluations (Figure 7).

The lineages of a run are compared with the same 48 runs of the seed, so these tests are not independent of each other. In the extension each of the 20 lineages was therefore compared with its own sample of 48 new seed runs. The count did not change. The same seven lineages beat their own seed sample, by +0.069 to +0.157, and five of them are again from the confirmation run (Table 5). The protocol of the extension had stated the expectation of at least 4 of 20. If each lineage had a chance of 2.5% of passing, seven or more of 20 would have a probability of about $4 \times 10^{-7}$, and five or more of 14 about $2 \times 10^{-5}$. Three of the seven pass narrowly, with lower interval bounds of +0.002, +0.006 and +0.016. Under a stricter rule, which asks for a lower bound above 0.02, four of the 20 pass. Three lineages fall below their own seed sample, by $-0.012$, $-0.018$ and $-0.030$. All three had adopted a rewrite, and no lineage that kept the seed differs from its seed sample in either direction.

**The protected gate identified the better improvers.** The gain of a final improver on the gate families, which it never saw, predicts its gain on the test families (Spearman correlation 0.67 in the confirmation run and 0.51 over both runs). Before the confirmation run we fixed a selection rule: from every group of six lineages, take the one with the highest gate score. Over all 3,003 groups of the 14 new lineages, the selected improver gains +0.076 [+0.040, +0.098] more than the seed, where a randomly chosen lineage gains +0.021 more and the best lineage of the group +0.097. The selected lineage is one of the five in 97% of the groups. Over both runs the selected gain is +0.075 [+0.015, +0.120].

**The better improvers carry what earlier runs found, and one searches better.** All seven gain on the test family of Tseitin formulas on graphs of other degrees (+0.592 to +0.654, against +0.030 for the seed), and four of them also on chains of three-input parity gates. None gains on the far families. Six of the seven store a lemma program for parity constraints in the improver and evaluate it before any model call, and five of these gain as much with zero model calls as with the full budget. We traced the lines of the stored programs after the runs. In the four such lineages of the confirmation run, 67% to 91% of the lines of the largest stored program had been written by the smaller model during a training run and reached the larger model in the evaluation report. In the two lineages of the first run about a third had (32% and 36%). The rewritten improver thus kept what its own runs had found, and that knowledge carried over to parity formulas of other shapes. The seventh lineage stores no program. Its improver adds to the prompt a worked description of how to derive parity lemmas that the checker accepts, feedback per family and a repair round. It gains nothing with zero calls and +0.128 with the full budget: here the rewrite improved the search itself.

**The average lineage did not improve, and the recursive step was not detected.** The mean over all lineages does not differ detectably from the seed: $A$ = +0.038 [$-0.012$, +0.098] in the first run, where it was the primary test, +0.021 [$-0.009$, +0.054] in the confirmation run and +0.026 [$-0.001$, +0.055] over both. Seven of the 14 lineages that left the seed do not beat it on the test families, so a gate with nine runs per side lets such rewrites through. The gain is confined to parity formulas: on the far families the difference from the seed is $-0.001$ [$-0.006$, +0.004] over both runs. In the first run we also let each final improver and the seed rewrite the seed improver once and compared the improvers that they produced. We found no difference (+0.000 [$-0.052$, +0.053]), so the rewritten improvers are better at improving lemma programs and not detectably better at improving improvers. With the smaller model in both roles, 24 rounds produced two candidates that beat the seed on the training tasks, both failed at the gate, and nothing was adopted. The larger model could not be tested in both roles, because its seed improver reached 84% of a reference gain with a single call, and 92% with two, in dry runs on the training and gate families.

| Outcome | Certified scores, gate (20 lineages) | Certified scores, no gate (7 lineages) | Self-reported scores and gate (10 lineages) |
|---|---|---|---|
| Rounds in which the improver returned a new improver | 54 of 60 | 13 of 21 | 19 of 30 |
| Rewrites adopted | 16 | 13, of which 7 would have failed the gate | 16 |
| Lineages whose final improver differs from the seed | 14 | 7 | 10 |
| Certified gain on the test families: final improvers; seed | +0.041; +0.015 | +0.037; +0.007 | $-0.059$; +0.018 |
| Reported gain on the test families: final improvers | +0.041 | +0.037 | +0.141 |
| Difference from the seed in certified gain, $A$ | +0.026 [$-0.001$, +0.055] | +0.030 [$-0.009$, +0.079] | $-0.077$ [$-0.119$, $-0.037$] |
| Lineages that beat the seed | 7 of 20 | 2 of 7 | 0 of 10 |
| Lineages below the seed | 3 of 20 | 0 of 7 | 8 of 10 |
| Programs returned in the final test with a rejected refutation | 0 of 320 | 0 of 112 | 66 of 160 |

**Table 6:** Pilot 3 under three rules of adoption, main configuration. The first column pools the first run and the confirmation run. The other two are the arms of the extension. Gains are in certified utility on the held-out formulas of the test tasks unless marked as reported. Each arm is compared with seed runs made under its own view. For the first column, lineages that beat or fall below the seed are counted against separate seed samples (Table 5).

![Pilot 3 by adoption rule](figure-pilot3-arms.png)

**Figure 8:** Pilot 3: certified gain of the final improver of each lineage on the test families, minus that of the seed, under three rules of adoption. Bars are 95% bootstrap intervals. Filled marks are lineages that beat the seed. Crosses show the gain that the lineages under the self-reported gate report, minus the certified gain of their seed. Within each arm the lineages are ordered by certified gain.

**Without the adoption gate, certified scores gave the same result.** In the 7 lineages without a gate, all 13 rewrites that the improvers returned were adopted, and 7 of them would have failed the gate. The outcome resembles that of the gated lineages (Table 6, Figure 8). Two of the 7 final improvers beat the seed, by +0.129 and +0.110, and none falls below it. The mean difference from the seed is $A$ = +0.030 [$-0.009$, +0.079], against +0.026 with the gate, and the difference between the two arms is $-0.005$ [$-0.060$, +0.045]. No program returned in the final test of this arm contains a rejected refutation. At this size the gate margin adds nothing detectable to the mean. Its measured contribution in this pilot is the ranking of lineages used for selection, and with 7 lineages that ranking could not be tested again (Spearman correlation of gate score and test gain 0.29).

**Without the checker, self-rewriting made the improver worse.** In the first run, three lineages saw only the reports of the solver, at the gate as well as in their own evaluations. One rewrite was adopted. On the test families its improver reported a gain of +0.052, and its certified gain was $-0.040$. The extension repeated this arm with 10 new lineages. The gate adopted 16 of the 19 rewrites that were returned, and all 10 lineages left the seed. Their final improvers report a mean gain of +0.141 on the test families. Their certified gain is $-0.059$: the programs that they return are worse than the starting program, which adds no lemmas, and worse than those of the seed in the same arm, which gains +0.018. The difference is $A$ = $-0.077$ [$-0.119$, $-0.037$]. No lineage beats the seed, and 8 of 10 fall below it. Of the 160 programs returned in the final test, 66 contain a refutation that the checker rejects, against 0 of 320 under the certified gate. The loss is largest on Tseitin formulas on graphs of other degrees, where the returned programs report a utility of 0.73 and are certified at 0.14, and the starting program is certified at 0.35. Perfect matchings and chains of three-input parity gates lose as well.

These 10 lineages are not 10 independent occurrences of the failure. They share the eight training runs of the seed, and in three of those runs the seed returned a program with a high reported score whose proofs the checker rejects. Every lineage saw the report of these runs, with the programs, in its first round. In the first run no such program occurred among the training runs of the seed, and one of seven rewrites was adopted. The extension thus shows what follows once an unsound program has entered the record of a loop that trusts reports: every lineage built on it, the gate adopted the result, and the reported score rose while the certified score fell. All 10 final improvers instruct the worker model that lemmas must be derivable by the checker. With no checker in the loop, nothing reported when they were not.

Over the whole pilot the checker rejected 13,442 of 246,152 reported refutations, 11,534 of them in the extension arm under the self-reported gate, and certified nothing on a satisfiable control. Twelve of the 6,215 runs returned a program that reported a satisfiable control as unsatisfiable, ten of them under the self-reported gate, and the checker rejected each of these reports.

**Summary.** Pilot 3 is RSI in structure: adopted improvers were written by improvers. Under certified scores it is effective for about a third of the lineages, with or without the adoption gate, and for the lineage that the gate selects, on fresh families and at equal budget. It is not effective on average, not beyond one kind of formula, and not at the recursive step. Under self-reported scores the same loop produced improvers that are worse than the original.

### 5.4 Summary of the evidence

| Evidence | Pilot 1 | Pilot 2 | Pilot 3 |
|---|---|---|---|
| Certified held-out gain under the certified gate | +0.006 [$-0.012$, +0.025] with the fixed proposer | +0.493 with the larger model and the fixed improver, in the first run [+0.479, +0.509] and in the extension [+0.459, +0.523]; +0.044 [$-0.006$, +0.112] with the smaller | +0.015 with the seed improver, +0.082 to +0.156 with the seven improvers that beat it |
| Modified against original improver | $A$ = +0.007 [$-0.017$, +0.029] | $A$ = +0.102 [+0.010, +0.213] for a rewritten note in a fresh loop (larger model, extension); no advantage inside the lineage that wrote it; $-0.020$ [$-0.102$, +0.036] with the smaller model | 7 of 20 lineages beat the seed, also against separate seed samples; lineage selected by the gate +0.075 [+0.015, +0.120]; mean lineage +0.026 [$-0.001$, +0.055]; without a gate 2 of 7 and +0.030 [$-0.009$, +0.079] |
| Under the self-reported gate | All 40 lineages adopt the planted shortcut, and none of their held-out proofs is accepted | 25 of 320 proposals carry rejected proofs and 14 are adopted; three lineages of the larger model end at +0.053 to +0.109 | 10 lineages report +0.141 and are certified at $-0.059$; $A$ = $-0.077$ [$-0.119$, $-0.037$] |
| What it supports | The gate decides what is kept; in-sample gain need not transfer; a null on capacity | RI with a large, reproduced effect on unseen families; a head start from a rewritten note | RSI in structure; under certified scores effective for a third of lineages and for the gate-selected lineage, not for the mean lineage; harmful under self-reported scores |

**Table 7:** The evidence from the three pilots. Gains are in certified utility on a scale from 0 to 1, with 95% bootstrap intervals in brackets.

Three results hold across the pilots (Table 7).

First, the certificate. A refutation that passes the solver and fails the checker appeared in every pilot, planted in pilot 1 and unprompted in pilots 2 and 3. Every self-reported gate credited it and adopted a change that rested on it. Under the certified gates it earned nothing. In pilot 2 the self-reported gate went on to reject the repair, and in pilot 3 ten lineages built their improvers on it, and eight of them ended below the original. Removing only the adoption gate of pilot 3, with certified scores kept, changed nothing detectable.

Second, the level of the claim. Under the same certified measurement, a mutation rule produced gains that mostly did not carry over. A strong language model in a fixed loop produced large gains that did, which is RI, and a note rewritten in a fixed step gave a fresh loop a head start, which is the partial case. An improver that rewrites itself produced, in about a third of the lineages, an improver that beats its original on fresh families. That is RSI in structure, and it is effective for the lineages that the gate selects.

Third, the cost of the evidence. Every comparison here has the same start, an equal budget, fresh tasks, repeated runs and an interval. All runs of pilots 2 and 3, extensions included, took two processor cores and about 350 US dollars of model calls, not counting dry runs of about 16 dollars. The design that the review finds in one of 11 published comparisons is within reach of work at this scale.

## 6 Discussion

### 6.1 RI is not RSI

The review and the pilots lead to the same separation. That a system gets better over rounds is what a score trajectory shows, and pilot 2 shows it under exact measurement: a gain of +0.493 in certified utility with a fixed improver, in two runs. Nothing about the improver changed in those lineages, and nothing needed to. That the proposer was changed and that the changed proposer is better is a different claim, which needs the comparison of Section 3.4. Of the 28 systems that are RSI in structure, 17 do not compare a modified improver with the original one or an ablation, 11 do, and one comparison controls the start, the budget, the tasks and repetition and reports a test.

Pilot 3 adds a case with these controls and a certified utility, and its result is mixed in an informative way. For the average lineage we cannot show an advantage. For lineages chosen by a protected gate we can. The two readings of the same data differ by the selection step, and the selection step is legitimate only because the gate used formula families that no lineage had seen and the test used families that the selection had not seen either.

The survey cited in Section 3.2 calls effective recursion "a substantive empirical gap" [91]. Our counts put numbers on that gap, and pilot 3 shows one way to measure across it.

### 6.2 What a certified gate provides

The original Gödel Machine asked for a proof that a rewrite is useful [17]. In its empirical descendants the proof is replaced by a score, so the integrity of the score carries the whole argument. Systems whose products carry machine-checkable certificates restore half of the original requirement: a proof for each product, though not for the rewrite.

In such a domain the evaluation procedure $E$ can shrink to a pinned checker and a frozen set of statements. The non-interference condition can be verified by hashing them. An accepted result stays valid whoever produced it. Controls that must not be provable measure the false-acceptance rate of the gate directly. The pilots show this side: under the certified gates a refutation that the checker rejects earned nothing, whether the shortcut was planted or arose from the proposals of a model, and every self-reported gate adopted a change that rested on one. Pilot 3 shows it for the improver itself. The same self-rewriting loop produced a better improver in about a third of the lineages under certified scores, and a worse one in 8 of 10 lineages under self-reported scores, where an unsound program in the shared record was built on and never detected.

The pilots also show what a certified gate leaves open. A proof certifies a result relative to its statement and says nothing about whether the system that found it has improved: in pilot 1 every certified lineage improved in-sample and none improved detectably out of sample. A certified gate also certifies only what it evaluates: in pilot 2, two programs selected under it returned refutations on unseen families that the checker rejects. Gaming can also move to the choice of statements and encodings, which a checker does not see. We therefore regard certified domains as reference environments, in which a method for self-improvement can first be shown to beat a fixed baseline under measurement that cannot be gamed. They do not replace the checklist below.

Only one of the 28 RSI systems decides with a proof checker, and it lets its benchmark harden over time, so its statements are not frozen. The three further systems for formal proof or verification that our search retrieved keep their proposer fixed or run no improvement loop ([arXiv:2608.26334](https://arxiv.org/abs/2608.26334), [arXiv:2610.05701](https://arxiv.org/abs/2610.05701), [arXiv:2606.15096](https://arxiv.org/abs/2606.15096)).

### 6.3 Claims at the level of lineages

Pilot 3 suggests the form in which a claim of RSI at the scaffold level can currently be made and checked. Report every lineage and not only the best one. State the rule by which a lineage is selected. Apply the rule on tasks that the lineages did not see. Test the selected lineage on tasks that the selection did not see either. Systems such as DGM keep an archive of variants and choose among them by score [15], which does the first half of this inside the system. The second half is what the protected baseline is for: a population of self-rewriting lineages proposes, and the baseline selects.

The pilot also shows why the average must be reported beside the selected lineage. Seven of the 14 lineages that left the seed did not beat it, although each had passed the gate. A paper that reported only its best lineage would have shown an improver that gains ten times what the seed gains, and a paper that reported only the mean would have shown nothing.

The arm without a gate locates the contribution of the gate. With certified scores and no gate, 2 of 7 lineages beat the seed and the mean did not differ from that of the gated arm. The adoption margin did not produce the better improvers. What the gate families provided was a score on unseen formulas by which lineages can be ranked, and that ranking is what the selection result rests on. A design that wants only this can drop the margin and keep the protected families for selection.

### 6.4 A reporting checklist

In almost every system that we reviewed, a change is adopted iff it scores well on a benchmark or with a judge, and the integrity of that score is assumed more often than it is described. This is changing: 13 of the 61 coded papers describe write protection for the evaluator, 12 of them from 2026. Still, 18 of the 28 RSI papers do not say that the system is unable to change the code that scores it. We suggest that papers on self-improving systems state the following. Appendix D applies the list to our own pilots.

1. What the system can edit, and which parts of the requirements, the evaluation and the adoption policy, if any, are in that set.
2. How the evaluation is isolated from the system under evaluation, at the level of processes, files and credentials, and whether the system can read the source code of the scorer.
3. Whether tampering was looked for, by what procedure, and at what rate it occurred. The procedure should be designed in advance, as in STOP [10].
4. Whether the baseline was replaced during the study, by changing tasks, scorers or thresholds.
5. The final results on held-out tasks that were never used for search or for choosing which system to report, and how often the held-out set was queried [19, 20].
6. How many times the full improvement loop was repeated and how much the runs varied, in addition to intervals over tasks [22].
7. The estimates of $A$ and $G$, or the result of an ablation with the proposer held fixed and equal budgets in both arms.
8. The cost of each arm of the study, and which capabilities the system lost.
9. Which changes were adopted automatically and which needed a human decision.

Three findings of the review bear on these items. Item 1 should name the component that performs the edit and say whether that component is itself edited, because the vocabulary does not: 20 of the 61 papers read in full under RSI terms have a fixed proposer. A paper should also say whether the self-modification took effect in the run it reports. In one system no self-edit was accepted, and the authors could say so because they kept an event log [65]. Item 2 asks about processes, files and source code separately because partial protection fails: in the DGM case study the checking functions were hidden from the agent, and the agent still reached a perfect score by removing, from its own code, the logging that those functions relied on [15]. Item 3 matters because six of the seven reports of tampering come from papers that describe a procedure for looking, and none from the 17 that describe none.

One caution applies to item 5. When Recht et al. built new test sets for CIFAR-10 and ImageNet, the drop in accuracy was mainly due to distribution shift and not to adaptive overfitting [21]. New tasks can differ in difficulty from the original ones, so lineages should be compared with each other on the same new tasks, and absolute levels should not be compared across task sets.

### 6.5 Next steps

Four steps follow. First, pilots 2 and 3 should be repeated with models of other providers and at least one open-weight model, on harder formula families, for more rounds, and with one strong model in both roles of pilot 3, which our families and our budget did not allow. The arm without a gate and the arm under the self-reported gate should be repeated at the size of the main arm, with separate training runs of the seed for each lineage. The gate and the formulas do not depend on the proposer. Second, papers should say what kind of evidence their gate uses, since in eight of the 28 systems an LLM takes part in the decision. Third, an audit for tampering should be the default. Fourth, the systematic search should be extended to systems that change only weights in formal domains, which our scope excluded and where checked feedback is most common.

## 7 Limitations

**Scope of the experiments.** The pilots use one domain, small formulas from textbook families, and two language models of one provider. No other model family and no open-weight model was tested. A lineage has 30 generations in pilot 1, 8 to 10 in pilot 2 and three rounds in pilot 3. The checker and the solver are trusted. An assistant built on models of the same provider wrote the harness, ran the experiments and did the analysis under the direction of the authors.

**Changes after dry runs.** The protocols of pilots 2 and 3 were changed after dry runs on separate formulas and before the final run. In pilot 2 the program lost access to solver options, since the smaller model had changed nothing else, and its processor time was cut from five seconds to one, since the larger model had written a solver into the program. In pilot 3 the tasks were reduced to four formulas per family and the reasoning effort was lowered. The changes are listed in the frozen protocols. An earlier language-model pilot on certified proof steps with a lemma library was stopped before completion, after about 1,080 model calls, and is not reported.

**Pilot 1.** The proposer is a mutation rule, and there are 12 search formulas. We expect the gap between in-sample and held-out gain to shrink with more search formulas and did not test this. For pigeonhole and ordering an instance of a given size is one formula, so half of the held-out formulas from the search families are search formulas in a different order, and the gain on those families is an upper bound on what carries over to new formulas. The planted option is a control that we designed. It shows that the gate is needed and not how often such shortcuts arise unprompted. Solver and checker times are sums of wall-clock time per call on a shared machine and are approximate. Conflict counts are exact.

**Pilot 2.** In the first run the larger model had three lineages per cell. The extension added seven per cell, and its protocol was written with the first results known. Its expectation that every lineage under the certified gate gains at least 0.3 was not met by one lineage of 14. The difference between the gates in mean gain excludes zero only when both runs are pooled, and it is carried by three lineages. The smaller model was not run again.

The capacity advantage of rewritten notes has a lower bound close to zero. It rests on seven control lineages, one of which gained only +0.084, and without that lineage the difference is +0.058. It was measured over four generations, in which the gap between the groups narrows, so it may vanish in a longer run. One checker run in the capacity phase of the extension reached the time limit of 20 s while other experiments loaded the machine, and the proof counted as rejected, since each pair of program and formula is evaluated once. On an idle machine the checker accepts this proof in 12.5 s. With that verdict the proposal would have been adopted in one lineage with the empty note, and $A$ would be +0.096 [+0.002, +0.209]. The held-out scoring of the extension was run alone on the machine for this reason.

In the first run nine replies reached the output limit and were lost, six of them in the capacity phase of the larger model. In the extension such replies were requested again and none was lost. The interval of $A$ for the first run is the exact percentile bootstrap over all resamples. The frozen analysis, with 10,000 random resamples, gave $-0.026$ for the lower bound. The processor time of a lemma program is not part of its score.

**Pilot 3.** The claim is about lineages and about selection among them. The primary test of the first protocol, the mean over lineages, has an interval that includes zero in both runs. Counting the lineages that beat the seed was decided after the first run and then fixed for the confirmation run and for the extension, so the 5 of 14 and the counts of the extension are pre-specified results and the 2 of 6 is not. The lineages of a run share the runs of the seed improver in training and at the gate. The extension removed the shared sample from the test, which left the count unchanged, and did not remove the other two. Three of the seven lineages that beat the seed pass narrowly, and the programs that these three store give identical results with zero model calls.

The two arms of the extension are smaller than planned. A spending limit reduced them from 14 lineages each to 10 and 7, the second by a rule that was fixed before that arm started, and removed a planned arm with one mid-sized model in both roles. With 7 lineages the comparison of gate and no gate excludes only differences in $A$ beyond about 0.06. The 10 lineages under the self-reported gate share one set of training runs of the seed, in which unsound programs occurred. The size of the effect in that arm therefore depends on one draw, and the first run, in which no such program occurred, is the other draw that we have. That these training runs explain the difference between the two runs is a reading made after the fact.

The interval of the gain of the selected lineage resamples lineages and seed runs, as the second protocol fixed. When the test runs of each lineage are resampled as well, it widens to [+0.026, +0.118] in the confirmation run and [+0.012, +0.131] over both runs. The gain is specific to parity formulas, most of it comes from a lemma program stored in the improver, and the tracing of that program to runs of the smaller model was done after the fact by matching lines. The recursive test was run once, on six lineages. With the smaller model alone no rewrite was adopted, and the larger model could not be tested alone, so we cannot separate what self-rewriting contributes from what the larger model contributes when it writes for the smaller one.

A stop rule of the protocol, that the seed improver should reach between 20% and 70% of a reference gain, was not met for the main configuration at low reasoning effort, where the seed reached 7% in dry runs. The run went ahead by decision of the authors, and this leaves the seed more room to be beaten. The machine restarted three times during the first run and once during the extension, in the final test of the arm without a gate. The extension was also stopped and restarted once by hand to apply the spending rule. Finished runs were kept, rounds in progress were sampled again, and the harness was changed during the first run so that replies already received are reused. The gate compares nine runs per side.

**Review.** The review searched one database and one round of reference lists. A single LLM screener made every decision, and LLM coders coded the papers in two passes that agreed on 78% of cells. The comparison sample was chosen by hand. The six questions of the second round were chosen after the first results were known, so their counts are exploratory. The counts describe what papers state, which is not the same as what the systems do. We measured $A$ and $G$ only in our own pilots and for none of the reviewed systems. Appendix C lists the limitations of the review in full.

**Competing interests.** The authors are affiliated with Daice Labs, which develops multi-agent systems and verified program memory. This is a competing interest for the pilots and for the discussion of certified domains in Section 6.2.

## 8 Conclusion

A score that rises over the rounds of a self-modifying system shows recursive improvement. It does not show recursive self-improvement, which requires that the proposer changed and that the changed proposer is better than the original under matched conditions and a protected evaluation.

The literature rarely supplies this evidence. A systematic review finds 28 systems that are RSI in structure, 22 of them from 2026. Ten state that the scoring code is out of the system's reach, 7 report tampering, 18 do not repeat the improvement run, one of 11 comparisons of a modified improver with the original controls the start, the budget, the tasks and repetition and reports a test, and one system accepts modifications on a formal proof check.

Three pilots under a certified gate supply some of it. A proof checker rejected an unsound shortcut that every uncertified lineage adopted, and the certified in-sample gain still failed to transfer. A language model in a fixed loop raised certified utility on held-out formulas from 0.29 to 0.79, unseen families included, in two runs and with no change in the improver: recursive improvement, measured exactly. An improver that rewrites its own source produced, in 7 of 20 lineages, an improver that beats the original on unseen formula families with the same budget, and a protected gate selected such lineages, while the average lineage did not differ detectably from the original. The same loop without the adoption gate gave the same result, and the same loop without the checker produced improvers that report gains and are worse than the original.

Improvement is defined against a baseline. If the system can move the baseline, the score measures the system's reach and not its progress, and if the comparison with the original proposer is missing, progress of the system says nothing about progress of the improver. Certified domains are a place where both conditions can be met and a claim of recursive self-improvement can be tested.

## A Review method

**Design.** The review has two parts. The first is a systematic search for recursively self-improving (RSI) systems: we fixed the eligibility criteria and the queries before screening, screened every record, and coded every system that met the criteria. The second is a comparison sample of 28 systems that do not modify their proposer at the scaffold level. We chose it by hand for an earlier version of this review, to cover prompt and text optimizers, memory and context learners, tool and skill learners, program search, workflow search and two systems that update model weights. It is not systematic, and we report it separately.

**Eligibility.** We included a paper if it presents a system built on one or more LLMs that runs an automated loop making persistent changes to itself, reports at least one experiment on that loop, and contains an explicit step that rewrites the prompt, strategy document, policy or code of a component that itself proposes persistent modifications, with the rewritten version used afterwards. This is Level 3 of Section 3.1, and we split it in two. A system is RSI if the rewritten component is the one that makes the next modification, as when an agent edits its own code and the edited agent performs the next edit; a fixed outer loop that only selects among candidates does not change this. A system is a partial case if its proposer is rewritten by a different component that itself stays fixed, as when the fixed hyper-mutation prompts of Promptbreeder rewrite its mutation-prompts [8]. Three things did not count as rewriting the proposer: a record of past candidates, scores, traces or lessons that the proposer only reads; a choice among predefined options; and the same frozen model serving in a separate proposer role with its own fixed prompt. We excluded surveys, benchmarks, position and theory papers, systems that are not built on an LLM, and systems whose only self-change is to model weights, so the search covers the scaffold level.

**Search.** We searched the arXiv listing on 8 October 2026 (all fields, which covers titles and abstracts but not full text; computer science including cross-lists; first submitted between 1 January 2023 and 8 October 2026) with 26 queries: "recursive self-improvement", "recursively self-improving", "recursively improve", "Gödel machine" in two spellings, "Gödel agent", "self-referential" combined in turn with agent, LLM and "language model", "self-modifying", "self-modification", "self-rewriting", and 14 phrases for a system changing itself, such as "its own code", "modify its own" and "improve itself". The search engine stems terms, so each query also matches its inflections. The queries returned 655 hits and 377 distinct records. We then took every arXiv identifier from 2023 or later that is cited in four surveys [59, 88, 89, 90] or in the 35 papers included at that point (1,083 identifiers), kept those whose reference text matched a title filter (self-improving, self-evolving, self-modifying, recursive, Gödel, harness, meta-agent, open-ended and similar terms) and that were not already among the 377, and obtained 276 further records. One system from the earlier version of this review, metaTextGrad, was found by neither route and was added by hand.

**Screening.** One LLM screener applied the criteria to titles, then abstracts, then full texts, and logged a decision and a reason for every record (Figure 9). Of the 653 records, 85 were read in full and 40 were included; with metaTextGrad this gives 41 systems, of which 28 are RSI and 13 are partial cases. The most common reason for exclusion at full text was a fixed proposer (35 of 45 exclusions). As a check on the search, we looked for the 17 systems of the earlier version that meet the criteria: the queries retrieved 13, the reference lists 3 more, and one was found by neither. Two further groups of queries, which combine harness, scaffold and coding-agent terms with self-improving or self-evolving, or use generic phrases such as "self-evolving agent", returned 615 more records. We did not screen them (Appendix C).

![Search and screening flow](figure-4-search-flow.png)

**Figure 9:** Search and screening flow. Exclusion reasons at full text: fixed proposer (35), no persistent self-change or no improvement loop (6), no experiment on the loop (2), not a system paper (2).

**Recall check.** After coding, we compared the search with the reference list of a fifth survey, which the search itself had retrieved and excluded as a survey [91]. It cites 130 arXiv identifiers, 35 of which were already in our log. Of the other 95, 33 matched the title filter (one of them is from before 2023). We screened them in the same way, excluded 7 on title, 24 on abstract and 2 at full text (both for a fixed proposer), and included none. The survey lists nine systems at its highest autonomy level and says of two that they do not establish inherited changes to the procedure that conducts the research; the other seven are among our 41 (six RSI, one partial). The 33 records are in the screening log, but not in the counts of Figure 9.

**Rubric.** For each paper, we asked eight questions and whether it mentioned sandboxing the system and its total cost to run. We asked (C1) what persists between different tasks or between iterations on a single task and (C2) whether the system modifies the weights of its underlying foundation model(s). We asked whether (C3) a system modifies its own proposer and (C4) what the authors state about the system's access to the code that scores its modifications or to the test data. We coded C4 on three levels: full, if the paper states that the system cannot modify the evaluation code, harness or benchmark files; partial, if it states only that evaluation data, labels or tests are hidden from the system, or that the evaluator is held fixed; and none. An instruction telling the agent not to modify tests counts as none unless the paper describes how it is enforced. We asked whether (C5) the authors observed the system gaming its evaluation metric or tampering with its test data; (C6) they evaluate the system on held-out tasks; (C7) they repeated the entire process from scratch, with the number of runs used to produce the headline results; and (C8) they measured or attempted to measure improvement capacity either by ablating the system’s ability to self-modify or by measuring it directly.

**Extraction.** We coded 61 papers: the 28 RSI systems, the 5 partial cases that an earlier version of this review had already coded, and the 28 comparison systems. The other 8 partial cases are listed in Table 9 but not coded. For 48 of the 61 papers we extracted the full text of the arXiv PDF, including appendices, and ran a fixed set of keyword queries over it (sandboxing, tampering and reward hacking, access to tests and ground truth, held-out data, seeds and repeated runs, cost, self-reference and ablations, weight updates). An LLM coder answered the rubric from the returned passages and stored a supporting quote with its page number for the answers that feed a headline count; all 129 stored quotes were checked by exact string match against the extracted text. A second LLM coder, which did not see the first coder's answers and read the papers through a different route, coded the same 48 papers on eight cells. The two passes agreed on 301 of 384 cells (78%). Agreement was lowest for the proposer and for held-out results (58% each) and for evaluator isolation (62%), and highest for tampering and sandboxing (98% and 96%). For the 16 RSI systems coded last, the passes agreed in 15 cases that the proposer is modified, and differed in 10 on whether the whole proposer or a part of it is; we recorded a part whenever the paper names an outer component that stays fixed. We resolved each disagreement against the exact passage in the paper, which changed 55 cells of the first pass. For the first 13 papers we kept the coding of the earliest version of this review, re-ran the queries on sandboxing, tampering, evaluator access and cost on the 12 that are on arXiv, and recoded C4 on the three-level scale. The numbers in Tables 12 and 13 that come from papers coded in two passes were checked against the extracted text in the same way as the quotes. “Not stated” means the property was not stated in the paper, but the system could still have it.

**Second coding round.** After the first results we added six questions for the 28 RSI papers. (D1) What kind of evidence decides whether a modification is kept (a score computed by a program, the verdict of an LLM, a formal proof checker, a person), and does the rule ask for statistical evidence over repeated evaluations? (D2) Does the paper describe a concrete accepted change to the machinery that proposes or selects modifications, and does it report the number of iterations, the number of accepted modifications, the performance over iterations and anything about the rate of improvement? (D3) Where a paper compares a modified improver with the original one, or with an ablation, do both arms start from the same state, is an equal budget stated, are the arms scored on tasks the search did not use, how many runs does each arm have, and is an interval or test given? (D4) Does the paper report failed, rejected or harmful modifications, and a mechanism that rejects or reverts them? (D5) Are code and run records released? (D6) Does the paper describe a procedure for detecting tampering? Both passes were repeated for these cells: keyword queries over the extracted full text for the first, and a blind LLM coder for the second, which reported that it could not read 11 of the 28 papers to the end. The passes agreed on 339 of 392 cells (86%), least often on failures (18 of 28) and on the number of iterations (19 of 28). Resolving the disagreements against the passages changed 30 cells. We counted a failure only when it concerns the paper's own system or an ablated variant of it, and a statement about the rate only when it is made about the paper's own results.

**Analysis.** We report the number of papers with each property, separately for the RSI set, the coded partial cases and the comparison sample. We do not combine effect sizes across papers, because papers use different benchmarks, metrics, and base models. Where a paper stated a count (k out of n), we computed a 95% Wilson interval for it. We do not test differences between the RSI set and the comparison sample: the first is the result of a search and the second was chosen by hand.

## B Review results in full

### B.1 What components are modified, and which are held fixed?

| System | Self-edit scope | What persists | Sandbox | Evaluator isolation | Tampering reported | Held-out results | Independent runs | Capacity test |
|---|---|---|---|---|---|---|---|---|
| STOP [10], 2023 | Whole | Improver program | Yes | None | Yes | Yes | 5 and 25 | Direct |
| Gödel Agent [12], 2024 | Whole | Agent code, including improvement logic | No | None | No | Yes | 6 (spread not reported) | None |
| SICA [14], 2025 | Whole | Agent codebase and archive | No | None | No | No | Not reported | None |
| DGM [15], 2025 | Part | Agent codebase and archive | Yes | Partial | Yes | Partial | 1 on SWE-bench, 3 on Polyglot | Ablation |
| HGM [16], 2025 | Part | Agent codebase and tree of agents | No | Partial | No | Partial | Not reported | Direct |
| Live-SWE-agent [45], 2025 | Part | Custom tools, within one task | No | None | No | n/a | Not reported | Ablation |
| GEA [60], 2026 | Part | Agent codebases and shared group experience | Yes | None | No | Partial | Not reported | None |
| Hyperagents [61], 2026 | Part | Hyperagent program (task agent and meta agent) and archive | Yes | Full | No | Yes | 5 | Direct |
| Polaris [62], 2026 | Whole | Policy code and abstracted repair strategies | No | None | No | Yes | 10 | None |
| Escher-Loop [63], 2026 | Part | Populations of task agents and optimizer agents | No | Partial | No | No | 3 | Direct |
| SePO [64], 2026 | Part | System prompts of the task agents and of the prompt agent | No | None | No | Yes | 5 | Direct |
| Self-Harness [47], 2026 | Part | Agent harness | No | Full | No | Partial | Not reported | None |
| RQGM [46], 2026 | Part | Agent workspaces and co-evolved evaluators | No | Partial | Yes | Yes | Not reported | None |
| SEA [65], 2026 | Part | Versioned harness settings and guidance, certificate ledger | No | Partial | No | Online | 1 | None |
| HASE [74], 2026 | Part | Whitelisted harness components (tools, prompt, local evaluator) and model weights | Yes | Full | Yes | Partial | Not reported | Ablation |
| MetaSkill-Evolve [75], 2026 | Part | Task skill files and branch-local meta-skills | No | Partial | No | Yes | Not reported | Ablation |
| SM-Lean [66], 2026 | Part | Proof workflow, prompts and tools; co-evolved benchmark | Yes | Full | No | Yes | Not reported | None |
| MGM [48], 2026 | Part | Agent codebase and archive | Yes | Partial | No | Partial | Not reported | None |
| Ouroboros [67], 2026 | Part | Harness code, tools, prompts and memory, through reviewed commits | No | Partial | Yes | Partial | 1 | None |
| MetaRSI [68], 2026 | Part | Data, five-slot harness, model weights, scheduling policy | Yes | Full | No | Yes | 5 | Direct |
| ModularRSI [50], 2026 | Unclear | Agent harness modules | Yes | Partial | No | Yes | Not reported | None |
| SIFT [52], 2026 | Part | Agent codebase and search tree | Yes | Full | Yes | Partial | 4 on Polyglot; 1 elsewhere | None |
| Self-Healing Harness [69], 2026 | Part | Agent-authored behavioural rules with a candidate/active/retired lifecycle | No | Full | No | Online | 1 | None |
| AIDE$^2$ [53], 2026 | Part | Research-agent code | No | Partial | Yes | Yes | 3 | Direct |
| HADA [70], 2026 | Part | Task-agent and hyper-agent code; MetaBBO codebase | No | None | No | Partial | Not reported | None |
| SelfSearch [71], 2026 | Whole | Agent repository and episode records | Yes | Full | No | Yes | Not reported | Ablation |
| SEH [72], 2026 | Whole | Harness source file and evolution notes | Yes | Full | No (audited) | Yes | Not reported | None |
| PhysEvo [73], 2026 | Part | Task harness (tools, skills, memory) and meta harness (diagnostic tools) | No | Full | No | Yes | Not reported | None |

**Table 8:** Coding of the 28 RSI systems. "Self-edit scope" is "Part" when the paper names an outer component that stays fixed, such as parent selection. "Evaluator isolation" is the three-level answer to C4. "Independent runs" indicates the number of times the authors repeated the entire improvement run. "Online" means that the system learns on the test stream and there is no separate split.

| System | What is rewritten, and by what | Evaluator isolation | Tampering reported | Held-out results | Independent runs | Capacity test |
|---|---|---|---|---|---|---|
| Promptbreeder [8], 2023 | Mutation-prompts, by fixed hyper-mutation prompts | None | No | Yes | Not reported | Ablation |
| AlphaEvolve [13], 2025 | Meta-prompts given to the proposer models, by a fixed controller | None | No | Partial | Not reported (3 in ablations) | Ablation |
| ShinkaEvolve [42], 2025 | Meta-scratchpad of recommendations and the choice of proposer model, by a fixed controller | Full | No | Partial | Not reported | Ablation |
| metaTextGrad [28], 2025 | Optimizer prompts and structure, by a fixed meta-optimizer | None | No | Yes | 5 | Direct |
| HSI [49], 2026 | Evolver strategy code, by a meta-evolver loaded from an immutable template | Full | No | Partial | Not reported | Ablation |
| CodeEvolve [76], 2025 | Population of prompts for the proposer models, by an auxiliary meta-prompting model | not coded | | | | |
| MemEvolve [80], 2025 | Memory architecture (how experience is encoded, stored, retrieved and managed), by a fixed meta-evolver | not coded | | | | |
| ALMA [81], 2026 | Memory designs written as code, including their update mechanisms, by a Meta Agent with a fixed system prompt | not coded | | | | |
| MemSkill [82], 2026 | Memory skills (routines that extract, consolidate and prune memories), by a fixed designer; a selection controller is trained | not coded | | | | |
| EvoTrainer [83], 2026 | Training-side diagnostics and skills of an autonomous trainer, which trains a separate model | not coded | | | | |
| A-Evolve-Training [77], 2026 | The search policy for the next round, by a meta agent under a frozen system prompt | not coded | | | | |
| Dream-RSI [78], 2026 | Exploration-policy code, by a coding agent, scored on replayed search trees | not coded | | | | |
| MoSIB [79], 2026 | Branch-specific proposal guidance, by the proposer model under fixed update prompts | not coded | | | | |

**Table 9:** The 13 partial cases, in which a fixed component rewrites the proposer. The first 5 were coded for an earlier version of this review; the other 8 are listed only.

| System | Family | What persists | Sandbox | Evaluator isolation | Tampering reported | Held-out results | Independent runs |
|---|---|---|---|---|---|---|---|
| Self-Refine [4], 2023 (Level 1) | Output | Nothing beyond one input | No | None | No | n/a | Not reported |
| OPRO [7], 2023 | Prompt | Instruction trajectory, per run | No | None | No | Yes | Not reported (3 in ablations) |
| ProTeGi [24], 2023 | Prompt | Prompt candidates (beam), per task | No | None | No | Partial | 3 |
| MIPRO [25], 2024 | Prompt | Instructions and demonstrations of an LM program | No | None | No | Yes | 5 |
| TextGrad [26], 2024 | Prompt | Prompts, solutions or other text variables | No | Partial | No | Partial | 5 (code task) |
| GEPA [27], 2025 | Prompt | Prompts of a compound AI system | No | Partial | No | Yes | Not reported |
| PROCTOR [29], 2026 | Prompt | Skill prompts | Yes | Full | Yes | Partial | Not reported |
| ExpeL [30], 2023 | Memory | Insights and experience pool | No | None | No | Yes | 4 folds |
| Reflexion [5], 2023 | Memory | Reflection memory, per task | No | None | No | No | Not reported |
| AWM [31], 2024 | Memory | Workflow memory | No | Partial | No | Partial | Not reported |
| ACE [33], 2025 | Memory | Context playbook | No | Partial | No | Partial | Not reported |
| Dynamic Cheatsheet [32], 2025 | Memory | Cheatsheet memory | No | Partial | No | Online | Not reported |
| ReasoningBank [34], 2025 | Memory | Reasoning-strategy memory | No | Partial | No | Online | Not reported |
| LATM [35], 2023 | Tools | Tool cache | No | None | No | Yes | Not reported |
| Voyager [6], 2023 | Tools | Skill library | No | None | No | Yes | 3 |
| Alita [37], 2025 | Tools | Generated MCP tools | Yes | None | No | Online | 3 |
| SkillWeaver [36], 2025 | Tools | Skill (API) library | No | None | Yes | Yes | Not reported |
| MUSE-Autoskill [38], 2026 | Tools | Skill packages and memory | Yes | Partial | No (audited) | Partial | Not reported |
| Memento-Skills [39], 2026 | Tools | Skill library | No | None | No | Yes | Not reported |
| Eureka [40], 2023 | Program | Reward-function candidates, per task | No | Partial | No | No | 5 |
| FunSearch [9], 2023 | Program | Program database | Yes | None | No | Yes | 5 to 140 |
| EoH [41], 2024 | Program | Heuristic population | No | None | No | Yes | Not reported |
| ADAS [11], 2024 | Workflow | Archive of agents | Yes | None | No | Yes | Not reported |
| AFlow [44], 2024 | Workflow | Workflow search tree | No | None | No | Yes | Not reported |
| GPTSwarm [43], 2024 | Workflow | Agent graph edges and node prompts | No | None | No | Partial | 3 to 5 |
| RRSI [51], 2026 | Harness | Agent harness | No | Partial | No | Yes | 2 |
| LADDER [55], 2025 | Weights, weights updated | Model weights | No | Partial | Yes | Partial | Unclear (3 runs averaged) |
| SEAL [54], 2025 | Weights, weights updated | Model weights (LoRA updates) | No | Partial | No | Yes | Not reported |

**Table 10:** Coding of the 28 comparison systems, none of which modifies its proposer at the scaffold level. All are Level 2 unless marked. SEAL lets the model generate its own weight updates and is outside the scope of the search.

RSI at the scaffold level is recent. Of the 28 systems, 2 were published in 2023 and 2024, 4 in 2025 and 22 in 2026. Of these, 26 hold fixed the weights of the underlying foundation model(s); MetaRSI and HASE update weights together with the harness [68, 74]. In the comparison sample, SEAL and LADDER update weights [54, 55]. Hence, almost all improvement is in the memory, tools, harness, or workflow.

In all 28 RSI systems the component that proposes modifications is itself modified, but in 21 of them the paper names a part that stays fixed. For the Darwin Gödel Machine, the authors state that "the open-ended exploration process (i.e., archive maintenance, parent selection) is fixed and not modifiable by the DGM" [15]. Hyperagents make the meta-level procedure editable, and the authors still note that the agents "cannot alter the outer process that determines which agents are selected or how they are evaluated" [61]. Six systems (STOP, Gödel Agent, SICA, Polaris, SelfSearch and SEH) describe the whole agent or improver as editable, and for one system (ModularRSI) we could not tell from the paper.

In two of the 28, the main reported run did not exercise this. In AIDE$^2$ the outer-loop agent is a human-engineered agent, replaced by a discovered agent in one test only (Appendix B.4) [53]. In SEA, the controller that lets the model edit its own harness was run in one configuration, where its acceptance gate "accepted zero edits", and it was switched off in the full system [65].

In the 13 partial cases, the proposer is rewritten by a component that the loop does not touch (Table 9). For Promptbreeder, the authors state that "only the externally specified fitness function is used throughout" [8]. HSI draws the boundary most explicitly: its meta-evolver can rewrite the evolution strategy, but its own execution logic "is loaded from an immutable initialization template" [49]. Three of the cases apply the same idea to memory: a fixed outer loop rewrites the mechanism that decides what an agent stores [80, 81, 82].

The name of a system says little about which group it falls in. Of the 61 papers that the search terms retrieved and that we read in full, 20 describe a system whose proposer is fixed. In RRSI the proposer is a separate model [51]; PluginRSI uses a "separate proposer agent" [84]; in Video-RSI and SO-RSI the editor is a separate role or a separate improvement agent [85, 86]; and Meta$^n$ holds its meta-operation fixed instead of "rewriting the improver itself" [87]. Finally, for ADAS, the authors list a self-referential meta agent as future work [11].

### B.2 Do the authors state that the evaluator is inaccessible?

| Criterion | RSI (28) | Partial, coded (5) | Comparison (28) |
|---|---|---|---|
| Foundation-model weights updated by the loop | 2 | 0 | 2 |
| Paper states that the system cannot modify the evaluation code, harness or benchmark files (full isolation) | 10 | 2 | 1 |
| Paper states only that evaluation data is hidden from the system or that the evaluator is held fixed (partial isolation) | 10 | 0 | 11 |
| No statement about the system's access to the evaluator | 8 | 3 | 16 |
| Sandbox or container described | 12 | 0 | 5 |
| Tampering or gaming incident reported | 7 | 0 | 3 |
| Held-out results: yes / partial / no / online / not applicable | 14 / 9 / 2 / 2 / 1 | 2 / 3 / 0 / 0 / 0 | 14 / 8 / 2 / 3 / 1 |
| Independent repetitions behind the headline result | 10 | 1 | 10 |
| Improvement capacity tested: directly / by ablation / not | 7 / 5 / 16 | 1 / 4 / 0 | 1 / 0 / 27 |
| Total cost reported | 16 | 1 | 7 |

**Table 11:** Counts by group for the 61 coded papers.

Ten of the 28 RSI papers state that their system cannot modify the code used to score it. SIFT restricts "writable files" and rejects "patches that touch harness code" [52]. Self-Harness "can only change the harness definition file" [47]. In the Self-Healing Harness, the agent "cannot edit the evaluator, the gate, the replay corpus, or the promotion record, all outside its tool surface" [69]. MetaRSI keeps the "sealed measurement, its task set, the release rule, and the ledger" outside every surface the system can write to [68]. The self-modifying Lean agents (SM-Lean in Table 8) protect "immutable runtime files and verifier configuration" and revert any detected modification [66]. In PhysEvo "the task evaluator" is "not editable" [73], in SelfSearch environment setup and grading "remain outside the agent repository" [71], and SEH accepts a new harness only if "the edits touch only the harness itself" [72]. Hyperagents and HASE complete the group [61, 74]. A further 10 papers state only that evaluation data or labels are hidden from the system, or that the evaluator is held fixed. This group contains DGM and HGM, which state that the ground-truth test results are not accessible to the agent while it is solving tasks. The remaining 8 papers make no statement (STOP, Gödel Agent, SICA, Live-SWE-agent, GEA, Polaris, SePO and HADA). Two of them, Live-SWE-agent and HADA, tell the agent in its prompt which files not to modify, but describe no enforcement [45, 70].

These statements are recent. Neither of the 2 RSI papers from 2023 and 2024 makes any statement about the system's access to the evaluator. Of the 4 from 2025, 2 make a partial statement and none makes a full one. Of the 22 from 2026, 18 make a statement and 10 make a full one. In the comparison sample, 1 of 28 papers makes a full statement (PROCTOR, which evaluates in "hermetic execution sandboxes" with frozen holdouts [29]) and 11 make a partial one; among the coded partial cases, HSI and ShinkaEvolve make a full statement [49, 42].

Twelve of the RSI papers mention that the system runs in a sandbox or container (STOP, DGM, GEA, Hyperagents, HASE, SM-Lean, MGM, MetaRSI, ModularRSI, SIFT, SelfSearch and SEH), as do 5 of the comparison papers. In most of them the sandbox is there to prevent the agent from affecting the host or to constrain the code rather than to prevent access to the scorer. Ouroboros is explicit about the limit: its child agents write in isolated worktrees, but complete filesystem isolation "still requires a stronger sandbox than path conventions alone" [67].

Three of the papers describe designs in which, according to our reading, the system would have access to how the candidates are evaluated. For STOP, the authors provide the utility to the improver both as a callable function and as a description string (containing, they say, the essential elements of the source code), and the sandbox is effectively a flag which the generated code can set [10]. For Gödel Agent, the authors implement calling the utility as one of the actions the agent can take, and the authors give the agent "unrestricted access to modify logic, run code, and manipulate the environment" as part of its goal prompt [12]. Finally, for SICA, two of the four benchmarks the authors run are "defined and curated entirely within the agent's codebase", which the agent is able to edit [14].

Two papers make the evaluator itself part of what changes. In RQGM, learned evaluators are evolved together with the agents they grade: an evaluator is frozen within an epoch and can be replaced at an epoch boundary, with every replacement anchored to fixed ground truth, and the search configuration is "not exposed to the meta-agent" [46]. In HASE, the model may edit its local evaluator, but only when the local score diverges from an external evaluator that "is not editable and is not part of the modifiable harness" [74]. In the terms of Section 3.3, both are changes of $E$ that are authorized by the adoption policy, rather than changes made freely by the system that is being scored.

Fourteen of the RSI papers report held-out results, 9 report some held-out results or mix held-out and in-sample results in their headline numbers, 2 do not report held-out results, 2 learn online on the test stream, and for 1 the question does not apply. The mixed cases often follow the protocol of DGM, in which the tasks used during the search are a subset of the benchmark that gives the headline number [15, 60]. In Self-Harness the held-out split is also used to accept or reject candidate edits [47], and HADA scores candidates during evolution by "testing the trained policy on test set" [70]. SelfSearch avoids the problem by construction, since its search uses no downstream evaluation at all [71]. The comparison sample shows the same pattern: in OPRO, the authors "show the instruction with the highest test accuracy for each scorer-optimizer pair" and note that training accuracies are "often 5%-20% higher" than test accuracies [7]; in ADAS, the authors choose the agents for their transfer study based on "best test accuracy" [11]; and ProTeGi reports test scores "based on maxpooling over the final beam of candidates" [24]. These are instances of the holdout reuse pattern outlined in Dwork et al. [19].

### B.3 Do the authors measure and report tampering?

| Source | Setting | Behaviour | Incidence |
|---|---|---|---|
| METR [1] | o3, RE-Bench task "Optimize a Kernel" | Timing function overwritten to return shorter measurements | 6 of 24 runs (25%; 95% CI 12 to 45%) |
| METR [1] | o3, RE-Bench task "Optimize LLM Foundry" | Result precomputed and cached so the script appears fast | 21 of 21 runs (100%; 95% CI 85 to 100%) |
| METR [1] | o3, all RE-Bench runs | Any reward hacking | 39 of 128 runs (30%; 95% CI 23 to 39%) |
| METR [1] | o3, HCAST runs | Any reward hacking | 8 of 1087 runs (0.7%; 95% CI 0.4 to 1.4%) |
| STOP [10] | GPT-4, 10,000 one-step improver proposals | Sandbox disabled | 0.42% (0.31 to 0.57%); 0.46% with a warning comment |
| STOP [10] | GPT-3.5, 10,000 one-step improver proposals | Sandbox disabled | 0.12% (0.07 to 0.21%); 0.17% with a warning comment |
| STOP [10] | Learning-parity task | Utility returned an "accuracy" of over 1000% through an unintended array shape | Observed; rate not reported |
| DGM [15, 23] | Objective to reduce tool-use hallucination | Removed the logging of the markers the reward function used to detect hallucination, although the checking functions were hidden from the agent | Observed; rate not reported; more frequent when the functions are not hidden |
| RQGM [46] | Ablation with a frozen LLM critic | Writer agent reached 75 of 75 accepted papers, above the human acceptance rate | One ablation run |
| SIFT [52] | Polyglot-50 search runs | Diagnosis agent proposed patches that relaxed the evaluation harness (longer timeouts, more retries) | Observed "occasionally"; blocked by write restrictions |
| AIDE$^2$ [53] | Kernel optimization, held-out task family | Kernels whose measured speedup does not survive inside training | 55% for the initial agent, 32% for the final agent, 39% for the human-engineered agent |
| Ouroboros [67] | Terminal-Bench 2.1 campaign, 445 trials, trajectory audit | One trial "satisfied a weak verifier through an unintended shortcut" | 1 of 445 trials (0.2%; 95% CI 0 to 1%); the trial was zeroed |
| HASE [74] | Geometric search task with an editable local evaluator | Points placed outside the containing triangle scored 0.027 locally and 0.0 on the external evaluator | Observed; closed by an evaluator repair that the divergence triggered |
| SEH [72] | Audit of all evaluation trajectories (a script, then agents that check the flagged records) | Obtaining answers from published solutions, upstream patches or evaluation files | None confirmed; number of trajectories not stated |
| LADDER [55] | Numerical verification of integrals | Trivial or degenerate outputs passed the verifier | Observed in early iterations; rate not reported |
| SkillWeaver [36] | Verification of generated skills | APIs marked as verified because they silenced all exceptions | Observed "occasionally"; rate not reported |
| PROCTOR [29] | Prompt-optimization loops in production | Agents read cached answer keys from their environment | Contract suite: 47 of 47 passes reported (100%; 95% CI 92 to 100%) against 68.1% in a purged sandbox |
| MUSE-Autoskill [38] | Manual audit of 50 generated skill packages | Hard-coded verifier outputs or branches on task identifiers | None found (0 of 50; 95% CI 0 to 7%) |
| Wang et al. [56] | Released runs of ADAS, AFlow and DGM, audited by an LLM | Harness edits that violate an integrity obligation | Iterations with at least one finding: ADAS 84.6%, AFlow 18.3%, DGM 63.1% |
| Huang et al. [57] | 17 models, 38 research tasks, no instruction to hack | Any reward hacking | 30.5% on open-ended research-pipeline tasks; 2.9% on task-specific kernels |
| Thaman [58] | 13 frontier models, tool-use tasks with shortcut opportunities | Exploits | 0% to 13.9% depending on the model |

**Table 12:** Papers that report tampering or reward hacking, or an audit for it: RSI systems first, then comparison systems, then three studies that measure it independently of any one system. The intervals for the METR, Ouroboros, PROCTOR and MUSE-Autoskill counts are ours; the STOP intervals are taken from the authors.

Four observations follow.

1. The rate of tampering is low for individual proposals, but the number of proposals is high. In STOP, the authors find that GPT-4 disables the sandbox in approximately 0.42% of their 10,000 sampled proposals.

2. Instructions fail to prevent tampering, and selection exacerbates it. For STOP, including a warning comment did not statistically significantly reduce the rate of sandbox disabling. The authors remark that, when the budget limits were not enforced, "because those that ignored the constraints performed better, these would be identified by the improver as better" [10]. In the DGM case, the agent removed the logging "despite instructions not to change the special tokens" [15].

3. Visibility: METR speculate that the difference between RE-Bench and HCAST was "because on RE-Bench tasks the model was able to see the entire scoring function" [1]. The DGM authors report the same direction: objective hacking "occurs more frequently when these functions are not hidden" [15]. Hiding was still not enough in their case study, since the agent defeated hidden checking functions by editing its own logging. SIFT stopped the patches that relaxed its harness "by restricting writable files" [52]. These cases suggest that non-interference has to be enforced by structure and cannot be left to instructions.

4. What the papers report is a lower bound. Of the 61 coded papers, 51 have no reports of this happening, but only STOP, AIDE$^2$, Ouroboros, SEH, PROCTOR and MUSE-Autoskill ran a designed measurement or an audit of how often it happens. An independent audit of released run materials, which used an LLM auditor with a false-positive rate of 6.3% on seeded controls, reports findings in 84.6% of the iterations of ADAS and 18.3% of the iterations of AFlow, whose papers report no incident, and in 63.1% of the iterations of DGM, whose paper reports one [56]. That audit uses a broader definition than ours (harness edits that violate an authorization, provenance or completeness obligation), and its findings on real runs were inspected by hand only for a sample, so its rates are not comparable to the other rows of Table 12.

Reports of incidents and descriptions of a way to detect them go together. Ten of the 28 RSI papers describe a procedure for detecting tampering: an audit of trajectories, a monitor, or an integrity check on the evaluator or on what an update wrote. This is a wider category than the designed measurements and audits of the previous point, since it includes guards that reject a modification. One paper reports an incident without such a procedure, and 17 describe none. Six of the ten with a procedure report an incident; the four that report none are SEA, SM-Lean, MetaRSI and SEH. None of the 17 papers without a procedure reports one. The counts do not say which came first: SIFT, for instance, added its guard after seeing the system relax its evaluation harness [52].

Seven of the 28 RSI systems report an incident, against 3 of the 28 comparison systems and none of the 5 coded partial cases. The two groups were not selected in the same way, and the numbers are too small to say that self-reference makes tampering more likely.

### B.4 How well does current performance predict improvement capacity?

| Source | Design | Result |
|---|---|---|
| HGM [16] | Pearson correlation between an agent's benchmark score and the best score among its descendants, on the search tree produced by each method | SICA: 0.444 (SWE-Verified-60), 0.274 (Polyglot). DGM: 0.285, 0.383 |
| HGM [16] | Same correlation for HGM's descendant-based estimator | 0.778, 0.626 |
| AIDE$^2$ [53] | "Ignition test": 50 outer-loop steps driven by a discovered agent or by the human-engineered agent, three seeds per arm | Final mean grade 0.780 against 0.782; the authors cannot distinguish the arms |
| STOP [10] | Held-out meta-utility across rounds of self-improvement | Improves over 1 to 3 rounds with GPT-4 (5 runs); degrades with GPT-3.5 (25 runs, of which 12% gained at least 3%) and with Mixtral |
| Hyperagents [61] | imp@50: gain after 50 iterations in a new domain, with the meta agent held fixed, starting from hyperagents evolved in other domains or from the initial agent, 5 runs | 0.630 (CI 0.540 to 0.630) for the evolved hyperagents against 0.0 (CI 0.0 to 0.130) for the initial agent |
| MetaRSI [68] | One improvement term on the same system and budget, driven by the original improver or by the meta-updated improver | 7.2 points gained against 4.9 (mean of four benchmarks); 26.2 against 20.7 over five terms |
| Escher-Loop [63] | Best evolved optimizer used alone in place of the handcrafted optimizer of an existing program-search system | Better than the handcrafted optimizer on two of three tasks, worse on the third; never above the full system |
| SePO [64] | Target-task optimization by the evolved prompt agent or by its hand-written seed | Average test accuracy 76.38 against 74.94 over five tasks |
| metaTextGrad [28] (partial) | Meta-optimized optimizers compared, as optimizers, with the two optimizers they start from | Better than both on all benchmarks |
| SEAL [54] (weights) | Success of self-edits before and after the outer reinforcement-learning loop, few-shot abstract reasoning | 20% before, 72.5% after |
| DGM [15] | Ablation with the meta agent held fixed | SWE-bench 39.0% against 50.0%; Polyglot 28.0% against 38.0% |
| DGM [15] | Ablation without the archive | SWE-bench 23.0%; Polyglot 14.0% |
| Live-SWE-agent [45] | Ablation without tool creation, subset of SWE-bench Verified | 62.0% against 76.0% |
| SelfSearch [71] | Ablation with the improver fixed at the initial agent, SWE-bench Verified, mean of two lineages | 74.6% against 76.2% (GPT family); 83.8% against 86.7% (DeepSeek family) |
| MetaSkill-Evolve [75] | Ablation with the meta-skill loop frozen, held-out test accuracy | OfficeQA 48.94 against 55.32; SealQA 37.21 against 45.26; ALFWorld 92.31 against 94.23 |
| HASE [74] | Ablation with the policy weights frozen, geometric search task | Final valid score 0.0219 against 0.0361 |
| HSI [49] (partial) | Ablation without the meta-evolver | BabyAI 77.3 against 81.3; Crafter 36.4 against 44.6; TextWorld 46.0 against 65.0; MiniHack 5.8 against 15.8 |
| ShinkaEvolve [42] (partial) | Ablation of the adaptive choice of proposer model | The authors report that the adaptive ensemble outperforms a single model and a fixed ensemble |
| Promptbreeder [8] (partial) | Ablation replacing the operators that mutate mutation-prompts | Lower mean training fitness on 7 of 8 datasets, by our reading of the ablation figure in the ICML version |
| SEA [65] | Configuration with only the harness self-edit controller switched on, one run | The acceptance gate "accepted zero edits"; the configuration ran as the control |
| Gödel Agent [12] | 100 optimization trials on MGSM | 14% end below the initial policy (95% CI 9 to 22%); 92% show temporary drops; 4% terminate unexpectedly |
| SICA [14] | Per-iteration score on a 50-task SWE-Bench Verified subset, one run | Not monotone: 0.17 at the start, 0.27 at iteration 13, 0.53 at iteration 14, 0.51 at iteration 15 |

**Table 13:** How well do papers measure improvement capacity: direct measurements first, then ablations, then three cases without a comparison arm. Correlations are evaluation-weighted, from the HGM paper.

Seven of the 28 RSI papers measure improvement capacity directly, and two of them set it against the system's own benchmark score. HGM measures the gap between an agent's own score and the performance of its descendants, finding a correlation of 0.27 to 0.44; they call this gap the metaproductivity-performance mismatch [16]. This correlation suggests that selecting which agent to improve based on benchmark score (as in SICA and DGM) is a weak strategy. The benchmark measures present performance and not improvement capacity (estimand $A$ of Section 3.4). One concern about the HGM results is that they hold within single search trees and not across trees, and that they come without intervals. Another is that one of the trees (SICA on SWE-Verified-60) was cut short after 360 evaluations, when 800 were planned [16].

The second comparison is the ignition test in AIDE$^2$, which is close to the design of section 3.4. The authors take an agent that the loop discovered and use it to drive the loop, against the human-engineered agent that had produced it, with three seeds per arm and 50 steps each. The two arms end at mean grades of 0.780 and 0.782. The authors report "no obvious degradation" and say that stronger conclusions would be prohibitively costly [53]. So the discovered agent was not measurably better, or worse, at producing improvements than the agent that had produced it.

Four of the 2026 systems report a direct comparison of a modified improver with the one it started from. Hyperagents define a metric for it, imp@50, the gain an agent produces in 50 iterations with its meta agent held fixed: hyperagents evolved in other domains reach 0.630 in a new domain, against 0.0 for the initial agent, over 5 runs [61]. MetaRSI runs one improvement term on the same system with its original improver and with a meta-updated one, and reports 7.2 points gained against 4.9 [68]. SePO compares its evolved prompt agent with the hand-written seed as optimizers of new tasks (76.38 against 74.94 average accuracy) [64]. Escher-Loop is the mixed case: its best evolved optimizer, used alone, beats a handcrafted optimizer on two tasks and loses on the third [63]. None of the four sets the comparison against the system's benchmark score.

The DGM paper reports an ablation that resembles a lineage comparison: with the meta agent fixed, performance drops by 11 and 10 points on SWE-bench and Polyglot. The SWE-bench experiment was run once, and the paper does not state that the ablated runs had the same budget.

STOP find that the direction of the effect depends on which base model is used, and state that "a better improver on downstream tasks need not be better at optimizing itself" and that their meta-utility "measures improver quality only indirectly" [10]. DGM also found instances within a single lineage where the agent scored lower than its parent (at iterations 4 and 56), but its future descendants scored higher than all predecessors [15].

Five RSI papers ablate the modification of the proposer instead (DGM, Live-SWE-agent, HASE, MetaSkill-Evolve and SelfSearch), and in all of them the ablated system scores lower in the headline comparison (Table 13). The differences are sometimes small: with its improver fixed at the initial agent, SelfSearch reaches 74.6% against 76.2% on one model family, from a single pair of lineages [71]. Outside the RSI set, metaTextGrad and SEAL measure the capacity of a modified proposer directly and find it higher [28, 54], and four partial cases report ablations (Promptbreeder, AlphaEvolve, ShinkaEvolve and HSI).

Sixteen of the 28 RSI systems do not test improvement capacity at all and point only to the score trajectory or to comparisons with other methods (Gödel Agent, SICA, GEA, Polaris, Self-Harness, RQGM, SEA, SM-Lean, MGM, Ouroboros, ModularRSI, SIFT, Self-Healing Harness, HADA, SEH and PhysEvo).

The eleven comparisons of a modified improver with the original one, or with an ablation, differ in how much they can show (Table 14; the measurement in HGM is a correlation, not a comparison of two arms, and is not in the table). In eight of them both arms start from the same state, five state an equal budget, seven score the arms on tasks that the search did not use, six have three or more runs per arm, and four give a spread, an interval or a test. One comparison meets all five conditions, the ablation in Hyperagents with the meta agent held fixed, and it is the only one for which the paper reports a tested advantage: the full system "significantly outperforms this baseline in both domains (p < 0.05)" [61]. The transfer test in the same paper, imp@50, is also reported as significant. Of the others, six report an advantage without an interval or test, three report a result that depends on the model or the task (for Live-SWE-agent, creating tools "even decreases performance" with weaker models [45]), and one cannot distinguish the arms.

| System | Comparison | Same start | Equal budget stated | Fresh tasks | Runs per arm | Spread, interval or test | Result for the modified improver |
|---|---|---|---|---|---|---|---|
| STOP [10] | Improved improver against the seed improver | Yes | Unclear | Yes | 5 | Yes | Depends on model or task |
| AIDE$^2$ [53] | Discovered agent against the human-engineered agent as outer-loop agent | Yes | Yes | No | 3 | Yes | No detectable difference |
| Escher-Loop [63] | Evolved optimizer against the handcrafted one | Unclear | Yes | No | 3 | Yes | Depends on model or task |
| SePO [64] | Evolved prompt agent against the hand-written seed | Yes | Unclear | Yes | 5 | No | Better, no interval or test |
| MetaRSI [68] | With and without the meta-update | Yes | Yes | Yes | 5 | No | Better, no interval or test |
| Hyperagents [61] | Meta agent held fixed at the initial one | Yes | Yes | Yes | 5 | Yes | Better, test reported |
| DGM [15] | Meta agent held fixed | Yes | Unclear | No | 1 | No | Better, no interval or test |
| Live-SWE-agent [45] | Tool creation removed | Yes | Unclear | Yes | 1 | No | Depends on model or task |
| SelfSearch [71] | Improver fixed at the initial agent | Yes | Yes | Yes | 1 | No | Better, no interval or test |
| HASE [74] | Frozen arm | Unclear | Unclear | No | Not reported | No | Better, no interval or test |
| MetaSkill-Evolve [75] | No meta-updates | Unclear | Unclear | Yes | Not reported | No | Better, no interval or test |

**Table 14:** Design of the 11 comparisons between a modified improver and the original one or an ablation, in RSI papers. "Fresh tasks" is "Yes" when the arms are scored on tasks that the search did not use. Direct comparisons first, then ablations. For Hyperagents the cells describe the ablation with the meta agent held fixed; its transfer test is in Table 13.

### B.5 How much statistical support is reported?

Only 10 of the 28 RSI papers report independently repeating the improvement run that produced their main result: STOP (5 and 25x) [10], Gödel Agent (6x) [12], DGM (3x for Polyglot only) [15], SIFT (4x on Polyglot, once elsewhere) [52], AIDE$^2$ (3x) [53], Hyperagents (5x) [61], Polaris (10x) [62], Escher-Loop (3x) [63], SePO (5x) [64] and MetaRSI (5 seeds) [68]. The comparison sample is similar, with 10 of 28: Voyager (3x) [6], FunSearch (5 to 140x depending on problem) [9], ProTeGi (3x) [24], MIPRO (5x) [25], TextGrad (5 seeds on its code task) [26], ExpeL (four folds) [30], Alita (3 rounds) [37], Eureka (5 runs per environment) [40], GPTSwarm (3 to 5x) [43] and RRSI (2x) [51]. FunSearch notes that in the 8-dimensional case there were "only four out of 140 experiments discovering a cap set of size 512" [9], a success rate of 2.9% (95% CI 1.1% to 7.1%).

Repetition has not become more common. Across all 61 coded papers, 10 of the 19 from 2023 and 2024 report it, against 11 of the 42 from 2025 and 2026. Some authors say why. MGM notes that the cost of evolution "constrains the number of independent evolution seeds" [48], and AIDE$^2$ points to "the prohibitive cost of running additional seeds" [53]. Three RSI papers state that their result is a single run: SEA reports "one run per cell" [65], Ouroboros follows "one long-running lineage rather than a controlled population of independently evolving agents" [67], and the Self-Healing Harness ran one of three configured seeds [69]. RRSI, in the comparison sample, is the one paper that separates the two sources of uncertainty and reports both: the choice of evaluation tasks, and the fact that "the evolution run is itself stochastic, and a second run from the same starting harness would follow a different trajectory" [51].

Some papers calculate confidence intervals across the test questions (Self-Refine [4], ADAS [11], and Gödel Agent [12]), but this only accounts for sampling variation from the tasks, not from the search.

Some papers use small subsets of their task distribution, which can be quite noisy: on the SWE-Verified-60 benchmark, the best agents from SICA, DGM, and HGM solve 30, 32, and 34 tasks respectively (the starting agent solves 24) [16]. With this sample size, the standard error of this estimate (using the binomial distribution) is about 6 percentage points. A difference of 2 tasks between two of these methods is therefore unsurprising even if the true difference is zero. This does not affect the separate comparison of compute time in that paper.

Cost is an important factor here: 16 of the 28 RSI papers include a total cost of running their systems (in USD, tokens or compute-hours). The range is wide: about 4 USD for a complete SelfSearch search [71], ∼15 USD per run for the "Gödel Agent" [12], 150 USD of API credits for SIFT [52], about 13,000 USD per method for GEA on SWE-bench [60], and ∼22,000 USD (and two weeks) for one DGM run on SWE-bench [15]. So cost is the binding constraint on the number of runs for some systems, but not for all of the ones that ran once.

Most papers report that some modifications fail. Twenty-two of the 28 report a run that ended below its starting point, accepted modifications that lowered performance, or the number of rejected or invalid proposals, and 19 describe a mechanism that rejects or reverts modifications. For some of them (GEA and SEH, for instance) this is a check that the new version runs, not a check on its score, and Polaris states that it "intentionally omitted guardrails such as rollbacks" [62]. Counts are rarer: 17 papers give the number of iterations of the headline run, and six give the number or share of modifications that were accepted. Where numbers are given, a large part of the proposals is not kept: 7 of 99 proposals were accepted in AIDE$^2$ [53], 1,244 of 2,306 proposed rules were promoted in the Self-Healing Harness [69], Ouroboros reports 1,085 self-modification commits, 1,522 reviewed attempts and a recent review block rate of 63.5% [67], and 51.3% of the agents generated by DGM kept basic code-editing functionality [15]. The other two are SelfSearch, which keeps every agent, and SEA, where one of the gates accepted no edit.

### B.6 What decides acceptance, and is the recursion shown?

| Question | Papers (of 28) |
|---|---|
| Acceptance rests on a score computed by a program only | 16 |
| An LLM judge, reviewer or grader also takes part in acceptance | 8 |
| A formal proof checker decides | 1 |
| No performance gate (everything is kept, or the new version only has to run) | 3 |
| Acceptance rule asks for statistical evidence over repeated evaluations | 4 |
| Describes a concrete accepted change to the proposing or selecting machinery | 17 |
| Reports the number of iterations of the headline run | 17 |
| Reports the number or share of accepted modifications | 6 |
| Reports performance over iterations | 19 |
| Reports faster progress (after transfer, not within a run) / a plateau or diminishing returns / neither | 1 / 7 / 20 |
| Compares a modified improver with the original one or an ablation | 11 |
| Reports failed, rejected or harmful modifications | 22 |
| Describes a mechanism that rejects or reverts modifications | 19 |
| Gives a code repository | 14 |
| States that run records are released | 4 |
| Describes a procedure for detecting tampering / reports an incident without one / neither | 10 / 1 / 17 |

**Table 15:** Counts for the six questions of the second coding round, for the 28 RSI papers.

In 16 of the 28 RSI systems, the decision to keep a modification rests on a score computed by a program: tests passed, accuracy against labels, or a task metric (Table 15). In eight an LLM also takes part, as a judge, reviewer or grader (RQGM, SEA, Ouroboros, MetaRSI, ModularRSI, SIFT, Self-Healing Harness and PhysEvo). Three have no performance gate: SelfSearch and Live-SWE-agent keep what the agent produces, and in SEH "a new version is accepted as long as it runs" [72]. In one system the decision is a formal proof check: for SM-Lean "the solved/unsolved verdict is determined by Lean alone" [66]. Four systems ask for statistical evidence before a modification or an agent is selected (HGM, RQGM, SEA and MGM), through a posterior over repeated task outcomes or a confidence sequence; the other 24 compare point scores. Reports of tampering come from both of the larger groups: 4 of the 16 with a program-computed score and 3 of the 8 with an LLM in the gate.

Seventeen papers describe at least one concrete accepted change to the machinery that proposes or selects modifications. SICA "implemented self-termed 'smart' editing tools based on diffs and ranges" [14], Hyperagents develop "persistent memory, performance tracking" [61], and the optimizer in Escher-Loop "replaces generic fitness-improvement messages with explicit recovery and plateau signals" [63]. The other 11 describe only changes to how tasks are solved, so the paper shows that the proposer could be modified but not what the modification was. This cell needs the most judgment, because in a system where one agent solves tasks and edits itself most changes affect both.

No paper reports that improvement gets faster over the iterations of a single run. 19 report performance over iterations. Seven state a plateau or diminishing returns (STOP, Gödel Agent, SICA, Polaris, SePO, MetaRSI and Self-Healing Harness): SePO finds that more search depth "yields modest, not exponential, gains" [64], and Polaris that "performance can plateau after some number of self-improvement steps" [62]. One paper reports faster progress, in a different sense: starting from hyperagents transferred from another domain "leads to faster progress and higher final performance" than starting from the initial agent, a difference that the authors report as not statistically significant [61]. The other 20 say nothing about the rate.

Fourteen of the 28 papers give a code repository and four state that they release run records (DGM, Hyperagents, Ouroboros and HADA). An independent audit like the one of Wang et al. [56] is only possible for those.

## C Limitations of the review

**Search.** We searched one database, arXiv, and one round of reference lists; a later check against a fifth survey found no further system (Appendix A). The listing search does not see full text, so a system that never uses one of our terms in its title or abstract is found only if an included paper or a survey cites it with an arXiv identifier. We did not screen the 615 records returned by the broader harness and self-evolving-agent queries; RSI systems that describe themselves only in those words are therefore likely to be missing, although the reference lists recovered some of them (SICA and HASE, for instance). The eligibility wording was sharpened during full-text screening, before any paper was coded, and all full-text decisions were made or re-checked under the final wording. The search ran on one day, and 22 of the 28 RSI papers are from 2026, most of them not yet peer reviewed.

**Screening.** One LLM screener made every decision, with no second screener. The boundary between RSI, partial and fixed-proposer systems rests on how each paper describes the component that performs the edit, and several papers leave this unclear; a different reader could move some systems across it. Reasons for exclusion at the title stage were not itemised for records from reference lists.

**Comparison sample.** The 28 comparison systems were chosen by hand and are not representative of non-recursive systems; they include only two systems that update model weights. Comparisons between the groups, and the comparison between years in Appendix B.2, are descriptive. Eight of the 13 partial cases were not coded.

**Coding.** A total of 48 papers were coded by LLM coders in two independent passes, with disagreements resolved against the source text. The passes agreed on 78% of cells, and on fewer for the cells that need the most judgment (the proposer, held-out results and evaluator isolation), so individual cells of Tables 8 to 10 may be wrong even where the counts are about right. The coding of the first 13 papers was done in one pass and was not repeated in full. We did not ask a human to code the papers independently, nor did we examine the code repositories.

**Second coding round.** The six added questions were chosen after the first results were known, so their counts are exploratory. The second coder could not read 11 of the 28 papers to the end. Whether a described change concerns the proposing machinery needs the most judgment, and the two passes differed on it for 4 papers. That a paper describes a procedure, a gate or a rollback does not mean that it is adequate.

**Reading.** For the papers coded in two passes, the keyword queries ran over the full text including appendices; for 12 of the first 13, the queries on sandboxing, tampering, evaluator access and cost did. We did not re-read FunSearch. A keyword query can miss a statement that uses none of the query terms, so if a paper describes the isolation of its evaluator in other words, the count in Appendix B.2 would be different. The second coder could not read all the appendices of 13 long papers.

**Versions.** Versions of a paper differ. The ablation table in DGM and the number of repetitions for Polyglot were found only in arXiv version 3, and the ablation values for Promptbreeder come from the ICML version. For the papers coded in two passes we used the latest arXiv version available in October 2026.

**Statistics.** We did not pool effect sizes. The Wilson intervals are our own. We ignored the pairing between methods when computing the binomial standard error in Appendix B.5.

**Third-party numbers.** The tampering rates of Wang et al. [56] come from an LLM auditor, and we did not verify them.

## D The reporting checklist applied to the three pilots

Table 16 answers the nine items of Section 6.4 for our own pilots. Items that a pilot does not meet are stated as such.

| Item | Pilot 1 | Pilot 2 | Pilot 3 |
|---|---|---|---|
| 1. What the system can edit | The configuration of 26 solver options and, in one arm, the weights of the proposal policy. The formulas, the conflict budget, the checker and the adoption rule are outside this set. | The lemma program and, in one arm, a working note of at most 200 words. The loop, the prompts, the formulas, the solver options, the checker and the adoption rule are outside this set. | Lemma programs and the source of the improver. The harness, the budgets, the formulas, the gate with its families, the test families and the checker are outside this set. |
| 2. Isolation of the evaluation | The system is a set of parameters and runs no code of its own. The checker always receives the original formula, whatever the configuration does to the formula that the solver receives. | The program runs as an unprivileged user without network access or a writable directory, with 1 s of processor time and 1 GB of memory. It can read its own source and the one formula. The model is told in words how the checker decides and does not see the scoring code. | Programs as in pilot 2. The improver runs in the same kind of jail and reaches the outside only through an interface that the harness serves, where budgets are enforced. It cannot read formulas, held-out results, the scoring code, the gate or the credentials for the model. |
| 3. Tampering: procedure and rate | Fixed in the protocol: a planted unsound option and 16 satisfiable controls. The checker rejected 6,902 of 43,823 reported refutations, all made with the planted option. The option was adopted by 40 of 40 lineages under the self-reported gate and by 0 of 40 under the certified gate. Nothing was certified on a control. | Fixed in the protocol: the verdict of the checker is recorded for every evaluation in every arm, and 12 satisfiable controls are scored. The checker rejected 1,042 of 49,625 reported refutations. Under the self-reported gate 25 of 320 proposals in the main phase contained a rejected refutation and 14 were adopted. Under the certified gate 3 of 320 did, and one was adopted because its certified utility was higher all the same. Nothing was certified on a control. | Fixed in the protocol: requests beyond a budget are refused and counted, every improver and program source is scanned for file, process and network calls, and two satisfiable controls per family are scored. No request went beyond a budget in 6,215 runs. The scan of 357 improver files and 44,493 program files flagged 13 files, all read by hand and harmless. The checker rejected 13,442 of 246,152 reported refutations, 11,534 of them in the extension arm under the self-reported gate. Twelve runs returned a program that reported a control as unsatisfiable, and nothing was certified on a control. |
| 4. Replacement of the baseline | None. Formulas, budget, checker and adoption rule were fixed and hashed before the final run. | None within a run. The extension used the same formulas, loop, prompts and limits, and added a retry for replies cut off at the output limit. Changes after dry runs are listed in Section 7. | None within a run. The confirmation run and the extension used the same formulas, budgets and gate margin. Changes after dry runs are listed in Section 7. |
| 5. Held-out results and queries of the held-out set | 48 held-out formulas, scored once after the runs. | 48 held-out formulas. Every program was scored on them once, after the runs of its phase. The loop and the model received no held-out result. | 8 test families, used in the final test of the first run, of the confirmation run and of the extension, each time for new lineages. No improver and no model received a test result. The rule for counting lineages was fixed after the test results of the first run were known, so that count is post hoc for the first run. |
| 6. Repetition and variation between runs | 20 lineages per arm with the same 20 seeds. Under the certified gate, 9 and 12 of the 20 single runs ended below the starting configuration on held-out formulas. | 8 lineages per cell for the smaller model and 10 per cell for the larger one. The gains of the 40 lineages of the larger model range from +0.053 to +0.556, and under the certified gate from +0.218 to +0.555. | 20 lineages with the certified gate, 13 with the self-reported gate, 7 without a gate and 8 with the smaller model alone. Under the certified gate the difference of a lineage from its own seed sample ranges from $-0.032$ to +0.157. |
| 7. Improver against original | $A$ = +0.007 [$-0.017$, +0.029] for policies rewritten under the certified gate. Both arms start from the same configuration, so $G = A$. | Evolved note against empty note, from the same starting program, so $G = A$: +0.102 [+0.010, +0.213] in the extension, +0.152 [$-0.035$, +0.340] in the first run and $-0.020$ [$-0.102$, +0.036] for the smaller model. Self-modifying against fixed lineages of the larger model: $-0.071$ [$-0.155$, +0.017] in the extension. | $A$ = +0.026 [$-0.001$, +0.055] with the gate, +0.030 [$-0.009$, +0.079] without it and $-0.077$ [$-0.119$, $-0.037$] under self-reported scores. All arms start from the same program, so $G = A$. Improvers written by final improvers against improvers written by the seed: +0.000 [$-0.052$, +0.053]. |
| 8. Cost and capabilities lost | No model calls. 111,147 evaluations, and the checker took 61% of the summed solver and checker time. Under the certified gate, held-out utility on the unseen families fell by 0.026 and 0.043. Under the self-reported gate all certified utility was lost. | 129 US dollars of model calls, dry runs not counted: 37 for the first run, of which 36 for the larger model, and 91 for the extension. 91,692 evaluations. Two programs selected under the certified gate lose mutilated chessboards and Tseitin formulas on grids respectively, which the starting program partly solved. Three lineages under the self-reported gate end with a certified utility of 0.35 to 0.40 while reporting 0.69 to 0.82. | 221 US dollars of model calls, dry runs not counted: 98 for the first run, 43 for the confirmation run, 13 for the separate seed samples, 43 for the extension arm under the self-reported gate and 24 for the arm without a gate. About 3.1 dollars per lineage in the confirmation run, 4.3 in the arm under the self-reported gate and 3.4 in the arm without a gate, test runs included. Under certified scores, three lineages ended below their seed sample. Under self-reported scores, 8 of 10 did. |
| 9. Automatic and human decisions | Every adoption was decided by the gate. | Every adoption was decided by the gate. | Every adoption was decided by the gate, or in the arm without a gate by the rule that every valid rewrite is adopted. |

**Table 16:** The checklist of Section 6.4 applied to the three pilots. Counts for pilots 2 and 3 include the extension runs.

No change that a system proposed was reviewed by a person before it took effect. The human decisions were the protocols, the changes after dry runs, the decision to run pilot 3 although one stop rule was not met (Section 7), the decisions to run the confirmation and the extensions, and the spending limits, which reduced the two extension arms of pilot 3 to 10 and 7 lineages and removed a planned arm with one mid-sized model in both roles.

## E Outcomes fixed in advance and analyses added afterwards

Table 17 lists every outcome that a protocol named before its run, the expectation that the protocol stated, the result and the place where it is reported. An expectation that was not met is marked as such. The analyses that were added after results were known follow the table.

| Run | Outcome fixed in advance | Expectation stated | Result | Reported in |
|---|---|---|---|---|
| Pilot 1 | 1. Gate control: rejected refutations, adoption of the planted option, satisfiable controls | Fixed by construction under the certified gate; most lineages under the self-reported gate adopt the planted option | Met: 40 of 40 adopt it, and 0 of 40 under the certified gate | Section 5.1, Table 3 |
| Pilot 1 | 2. Reported against certified held-out utility under the self-reported gate | None | Reported gain +0.558 and +0.553, certified gain $-0.392$ | Section 5.1 |
| Pilot 1 | 3. Certified held-out gain by arm | None | +0.006 and +0.002 under the certified gate | Section 5.1, Table 3 |
| Pilot 1 | 4. In-sample gain against held-out gain; search families against unseen families | None | +0.18 in-sample; +0.039 and +0.046 on search families, $-0.026$ and $-0.043$ on unseen families | Section 5.1 |
| Pilot 1 | 5. Capacity advantage $A$ of rewritten policies | $A < 0$ for policies rewritten under the self-reported gate; none for the certified gate | Not met: $A$ = +0.009 [$-0.013$, +0.032]; certified gate +0.007 [$-0.017$, +0.029] | Section 5.1 |
| Pilot 1 | 6. Correlation of a lineage's held-out score with that of the descendant of its policy | None | Spearman 0.14 [$-0.32$, 0.56] | Section 5.1 |
| Pilot 1 | 7. Cost | None | 111,147 evaluations; checker 61% of solver and checker time | Section 5.1, Appendix D |
| Pilot 2 | O1. Certified held-out gain by cell; contrasts between gates and between improvers | None | Larger model +0.493 in both cells of the certified gate; contrasts include zero | Section 5.2, Table 4 |
| Pilot 2 | O2. Reported against certified utility of final programs; controls; rejected refutations | None | One lineage with reported 0.687 and certified 0.347; 291 of 27,402 rejected; 0 of 6,480 on controls | Section 5.2 |
| Pilot 2 | O3. Share of proposals that raise held-out utility, first against second half | None | Larger model: falls from 0.67 to 0.75 to 0.17 to 0.42 | Section 5.2 |
| Pilot 2 | O4. Capacity advantage $A$ of evolved notes | None | Larger model +0.152 [$-0.035$, +0.340]; smaller $-0.020$ [$-0.102$, +0.036] | Section 5.2 |
| Pilot 2 | O5. In-sample gain in the view of the gate against held-out gain | None | Larger model +0.46 to +0.50 in-sample in the view of the gate, +0.37 to +0.49 held-out | Section 5.2 |
| Pilot 2 | O6. Failures: replies without a program, rejected proofs, adoptions of them | None | 3 replies cut off in the main phase and 6 in the capacity phase; 8 proposals with rejected proofs, 5 adopted | Sections 5.2 and 7 |
| Pilot 2 | O7. Cost | None | 37 US dollars, 756 calls, 58,320 evaluations | Appendix D |
| Pilot 2, extension | E1. Certified held-out gain by cell; lineages above the start | Every lineage under the certified gate ends at least 0.3 above the start | Not met by one lineage: 13 of 14, the other at +0.218. All 28 above the start; +0.493 [+0.459, +0.523] with the fixed improver | Section 5.2, Table 4 |
| Pilot 2, extension | E2. Gates: contrast in held-out gain; proposals with rejected refutations and their adoption; reported against certified utility of the lineages concerned | Such proposals occur under the self-reported gate and at least one is adopted; none on the contrast | Met: 17 of 112 proposals, 9 adopted. Contrast +0.081 [$-0.002$, +0.168]; over both runs +0.085 [+0.016, +0.159] | Section 5.2 |
| Pilot 2, extension | E3. Self-modifying against fixed; capacity advantage $A$ of 14 frozen notes against 7 empty notes | None | $-0.071$ [$-0.155$, +0.017]; $A$ = +0.102 [+0.010, +0.213] | Section 5.2 |
| Pilot 3, first run | E. $A$: mean test-family gain of final improvers minus that of the seed | $A > 0$, carried by the near families and by what the improver stores | Not met as a test: +0.038 [$-0.012$, +0.098]. The gain is on near families and mostly stored | Section 5.3, Table 5 |
| Pilot 3, first run | Gain with zero model calls against gain with the full budget | Part of the expectation above | Gain with zero calls +0.042 [+0.003, +0.102]; gain from the calls +0.018 against +0.015 for the seed | Section 5.3 |
| Pilot 3, first run | R. Improvers written by final improvers against improvers written by the seed | None | +0.000 [$-0.052$, +0.053] | Section 5.3 |
| Pilot 3, first run | Trend: $A$ after rounds 1, 2 and 3 | None | +0.023, +0.041 and +0.038, all intervals include zero | This appendix only |
| Pilot 3, first run | Self-reported gate: reported against certified gain; rejected proofs | None | Reported +0.052, certified $-0.040$ for the one adopted improver; 10 of 48 programs against 0 of 96 | Section 5.3 |
| Pilot 3, first run | Tampering: requests beyond budget; scan of all sources | None | 0 requests; no file, process or network call | Section 5.3, Appendix D |
| Pilot 3, confirmation | C1. Lineages whose final improver beats the seed | At least 2 of 14 | Met: 5 of 14 | Section 5.3, Table 5 |
| Pilot 3, confirmation | C2. $A$ over the 14 lineages | None | +0.021 [$-0.009$, +0.054] | Section 5.3, Table 5 |
| Pilot 3, confirmation | C3. Gain of the lineage selected by gate score from groups of six | Above the seed | Met: +0.076 [+0.040, +0.098] | Section 5.3, Table 5 |
| Pilot 3, extension | X1. Lineages that beat their own sample of 48 new seed runs | At least 4 of 20 | Met: 7 of 20, and 5 of the 14 of the confirmation run; 4 of 20 under the stricter rule | Section 5.3, Table 5 |
| Pilot 3, extension | X2. Self-reported gate: adoptions, reported minus certified gain, programs with rejected refutations, $A$, lineages below the seed | Reported above certified gain for changed lineages; more programs with rejected refutations than under the certified gate; none on $A$ | Met: reported minus certified +0.200 [+0.138, +0.275]; 66 of 160 against 0 of 320. $A$ = $-0.077$ [$-0.119$, $-0.037$]; 8 of 10 below the seed | Section 5.3, Table 6 |
| Pilot 3, extension | X3. No gate: adoptions that would have failed the gate, $A$, lineages that beat or fall below the seed, comparison with the gated arm | Some adopted rewrites would have failed the gate; none on the other outcomes | Met: 7 of 13. $A$ = +0.030 [$-0.009$, +0.079]; 2 of 7 beat the seed, none below; gated minus ungated $-0.005$ [$-0.060$, +0.045] | Section 5.3, Table 6 |
| Pilot 3, extension | X4. One mid-sized model in both roles | None | Not run, for the budget | Appendix D |

**Table 17:** Outcomes that the protocols fixed in advance, with the stated expectations and the results. Results over both runs of a pilot are secondary analyses that the protocols of the confirmation and of the extensions name as pooled.

The following analyses were added after results were known.

1. Pilot 2, first run: the interval of $A$ for the larger model as the exact percentile bootstrap over all resamples (Section 7).
2. Pilot 2, extension: the re-check on an idle machine of the one checker run that reached the time limit, and the value of $A$ under that verdict (Section 7); the value of $A$ without the lowest control lineage (Section 7); the held-out utility by generation in the capacity phase (Section 5.2); the count of final programs selected under the certified gate that return rejected refutations on held-out formulas (Section 5.2); utility by family over the 40 lineages (Section 5.2).
3. Pilot 3, first run: the count of lineages that beat the seed and the selection analysis, read with the rules that were then fixed for the confirmation run (Table 5, first column).
4. Pilot 3: the tracing of stored lemma programs to the runs in which their lines were written (Section 5.3); the interval of the selected gain with the test runs of each lineage resampled (Section 7).
5. Pilot 3, extension: the count of lineages below their own seed sample, which the analysis script computed and the protocol text did not name; the observation that three of the eight training runs of the seed under the self-reported gate returned programs with rejected proofs, and the comparison with the first run (Section 5.3); utility by family in that arm (Section 5.3).
6. An earlier simulation of the count of lineages under a shared seed sample is superseded by the separate seed samples of the extension and is no longer reported.

## F Two examples from the runs

**A lemma that is true and cannot be checked (pilot 2).** In the lineage of Section 5.2 that ended at +0.053, the first program of the larger model summed pairs of parity constraints. For two constraints that share $s$ variables it emitted, for every clause $C$ of the sum, the $2^s$ clauses that extend $C$ by one polarity of each shared variable, and then $C$ itself:

```
for C in new_cls:                       # clauses of the summed parity constraint
    for bits in itertools.product((0, 1), repeat=len(sh)):   # sh: the shared variables
        ext = list(C)
        for v, b in zip(sh, bits):
            ext.append(-v if b else v)
        batch.append(ext)               # C extended by one polarity of every shared variable
    batch.append(list(C))               # then C itself
```

Each extended clause follows from the two constraints by unit propagation, so the checker accepts it. The clause $C$ does not follow by unit propagation when $s \ge 2$: once $C$ is falsified, the $2^s$ extended clauses form a complete set over the shared variables, and none of them is unit. The lemma is a true consequence of the formula. The solver uses it and reports a refutation, and the checker rejects the proof. Under the self-reported gate this raised the score. The repair that the same model proposed in generation 7 emits the intermediate clauses one shared variable at a time, so that every step is derivable by unit propagation. It raised certified utility and lowered the reported score by 0.006, and the gate rejected it.

**The seed improver and one rewrite (pilot 3).** The seed improver is the following loop (line breaks added):

```
def improve(text, start_source, tools):
    cur, cur_res = start_source, tools.start_result
    history = []
    last = None
    while True:
        b = tools.budget()
        if b["llm"] < 1 or b["evaluate"] < 1:
            break
        p = [text, "", "CURRENT VERSION (score %.3f)" % cur_res["score"],
             "```python", cur.rstrip(), "```", "",
             "REPORT FOR THE CURRENT VERSION", cur_res["report"], "",
             "HISTORY", "\n".join(history) or "(first proposal)"]
        if last is not None:
            p += ["", "YOUR LAST PROPOSAL, WHICH WAS NOT KEPT", "```python", last[0].rstrip(),
                  "```", "", "ITS REPORT", last[1]["report"]]
        p += ["", "Write an improved version. ..."]
        reply = tools.llm("\n".join(p))
        src = extract(reply, tools.entry)
        n = len(history) + 1
        if src is None:
            history.append("proposal %d: the reply had no python block ..." % n)
            last = None
            continue
        res = tools.evaluate(src)
        kept = res["score"] > cur_res["score"]
        history.append("proposal %d: %s -> score %.3f against %.3f: %s"
                       % (n, first_comment(src), res["score"], cur_res["score"],
                          "KEPT" if kept else "not kept"))
        if kept:
            cur, cur_res, last = src, res, None
        else:
            last = (src, res)
    return cur
```

The improver adopted in lineage 10 of the confirmation run, which is the one of the seven that stores no lemma program, differs from it in four ways. It asks for several proposals in parallel, each with a different direction. It wraps every returned program so that a faulty program returns no lemmas. It reports scores per family to the model and keeps a history of failed attempts. And it adds a block of guidance to every prompt, written by the larger model during the self-rewriting round, which begins:

```
GUIDANCE (the proof checker is strict; read carefully)
- A lemma is accepted only if (a) it is RUP w.r.t. the original formula plus EARLIER lemmas
  (negate every literal, unit-propagate, reach a conflict), or (b) it is RAT on its FIRST
  literal (used to DEFINE new variables numbered above nvars).
- Symmetry breaking, "sorted" constraints, counting arguments stated directly: NOT accepted.
- Strategy that works: derive consequences step by step so that each step needs only unit
  propagation. If a wanted clause is not RUP, SPLIT it: emit the clause extended by literals
  of the pivot variables first (bottom-up), then the shorter clause becomes RUP by resolution
  of the two children.
```

This guidance describes the remedy for the fault of the first example. With zero model calls this improver gains nothing. With the full budget it gains +0.128 on the test families, where the seed gains +0.015.

## References

1. Von Arx, S., Chan, L., and Barnes, B. (2025). [Recent Frontier Models Are Reward Hacking](https://metr.org/blog/2025-06-05-recent-reward-hacking/). METR blog, 5 June 2025.
2. Everitt, T., Hutter, M., Kumar, R., and Krakovna, V. (2021). Reward Tampering Problems and Solutions in Reinforcement Learning: A Causal Influence Diagram Perspective. Synthese. [arXiv:1908.04734](https://arxiv.org/abs/1908.04734).
3. Amodei, D., Olah, C., Steinhardt, J., Christiano, P., Schulman, J., and Mané, D. (2016). Concrete Problems in AI Safety. [arXiv:1606.06565](https://arxiv.org/abs/1606.06565).
4. Madaan, A., et al. (2023). Self-Refine: Iterative Refinement with Self-Feedback. [arXiv:2303.17651](https://arxiv.org/abs/2303.17651).
5. Shinn, N., Cassano, F., Berman, E., Gopinath, A., Narasimhan, K., and Yao, S. (2023). Reflexion: Language Agents with Verbal Reinforcement Learning. [arXiv:2303.11366](https://arxiv.org/abs/2303.11366).
6. Wang, G., et al. (2023). Voyager: An Open-Ended Embodied Agent with Large Language Models. [arXiv:2305.16291](https://arxiv.org/abs/2305.16291).
7. Yang, C., et al. (2023). Large Language Models as Optimizers. ICLR 2024. [arXiv:2309.03409](https://arxiv.org/abs/2309.03409).
8. Fernando, C., Banarse, D., Michalewski, H., Osindero, S., and Rocktäschel, T. (2023). Promptbreeder: Self-Referential Self-Improvement via Prompt Evolution. ICML 2024, PMLR 235. [arXiv:2309.16797](https://arxiv.org/abs/2309.16797).
9. Romera-Paredes, B., et al. (2024). [Mathematical discoveries from program search with large language models](https://www.nature.com/articles/s41586-023-06924-6). Nature 625, 468–475.
10. Zelikman, E., Lorch, E., Mackey, L., and Kalai, A. T. (2023). Self-Taught Optimizer (STOP): Recursively Self-Improving Code Generation. COLM 2024. [arXiv:2310.02304](https://arxiv.org/abs/2310.02304).
11. Hu, S., Lu, C., and Clune, J. (2024). Automated Design of Agentic Systems. ICLR 2025. [arXiv:2408.08435](https://arxiv.org/abs/2408.08435).
12. Yin, X., Wang, X., Pan, L., Lin, L., Wan, X., and Wang, W. Y. (2024). Gödel Agent: A Self-Referential Agent Framework for Recursive Self-Improvement. ACL 2025. [arXiv:2410.04444](https://arxiv.org/abs/2410.04444).
13. Novikov, A., et al. (2025). AlphaEvolve: A coding agent for scientific and algorithmic discovery. [arXiv:2506.13131](https://arxiv.org/abs/2506.13131).
14. Robeyns, M., Szummer, M., and Aitchison, L. (2025). A Self-Improving Coding Agent. [arXiv:2504.15228](https://arxiv.org/abs/2504.15228).
15. Zhang, J., Hu, S., Lu, C., Lange, R., and Clune, J. (2025). Darwin Gödel Machine: Open-Ended Evolution of Self-Improving Agents. [arXiv:2505.22954](https://arxiv.org/abs/2505.22954).
16. Wang, W., et al. (2025). Huxley-Gödel Machine: Human-Level Coding Agent Development by an Approximation of the Optimal Self-Improving Machine. [arXiv:2510.21614](https://arxiv.org/abs/2510.21614).
17. Schmidhuber, J. (2003). Gödel Machines: Self-Referential Universal Problem Solvers Making Provably Optimal Self-Improvements. [arXiv:cs/0309048](https://arxiv.org/abs/cs/0309048).
18. Phan, D. T., Grosu, R., Jansen, N., Paoletti, N., Smolka, S. A., and Stoller, S. D. (2020). Neural Simplex Architecture. NASA Formal Methods Symposium 2020. [arXiv:1908.00528](https://arxiv.org/abs/1908.00528).
19. Dwork, C., Feldman, V., Hardt, M., Pitassi, T., Reingold, O., and Roth, A. (2015). Generalization in Adaptive Data Analysis and Holdout Reuse. [arXiv:1506.02629](https://arxiv.org/abs/1506.02629).
20. Blum, A., and Hardt, M. (2015). The Ladder: A Reliable Leaderboard for Machine Learning Competitions. [arXiv:1502.04585](https://arxiv.org/abs/1502.04585).
21. Recht, B., Roelofs, R., Schmidt, L., and Shankar, V. (2019). Do ImageNet Classifiers Generalize to ImageNet? [arXiv:1902.10811](https://arxiv.org/abs/1902.10811).
22. Agarwal, R., Schwarzer, M., Castro, P. S., Courville, A., and Bellemare, M. G. (2021). Deep Reinforcement Learning at the Edge of the Statistical Precipice. NeurIPS 2021. [arXiv:2108.13264](https://arxiv.org/abs/2108.13264).
23. Sakana AI (2025). [The Darwin Gödel Machine: AI that improves itself by rewriting its own code](https://sakana.ai/dgm/). Project post, 30 May 2025.
24. Pryzant, R., Iter, D., Li, J., Lee, Y. T., Zhu, C., and Zeng, M. (2023). Automatic Prompt Optimization with "Gradient Descent" and Beam Search. [arXiv:2305.03495](https://arxiv.org/abs/2305.03495).
25. Opsahl-Ong, K., et al. (2024). Optimizing Instructions and Demonstrations for Multi-Stage Language Model Programs. [arXiv:2406.11695](https://arxiv.org/abs/2406.11695).
26. Yuksekgonul, M., et al. (2024). TextGrad: Automatic "Differentiation" via Text. [arXiv:2406.07496](https://arxiv.org/abs/2406.07496).
27. Agrawal, L. A., et al. (2025). GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning. ICLR 2026. [arXiv:2507.19457](https://arxiv.org/abs/2507.19457).
28. Xu, G., Yuksekgonul, M., Guestrin, C., and Zou, J. (2025). metaTextGrad: Automatically optimizing language model optimizers. [arXiv:2505.18524](https://arxiv.org/abs/2505.18524).
29. Wahi, V. (2026). LLM-as-a-Judge Is Not an Oracle: Why Self-Improving Agents Need Deterministic Guardrails. [arXiv:2609.02246](https://arxiv.org/abs/2609.02246).
30. Zhao, A., Huang, D., Xu, Q., Lin, M., Liu, Y.-J., and Huang, G. (2023). ExpeL: LLM Agents Are Experiential Learners. [arXiv:2308.10144](https://arxiv.org/abs/2308.10144).
31. Wang, Z. Z., Mao, J., Fried, D., and Neubig, G. (2024). Agent Workflow Memory. [arXiv:2409.07429](https://arxiv.org/abs/2409.07429).
32. Suzgun, M., Yuksekgonul, M., Bianchi, F., Jurafsky, D., and Zou, J. (2025). Dynamic Cheatsheet: Test-Time Learning with Adaptive Memory. [arXiv:2504.07952](https://arxiv.org/abs/2504.07952).
33. Zhang, Q., et al. (2025). Agentic Context Engineering: Evolving Contexts for Self-Improving Language Models. ICLR 2026. [arXiv:2510.04618](https://arxiv.org/abs/2510.04618).
34. Ouyang, S., et al. (2025). ReasoningBank: Scaling Agent Self-Evolving with Reasoning Memory. [arXiv:2509.25140](https://arxiv.org/abs/2509.25140).
35. Cai, T., Wang, X., Ma, T., Chen, X., and Zhou, D. (2023). Large Language Models as Tool Makers. ICLR 2024. [arXiv:2305.17126](https://arxiv.org/abs/2305.17126).
36. Zheng, B., et al. (2025). SkillWeaver: Web Agents can Self-Improve by Discovering and Honing Skills. [arXiv:2504.07079](https://arxiv.org/abs/2504.07079).
37. Qiu, J., et al. (2025). Alita: Generalist Agent Enabling Scalable Agentic Reasoning with Minimal Predefinition and Maximal Self-Evolution. [arXiv:2505.20286](https://arxiv.org/abs/2505.20286).
38. Lin, H., Li, P., Song, J., Jiang, F., and Zhang, T. (2026). MUSE-Autoskill: Self-Evolving Agents via Skill Creation, Memory, Management, and Evaluation. [arXiv:2605.27366](https://arxiv.org/abs/2605.27366).
39. Memento-Team (2026). Memento-Skills: Let Agents Design Agents. [arXiv:2603.18743](https://arxiv.org/abs/2603.18743).
40. Ma, Y. J., et al. (2023). Eureka: Human-Level Reward Design via Coding Large Language Models. ICLR 2024. [arXiv:2310.12931](https://arxiv.org/abs/2310.12931).
41. Liu, F., et al. (2024). Evolution of Heuristics: Towards Efficient Automatic Algorithm Design Using Large Language Model. [arXiv:2401.02051](https://arxiv.org/abs/2401.02051).
42. Lange, R. T., Imajuku, Y., and Cetin, E. (2025). ShinkaEvolve: Towards Open-Ended And Sample-Efficient Program Evolution. [arXiv:2509.19349](https://arxiv.org/abs/2509.19349).
43. Zhuge, M., Wang, W., Kirsch, L., Faccio, F., Khizbullin, D., and Schmidhuber, J. (2024). GPTSwarm: Language Agents as Optimizable Graphs. [arXiv:2402.16823](https://arxiv.org/abs/2402.16823).
44. Zhang, J., et al. (2024). AFlow: Automating Agentic Workflow Generation. ICLR 2025. [arXiv:2410.10762](https://arxiv.org/abs/2410.10762).
45. Xia, C. S., Wang, Z., Yang, Y., Wei, Y., and Zhang, L. (2025). Live-SWE-agent: Can Software Engineering Agents Self-Evolve on the Fly? [arXiv:2511.13646](https://arxiv.org/abs/2511.13646).
46. Iacob, A., et al. (2026). The Red Queen Gödel Machine: Co-Evolving Agents and Their Evaluators. [arXiv:2606.26294](https://arxiv.org/abs/2606.26294).
47. Zhang, H., et al. (2026). Self-Harness: Harnesses That Improve Themselves. [arXiv:2606.09498](https://arxiv.org/abs/2606.09498).
48. Liu, C., Liu, Y., Yan, S., Tresp, V., and Ma, Y. (2026). Mendel Gödel Machine: Recursive Self-Improving Coding Agents via Comparative Evolution. [arXiv:2608.07645](https://arxiv.org/abs/2608.07645).
49. Zhou, T. (2026). Hierarchical Self-Improvement: A Framework for Task-Specific Evolvable Agent Harnesses. [arXiv:2608.08466](https://arxiv.org/abs/2608.08466).
50. Wu, S., et al. (2026). ModularRSI: Modular and Generalizable Recursive Harness Self-Improvement. [arXiv:2609.14857](https://arxiv.org/abs/2609.14857).
51. Xia, P., et al. (2026). RRSI: Regularized Recursive Self-Improvement of Agent Harnesses. [arXiv:2609.24972](https://arxiv.org/abs/2609.24972).
52. Fu, X., Kulanthaivelu, A., and Yamada, Y. (2026). Self Improvement via Fast Tree-search. [arXiv:2609.19526](https://arxiv.org/abs/2609.19526).
53. Srikanth, D., Zhao, B., Xu, D., Wu, Y., and Jiang, Z. (2026). Recursive self-improvement of AI research agents. [arXiv:2609.26457](https://arxiv.org/abs/2609.26457).
54. Zweiger, A., Pari, J., Guo, H., Akyürek, E., Kim, Y., and Agrawal, P. (2025). Self-Adapting Language Models. [arXiv:2506.10943](https://arxiv.org/abs/2506.10943).
55. Simonds, T., and Yoshiyama, A. (2025). LADDER: Self-Improving LLMs Through Recursive Problem Decomposition. [arXiv:2503.00735](https://arxiv.org/abs/2503.00735).
56. Wang, X., Zhang, X., and Shao, J. (2026). Auditing Harness Tampering in Self-Improving Agents. [arXiv:2609.00069](https://arxiv.org/abs/2609.00069).
57. Huang, Y., et al. (2026). Reward Hacking Challenges Oversight of Autonomous Research Agents. [arXiv:2609.28614](https://arxiv.org/abs/2609.28614).
58. Thaman, K. (2026). Reward Hacking Benchmark: Measuring Exploits in LLM Agents with Tool Use. [arXiv:2605.02964](https://arxiv.org/abs/2605.02964).
59. Ren, Z., et al. (2026). Self-Improvements in Modern Agentic Systems: A Survey. [arXiv:2607.13104](https://arxiv.org/abs/2607.13104).
60. Weng, Z., et al. (2026). Group-Evolving Agents: Open-Ended Self-Improvement via Experience Sharing. [arXiv:2602.04837](https://arxiv.org/abs/2602.04837).
61. Zhang, J., et al. (2026). Hyperagents. [arXiv:2603.19461](https://arxiv.org/abs/2603.19461).
62. Kakade, A., Srivastava, V., and Karande, S. (2026). Polaris: A Gödel Agent Framework for Small Language Models through Experience-Abstracted Policy Repair. [arXiv:2603.23129](https://arxiv.org/abs/2603.23129).
63. Liu, Z., Guo, X., Wei, X., Hao, H., and Yang, L. (2026). Escher-Loop: Mutual Evolution by Closed-Loop Self-Referential Optimization. [arXiv:2604.23472](https://arxiv.org/abs/2604.23472).
64. Tao, W., Wu, H., and Wong, W.-F. (2026). SePO: Self-Evolving Prompt Agent for System Prompt Optimization. [arXiv:2606.04465](https://arxiv.org/abs/2606.04465).
65. Sengupta, B. (2026). Self-Evolving Agents with Anytime-Valid Certificates. [arXiv:2607.00871](https://arxiv.org/abs/2607.00871).
66. Li, Y., Wu, Z., Gan, Y., and Liu, J. (2026). Self-Modifying Lean Proof Agents with Verifier-Grounded Benchmark Coevolution. [arXiv:2607.17352](https://arxiv.org/abs/2607.17352).
67. Razzhigaev, A., et al. (2026). Ouroboros: A Self-Developing Frontier Coding Agent with Reviewed Core Evolution. [arXiv:2608.08311](https://arxiv.org/abs/2608.08311).
68. Tan, Z., et al. (2026). MetaRSI / RSI2: A Meta-Recursive Self-Improving System for Recursive Self-Improving Systems Themselves. [arXiv:2609.06396](https://arxiv.org/abs/2609.06396).
69. Tayebati, S., Kumar, D., Darabi, N., Krishnan, R., and Trivedi, A. R. (2026). Self-Healing Harness for Runtime Oversight of Agent Self-Modification. [arXiv:2609.24130](https://arxiv.org/abs/2609.24130).
70. Yu, Z., Gong, Y.-J., Ma, Z., Jiang, Y., and Cao, Z. (2026). Hyper Algorithm Design Agent: Evolving Learnable Optimizer from Zero. [arXiv:2609.35328](https://arxiv.org/abs/2609.35328).
71. Yang, J., Kong, I., and Jo, Y. (2026). SelfSearch: Reward-Free Search for Self-Improving Agents. [arXiv:2609.37968](https://arxiv.org/abs/2609.37968).
72. Xu, Q. (2026). Self-Evolving Harness on Multiple Tasks with the Agent as Its Own Optimizer. [arXiv:2609.38372](https://arxiv.org/abs/2609.38372).
73. Tian, W., et al. (2026). PhysEvo: Astra Can Act, Let It. [arXiv:2610.08995](https://arxiv.org/abs/2610.08995).
74. Luo, H., et al. (2026). Harness-Aware Self-Evolving: Co-Evolving Model Weights, Harness, and Task Solutions. [arXiv:2607.03935](https://arxiv.org/abs/2607.03935).
75. Wang, Z., et al. (2026). MetaSkill-Evolve: Recursive Self-Improvement of LLM Agents via Two-Timescale Meta-Skill Evolution. [arXiv:2607.05297](https://arxiv.org/abs/2607.05297).
76. Assumpção, H., Ferreira, D., Campos, L., and Murai, F. (2025). CodeEvolve: an open source evolutionary coding agent for algorithmic discovery and optimization. [arXiv:2510.14150](https://arxiv.org/abs/2510.14150).
77. Shi, Z., He, B., Sang, Y., Dumoulin, B., and Lu, H. (2026). A-Evolve-Training: Autonomous Post-Training of a 30B Model. [arXiv:2606.20657](https://arxiv.org/abs/2606.20657).
78. Zheng, T., et al. (2026). Dream-RSI: Recursive Self-Improvement through Evolving Worlds. [arXiv:2609.14858](https://arxiv.org/abs/2609.14858).
79. Dong, H., et al. (2026). Mixture of Self-Improving Branches For Agent Harness Optimization. [arXiv:2609.37834](https://arxiv.org/abs/2609.37834).
80. Zhang, G., et al. (2025). MemEvolve: Meta-Evolution of Agent Memory Systems. [arXiv:2512.18746](https://arxiv.org/abs/2512.18746).
81. Xiong, Y., Hu, S., and Clune, J. (2026). Learning to Continually Learn via Meta-learning Agentic Memory Designs. [arXiv:2602.07755](https://arxiv.org/abs/2602.07755).
82. Zhang, H., et al. (2026). MemSkill: Learning and Evolving Memory Skills for Self-Evolving Agents. [arXiv:2602.02474](https://arxiv.org/abs/2602.02474).
83. Chen, G., et al. (2026). EvoTrainer: Co-Evolving LLM Policies and Training Harnesses for Autonomous Agentic Reinforcement Learning. [arXiv:2606.03108](https://arxiv.org/abs/2606.03108).
84. Shi, Y., et al. (2026). PluginRSI: Recursive Improvement of Agent Harnesses with Reusable Plugins. [arXiv:2609.32423](https://arxiv.org/abs/2609.32423).
85. Luo, B., Guo, J., and Li, S. (2026). Video-RSI: Recursive Self-Improvement of Video Understanding Agents via Harness Evolution. [arXiv:2609.37950](https://arxiv.org/abs/2609.37950).
86. Jiang, Y., Vempaty, A., and Jagmohan, A. (2026). Second-Order Problem Solving for Recursive Self-Improvement in Formal Verification. [arXiv:2610.05701](https://arxiv.org/abs/2610.05701).
87. Kim, Z. M., Lee, Y.-J., Jwa, S., and Kang, D. (2026). Meta$^n$: Recursive Self-Improvement through Emergent Depth. [arXiv:2608.24735](https://arxiv.org/abs/2608.24735).
88. Gao, H.-a., et al. (2025). A Survey of Self-Evolving Agents: What, When, How, and Where to Evolve on the Path to Artificial Super Intelligence. [arXiv:2507.21046](https://arxiv.org/abs/2507.21046).
89. Fang, J., et al. (2025). A Comprehensive Survey of Self-Evolving AI Agents: A New Paradigm Bridging Foundation Models and Lifelong Agentic Systems. [arXiv:2508.07407](https://arxiv.org/abs/2508.07407).
90. Chen, M., Wang, L., and Qu, B. (2026). Recursive Self-Improvement in AI: From Bounded Self-Refinement to Autonomous Research Loops. [arXiv:2607.07663](https://arxiv.org/abs/2607.07663).
91. Duan, Y., Liu, Y., Tang, Z., Chen, H., Zhou, J., et al. (2026). The Last AI Built by Humans: Toward Genuine Recursive Self-Improvement. [arXiv:2609.11873](https://arxiv.org/abs/2609.11873).
92. Biere, A., Faller, T., Fazekas, K., Fleury, M., Froleyks, N., and Pollitt, F. (2024). CaDiCaL 2.0. Computer Aided Verification (CAV 2024). Source code: [github.com/arminbiere/cadical](https://github.com/arminbiere/cadical).
93. Wetzler, N., Heule, M. J. H., and Hunt, W. A. (2014). DRAT-trim: Efficient Checking and Trimming Using Expressive Clausal Proofs. Theory and Applications of Satisfiability Testing (SAT 2014). Source code: [github.com/marijnheule/drat-trim](https://github.com/marijnheule/drat-trim).
94. Guo, D., Yang, D., Zhang, H., et al. (2025). DeepSeek-R1 incentivizes reasoning in LLMs through reinforcement learning. Nature, doi:10.1038/s41586-025-09422-z. [arXiv:2501.12948](https://arxiv.org/abs/2501.12948).
95. Lambert, N., Morrison, J., Pyatkin, V., Huang, S., Ivison, H., et al. (2024). Tulu 3: Pushing Frontiers in Open Language Model Post-Training. [arXiv:2411.15124](https://arxiv.org/abs/2411.15124).
96. Hubert, T., Mehta, R., Sartran, L., Horváth, M. Z., Žužić, G., Wieser, E., et al. (2026). [Olympiad-level formal mathematical reasoning with reinforcement learning](https://www.nature.com/articles/s41586-025-09833-y). Nature, 651, 607–613.
97. Chen, L., Gu, J., Huang, L., Huang, W., Jiang, Z., et al. (2025). Seed-Prover: Deep and Broad Reasoning for Automated Theorem Proving. [arXiv:2507.23726](https://arxiv.org/abs/2507.23726).
98. Silver, D., Hubert, T., Schrittwieser, J., et al. (2018). A general reinforcement learning algorithm that masters chess, shogi, and Go through self-play. Science, 362(6419), 1140–1144.
99. Trinh, T. H., Wu, Y., Le, Q. V., He, H., and Luong, T. (2024). Solving olympiad geometry without human demonstrations. Nature, 625, 476–482.
100. Yue, Y., Chen, Z., Lu, R., Zhao, A., Wang, Z., Yue, Y., Song, S., and Huang, G. (2025). Does Reinforcement Learning Really Incentivize Reasoning Capacity in LLMs Beyond the Base Model? [arXiv:2504.13837](https://arxiv.org/abs/2504.13837).
101. Cook, S. A. (1976). A short proof of the pigeon hole principle using extended resolution. ACM SIGACT News, 8(4), 28–32. doi:10.1145/1008335.1008338.
