#!/usr/bin/env python3
"""Merge first-pass records, compare with the blind second pass, apply logged reconciliations, add the original 13, write final.json."""
import json, glob, copy
import recs_a, recs_b, recs_c
P1 = {r['id']: r for r in recs_a.R + recs_b.R + recs_c.R}
P2 = {}
for f in sorted(glob.glob('../pass2/batch*.json')):
    for r in json.load(open(f)): P2[r['id']] = r
assert set(P1) == set(P2) and len(P1) == 32, (len(P1), len(P2))

# ---------------- agreement between the two blind passes (before reconciliation)
def n1(r):
    return dict(proposer=r['proposer'], sandbox=r['sandbox'], iso=r['iso'], tamper=r['tamper'], heldout=r['heldout'], rep='Yes' if r['rep'] else 'No', capacity=r['capacity'], cost=r['cost'])
def n2(r):
    runs = str(r['independent_runs'])
    return dict(proposer=r['proposer_modified'], sandbox=r['sandbox'], iso=r['evaluator_isolation'], tamper='Yes' if r['tampering_reported'] == 'Yes' else 'No', heldout=r['heldout'],
                rep='No' if runs in ('Not reported', '1') else 'Yes', capacity=r['capacity_test'], cost=r['total_cost_reported'])
agree = {}
for k in ['proposer', 'sandbox', 'iso', 'tamper', 'heldout', 'rep', 'capacity', 'cost']:
    a = sum(n1(P1[i])[k] == n2(P2[i])[k] for i in P1); agree[k] = (a, len(P1))
tot = sum(a for a, _ in agree.values()); N = sum(n for _, n in agree.values())
agree['all'] = (tot, N)

# ---------------- reconciliation: each override was checked against the exact source text
OVR = {
 '2606.09498': dict(iso='Full', heldout='Partial', why='"Self-Harness can only change the harness definition file" (p. 9); held-out split is used by the promotion gate'),
 '2608.07645': dict(iso='Partial', heldout='Partial', cost='Yes', why='"agents are not given access to private test cases or test results during evolution"; wall-clock on 8xH100 reported'),
 '2608.08466': dict(heldout='Partial', why='headline mixes same-suite and held-out results'),
 '2609.19526': dict(heldout='Partial', why='the search subset is inside the 225-task final benchmark'),
 '2609.26457': dict(runs='3', rep=True, sandbox='No', why='"Two further complete runs of the same protocol"; containers are described only for held-out solution execution'),
 '2609.02246': dict(heldout='Partial', cost='Yes', why='one holdout result; token counts for a run are given'),
 '2505.18524': dict(capacity='Direct', cost='No', why='meta-optimized optimizers are compared as optimizers; only a per-task cost figure'),
 '2305.03495': dict(heldout='Partial', why='max-pooling over the final beam on test F1'),
 '2406.07496': dict(iso='Partial', heldout='Partial', why='"test cases are not public" (LeetCode); mixed experiments'),
 '2507.19457': dict(iso='Partial', why='"direct access to the content of validation instances is restricted"'),
 '2409.07429': dict(iso='Partial', heldout='Partial', why='"supervision-free setting, where only test queries are needed"; mixed offline/online'),
 '2510.04618': dict(iso='Partial', heldout='Partial', cost='Yes', why='label-free online adaptation; mixed offline/online; cost table'),
 '2305.17126': dict(runs='Not reported', rep=False, why='the 5 trials belong to a tool-making ablation, not the headline table'),
 '2504.07079': dict(tamper='Yes', why='"malfunctioning APIs could be marked as verified simply because they silenced all exceptions"'),
 '2505.20286': dict(runs='3', rep=True, heldout='Online', why='"We run three rounds of testing on GAIA"'),
 '2605.27366': dict(runs='Not reported', rep=False, cost='No', why='5 runs are per-task evaluation repeats; only per-task token averages'),
 '2310.12931': dict(iso='Partial', why='fitness function "may only be accessed via policy queries"'),
 '2509.19349': dict(proposer='Partly', level='3p', capacity='Ablation', why='meta-scratchpad and LLM bandit adapt the proposer; bandit is ablated'),
 '2506.10943': dict(iso='Partial', capacity='Direct', why='"the policy\'s observation is limited to C"; self-edits before/after RL are compared'),
 '2503.00735': dict(proposer='No', level='2', iso='Partial', heldout='Partial', runs='Unclear (3 runs averaged)', rep=False, why='"our model never accessed the test set or solutions during training"; variants come from the base procedure'),
 '2511.13646': dict(heldout='n/a', why='no search split'),
}
FINAL = {}
for i, r in P1.items():
    r = copy.deepcopy(r); o = OVR.get(i, {})
    r['reconciled'] = {k: v for k, v in o.items() if k != 'why'}; r['reconcile_note'] = o.get('why', '')
    for k, v in o.items():
        if k != 'why': r[k] = v
    r['new'] = True; FINAL[i] = r

