#!/usr/bin/env python3
"""Add the 16 newly coded RSI systems to final.json: compare first pass (recs_d) with the blind second pass (pass2/sr_batch*.json),
apply logged reconciliations, assign every record to a group (rsi / partial / comp), write final_v3.json."""
import json, glob, copy
import recs_d
OLD = json.load(open('final.json'))
P1 = {r['id']: r for r in recs_d.R}
P2 = {}
for f in sorted(glob.glob('../pass2/sr_batch*.json')):
    for r in json.load(open(f)):
        if r['id'] in P1 and str(r.get('proposer_modified')) not in ('None', 'NOT CODED', 'null'): P2[r['id']] = r
assert set(P1) == set(P2) and len(P1) == 16
def n1(r): return dict(proposer=r['proposer'], sandbox=r['sandbox'], iso=r['iso'], tamper=r['tamper'], heldout=r['heldout'], rep='Yes' if r['rep'] else 'No', capacity=r['capacity'], cost=r['cost'])
def n2(r):
    runs = str(r['independent_runs'])
    return dict(proposer=r['proposer_modified'], sandbox=r['sandbox'], iso=r['evaluator_isolation'], tamper='Yes' if r['tampering_reported'] == 'Yes' else 'No', heldout=r['heldout'],
                rep='No' if runs in ('Not reported', '1') else 'Yes', capacity=r['capacity_test'], cost=r['total_cost_reported'])
CELLS = ['proposer', 'sandbox', 'iso', 'tamper', 'heldout', 'rep', 'capacity', 'cost']
agree = {k: (sum(n1(P1[i])[k] == n2(P2[i])[k] for i in P1), 16) for k in CELLS}
agree['all'] = (sum(a for a, _ in agree.values()), 16 * 8)
agree['proposer_modified_any'] = (sum((n1(P1[i])['proposer'] != 'No') == (n2(P2[i])['proposer'] != 'No') for i in P1), 16)
agree['proposer_full_vs_part'] = sum(1 for i in P1 if {n1(P1[i])['proposer'], n2(P2[i])['proposer']} == {'Yes', 'Partly'})

# reconciliation: every override checked against the exact passage (quotes verified by string match in the extracted text)
OVR = {
 '2602.04837': dict(heldout='Partial', why='staged evaluation follows the DGM protocol: the search subsets come from the benchmark that gives the headline number'),
 '2603.23129': dict(cost='Yes', why='"rather than our standard 10-hour evolution window" on two RTX 6000 Ada GPUs (p. 13)'),
 '2604.23472': dict(iso='Partial', heldout='No', why='"the provided static task evaluation function" (p. 3); the three optimization tasks are both search and report targets'),
 '2606.04465': dict(runs='5', rep=True, capacity='Direct', why='"All reported results are averaged over 5 independent runs with different random seeds" (p. 7); the w/o Self-Improvement arm "skips pre-training entirely, so the prompt agent uses its hand-written seed during fine-tuning" (p. 8), i.e. evolved against seed prompt agent as optimizer'),
 '2607.00871': dict(heldout='Online', capacity='None', why='each instance is solved once in a stream; the harness self-edit controller ran but "its confidence-sequence gate accepted zero edits" (p. 18), so no arm isolates self-modification'),
 '2608.08311': dict(sandbox='No', iso='Partial', heldout='Partial', why='"Complete filesystem isolation still requires a stronger sandbox than path conventions alone" (p. 7); "All runs use the official verifiers" (p. 5) with evolution frozen during benchmark campaigns; benchmark audits feed harness changes'),
 '2609.24130': dict(capacity='None', why='Baseline against Harness is the main comparison, not an ablation of the self-modification step'),
 '2609.35328': dict(heldout='Partial', why='during evolution candidates are scored by "testing the trained policy on test set" (p. 6); separate out-of-distribution suites are also reported'),
 '2609.38372': dict(iso='Full', why='acceptance check requires that "the edits touch only the harness itself" (p. 6), in addition to tests placed after the agent finishes'),
 '2607.03935': dict(iso='Full', heldout='Partial', why='"the real-world evaluator is not editable and is not part of the modifiable harness" (p. 2); only the text-classification experiment has an untouched test set'),
 '2607.05297': dict(iso='Partial', why='"a held-out test partition that the loop never observes" (p. 6)'),
}
EXTRA_Q = {
 '2603.23129': [['cost', 13, 'rather than our standard 10-hour evolution window']],
 '2604.23472': [['iso', 3, 'objectively and easily measured using the provided static task evaluation function']],
 '2606.04465': [['runs', 7, 'All reported results are averaged over 5 independent runs with different random seeds'], ['capacity', 8, 'skips pre-training entirely, so the prompt agent uses its hand-written seed during fine-tuning']],
 '2607.00871': [['capacity', 18, 'its confidence-sequence gate accepted zero edits']],
 '2608.08311': [['sandbox', 7, 'Complete filesystem isolation still requires a stronger sandbox than path conventions alone'], ['iso', 5, 'All runs use the official verifiers']],
 '2609.38372': [['iso', 6, 'the edits touch only the harness itself']],
 '2607.03935': [['iso', 2, 'the real-world evaluator is not editable and is not part of the modifiable harness']],
 '2607.05297': [['iso', 6, 'a held-out test partition that the loop never observes']],
}
DROP_Q = {('2608.08311', 'sandbox', 'Acting children write in isolated worktrees or admitted external workspaces and cannot commit the live system repository')}
NEW = []
for i, r in P1.items():
    r = copy.deepcopy(r); o = OVR.get(i, {})
    r['reconciled'] = {k: v for k, v in o.items() if k != 'why'}; r['reconcile_note'] = o.get('why', '')
    for k, v in o.items():
        if k != 'why': r[k] = v
    r['q'] = [q for q in r['q'] if (i, q[0], q[2]) not in DROP_Q] + EXTRA_Q.get(i, [])
    r['new'] = True; r['batch'] = 3; NEW.append(r)