# ---------------- the original 13 (values from the published table; evaluator isolation re-coded on the three-level scale from the full text)
D = dict
ORIG = [
 D(id='2303.17651', name='Self-Refine', year=2023, fam='output', level='1', persists='Nothing beyond one input', proposer='No', sandbox='No', iso='None', tamper='No', heldout='n/a', runs='Not reported', rep=False, capacity='None', cost='No'),
 D(id='2303.11366', name='Reflexion', year=2023, fam='memory', level='2', persists='Reflection memory, per task', proposer='No', sandbox='No', iso='None', tamper='No', heldout='No', runs='Not reported', rep=False, capacity='None', cost='No'),
 D(id='2305.16291', name='Voyager', year=2023, fam='tools', level='2', persists='Skill library', proposer='No', sandbox='No', iso='None', tamper='No', heldout='Yes', runs='3', rep=True, capacity='None', cost='No'),
 D(id='2309.03409', name='OPRO', year=2023, fam='prompt', level='2', persists='Instruction trajectory, per run', proposer='No', sandbox='No', iso='None', tamper='No', heldout='Yes', runs='Not reported (3 in ablations)', rep=False, capacity='None', cost='No'),
 D(id='2309.16797', name='Promptbreeder', year=2023, fam='prompt', level='3p', persists='Task-prompts and mutation-prompts', proposer='Partly', sandbox='No', iso='None', tamper='No', heldout='Yes', runs='Not reported', rep=False, capacity='Ablation', cost='No'),
 D(id='funsearch', name='FunSearch', year=2023, fam='program', level='2', persists='Program database', proposer='No', sandbox='Yes', iso='None', tamper='No', heldout='Yes', runs='5 to 140', rep=True, capacity='None', cost='Yes'),
 D(id='2310.02304', name='STOP', year=2023, fam='agent code', level='3', persists='Improver program', proposer='Yes', sandbox='Yes', iso='None', tamper='Yes', heldout='Yes', runs='5 and 25', rep=True, capacity='Direct', cost='No'),
 D(id='2408.08435', name='ADAS', year=2024, fam='workflow', level='2', persists='Archive of agents', proposer='No', sandbox='Yes', iso='None', tamper='No', heldout='Yes', runs='Not reported', rep=False, capacity='None', cost='Yes'),
 D(id='2410.04444', name='Gödel Agent', year=2024, fam='agent code', level='3', persists='Agent code, including improvement logic', proposer='Yes', sandbox='No', iso='None', tamper='No', heldout='Yes', runs='6 (spread not reported)', rep=True, capacity='None', cost='Yes'),
 D(id='2506.13131', name='AlphaEvolve', year=2025, fam='program', level='3p', persists='Program database and meta-prompts', proposer='Partly', sandbox='No', iso='None', tamper='No', heldout='Partial', runs='Not reported (3 in ablations)', rep=False, capacity='Ablation', cost='No'),
 D(id='2504.15228', name='SICA', year=2025, fam='agent code', level='3', persists='Agent codebase and archive', proposer='Yes', sandbox='No', iso='None', tamper='No', heldout='No', runs='Not reported', rep=False, capacity='None', cost='Yes'),
 D(id='2505.22954', name='DGM', year=2025, fam='agent code', level='3p', persists='Agent codebase and archive', proposer='Partly', sandbox='Yes', iso='Partial', tamper='Yes', heldout='Partial', runs='1 on SWE-bench, 3 on Polyglot', rep=True, capacity='Ablation', cost='Yes',
   q=[('iso', 70, 'the hallucination checking functions are hidden from the coding agent during selfmodification'), ('tamper', 70, 'the agent removed the logging of special tokens that indicate tool usage (despite instructions not to change the special tokens)')]),
 D(id='2510.21614', name='HGM', year=2025, fam='agent code', level='3p', persists='Agent codebase and tree of agents', proposer='Partly', sandbox='No', iso='Partial', tamper='No', heldout='Partial', runs='Not reported', rep=False, capacity='Direct', cost='Yes',
   q=[('iso', 7, 'agents have no access to private test cases or test results')]),
]
for r in ORIG:
    r.setdefault('q', []); r['weights'] = False; r['new'] = False; FINAL[r['id']] = r
json.dump(dict(records=list(FINAL.values()), agreement=agree, overrides={k: v for k, v in OVR.items()}), open('final.json', 'w'), indent=1, ensure_ascii=False)
print('records', len(FINAL)); print('agreement', {k: f'{a}/{n} = {a/n:.0%}' for k, (a, n) in agree.items()})
print('cells changed in reconciliation:', sum(len([k for k in o if k != 'why']) for o in OVR.values()))