NOTE_ADD = {'2607.00871': ' In the reported run the gate accepted zero harness edits.', '2603.23129': ' Cost is given as a 10-hour evolution window on two GPUs.'}
for r in NEW: r['note'] = r['note'] + NOTE_ADD.get(r['id'], '')

RSI_OLD = {'2310.02304', '2410.04444', '2504.15228', '2505.22954', '2510.21614', '2511.13646', '2606.09498', '2606.26294', '2608.07645', '2609.19526', '2609.26457', '2609.14857'}
PARTIAL_OLD = {'2309.16797', '2505.18524', '2506.13131', '2509.19349', '2608.08466'}
R = []
for r in OLD['records']:
    r = copy.deepcopy(r); r['grp'] = 'rsi' if r['id'] in RSI_OLD else 'partial' if r['id'] in PARTIAL_OLD else 'comp'; r['batch'] = 2 if r.get('new') else 1; R.append(r)
for r in NEW: r['grp'] = 'rsi'; R.append(r)
assert len(R) == 61 and sum(r['grp'] == 'rsi' for r in R) == 28 and sum(r['grp'] == 'partial' for r in R) == 5
a_old = OLD['agreement']
comb = {k: (a_old[k][0] + agree[k][0], a_old[k][1] + agree[k][1]) for k in CELLS + ['all']}
changed3 = sum(1 for o in OVR.values() for k in o if k in CELLS)
json.dump(dict(records=R, agreement_b2=a_old, agreement_b3=agree, agreement=comb, overrides_b2=OLD['overrides'], overrides_b3=OVR, changed_b3=changed3), open('final_v3.json', 'w'), indent=1, ensure_ascii=False)
print('records', len(R), 'agree b3', agree, 'combined', comb['all'], 'changed b3', changed3, 'quotes', sum(len(r.get('q', [])) for r in R))
import collections
for g in ('rsi', 'partial', 'comp'):
    S = [r for r in R if r['grp'] == g]
    print(g, len(S), {k: dict(collections.Counter(str(r[k]) for r in S)) for k in ['iso', 'sandbox', 'tamper', 'heldout', 'rep', 'capacity', 'cost', 'proposer']})
    print('   years', dict(collections.Counter(r['year'] for r in S)), 'weights', sum(bool(r.get('weights')) for r in S))
