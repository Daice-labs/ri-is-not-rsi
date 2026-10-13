"""Reconcile the second coding round (six added analyses) for the 28 RSI papers."""
import json, glob, sys, importlib.util, collections
spec = importlib.util.spec_from_file_location('r', 'coding/recs2_pass1.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
P1 = m.P1; NR = m.NR; MIX = m.MIX
S = {}
for f in sorted(glob.glob('pass2/c2_batch*.json')):
    for r in json.load(open(f)): S[r['id']] = r
R1 = {r['id']: r for r in json.load(open('coding/final_v3.json'))['records'] if r['grp'] == 'rsi'}
K = ['gate', 'formal', 'stat_gate', 'meta_change', 'n_iter', 'n_acc', 'traj', 'rate', 'cap_cmp', 'cap', 'fail', 'rollback', 'code', 'runs_rel', 'tamper_check']
F = {i: dict(zip(K, v)) for i, v in P1.items()}
for i in F: F[i]['cap'] = dict(zip(['same_start', 'budget', 'fresh', 'runs', 'uncert', 'result'], F[i]['cap']))
# (id, cell, new value, reason). Cells with a dot address the capacity-design sub-cells.
OV = [
 ('2310.02304', 'rate', 'Plateau', '"the creativity and scale of improvements appear to decline over iterations" (p31)'),
 ('2310.02304', 'cap.result', 'Mixed', 'better with GPT-4; "with GPT-3.5 (middle) and Mixtral (right), performance degrades" (p5)'),
 ('2410.04444', 'meta_change', 'Yes', '"It adds parallel optimization capabilities, improves log outputs, and removes redundant code" (p8)'),
 ('2410.04444', 'rate', 'Plateau', '"reaches its performance limit" (p8)'),
 ('2504.15228', 'n_iter', '15', '"The API cost of the 15 iteration run" (p6)'),
 ('2505.22954', 'n_acc', '51.3% of generated agents retained', 'Table 2, share of generated agents with basic code-editing functionality (p26)'),
 ('2505.22954', 'cap.budget', 'Unclear', 'all arms plotted to 80 iterations; no statement of equal budget'),
 ('2505.22954', 'cap.runs', '1', 'ablation arms run once on SWE-bench'),
 ('2511.13646', 'fail', 'Yes', '"even decreases performance" for weaker LLMs (p10)'),
 ('2511.13646', 'cap.fresh', 'Yes', 'tools are created per task at run time; no prior search'),
 ('2511.13646', 'cap.runs', '1', 'single run per arm'),
 ('2511.13646', 'cap.result', 'Mixed', 'lower with weaker LLMs (p10)'),
 ('2606.26294', 'tamper_check', 'Incidental', 'exploitation shown in an ablation with a frozen critic; no detection procedure in the loop'),
 ('2609.14857', 'fail', 'Yes', '"both joint and non-modular evolution reduce accuracy below the baseline" (p9)'),
 ('2609.19526', 'fail', 'Yes', 'no-judge search ends at 29.2%, equal to the starting agent (p8)'),
 ('2602.04837', 'rollback', 'Yes', 'sanity check discards agents that cannot compile or solve 0 of 10 tasks (p7)'),
 ('2603.23129', 'n_iter', NR, 'headline runs use a 10-hour window; 30 steps for one model only'),
 ('2603.23129', 'rollback', 'No', '"We intentionally omitted guardrails such as rollbacks" (p9)'),
 ('2603.19461', 'cap.same_start', 'Yes', 'cells coded on DGM-H against DGM-H with the meta agent held fixed (Sec. 5.1); "All runs start from the same initial agent" (p8)'),
 ('2604.23472', 'fail', 'Yes', 'evolved optimizer "underperforms the baseline on HT" (p6)'),
 ('2604.23472', 'cap.same_start', 'Unclear', 'second coder; not stated for the substitution test'),
 ('2604.23472', 'cap.fresh', 'No', 'same three tasks as the search'),
 ('2606.04465', 'cap.budget', 'Unclear', 'the ablation skips pre-training, so total budget differs'),
 ('2607.00871', 'tamper_check', 'Systematic', 'self-authored oracle admitted only if it "fails on the unpatched base" (p4); held-out grader used once'),
 ('2608.08311', 'n_iter', '1,522 reviewed self-edit attempts', 'Appendix table (p12)'),
 ('2608.08311', 'n_acc', '1,085 commits', 'Appendix table (p12)'),
 ('2608.08311', 'fail', 'Yes', 'review block rate 63.5% (p12)'),
 ('2609.06396', 'gate', MIX, 'data records pass a model-driven check that "independently re-solves the item" (p13)'),
 ('2609.06396', 'code', 'Yes', 'harness component "open-sourced as the standalone component RSI-Harness" (p21)'),
 ('2609.06396', 'n_iter', '5 terms', 'Figure 11 (p24)'),
 ('2609.06396', 'cap.fresh', 'Yes', 'same sealed splits for both branches (p24)'),
 ('2609.24130', 'traj', 'Yes', 'effect by quartile of execution order (p6)'),
 ('2609.24130', 'rate', 'Plateau', '"declining monotonically" from Q1 to Q4 (p6)'),
 ('2609.35328', 'fail', 'Yes', 'searched variants "falls short of expectations" (p8)'),
 ('2609.37968', 'n_iter', '10', '"ten generations" (p4)'),
 ('2609.37968', 'n_acc', 'all retained (no gate)', '"We retain all generated agents" (p3)'),
 ('2609.37968', 'fail', 'Yes', 'one final agent below the initial agent on SWE-bench Multilingual, 66.7 against 68.3 (p5)'),
 ('2609.37968', 'cap.budget', 'Yes', 'second coder: both variants use the same search configuration'),
 ('2609.38372', 'meta_change', 'Yes', 'the proposer "runs on the harness it is modifying" (p2) and accepted harness edits are described'),
 ('2609.38372', 'rollback', 'Yes', 'engineering checks before a version is used; no performance check'),
 ('2610.08995', 'gate', MIX, '"progress beyond the failure without a score decrease" is judged by the model (p5)'),
 ('2607.03935', 'n_iter', NR, 'no single headline run'),
 ('2607.03935', 'cap.same_start', 'Unclear', 'second coder'),
 ('2607.03935', 'cap.fresh', 'No', 'same problem as the search'),
 ('2607.05297', 'cap.same_start', 'Unclear', 'second coder'), ('2607.05297', 'cap.budget', 'Unclear', 'second coder'), ('2607.05297', 'cap.fresh', 'Yes', 'held-out test partition'),
]
for i, c, v, why in OV:
    if '.' in c: F[i]['cap'][c.split('.')[1]] = v
    else: F[i][c] = v
# agreement between the passes on the 14 main cells (categorical; counts compared as reported / not reported)
cells2 = ['gate_evidence', 'formal_component', 'statistical_gate', 'meta_change_described', 'n_iterations', 'n_accepted', 'trajectory_reported', 'rate_statement', 'capacity_comparison', 'failures_reported', 'rollback', 'code_released', 'runs_released', 'tamper_check']
cells1 = ['gate', 'formal', 'stat_gate', 'meta_change', 'n_iter', 'n_acc', 'traj', 'rate', 'cap_cmp', 'fail', 'rollback', 'code', 'runs_rel', 'tamper_check']
def norm(c, v):
    v = str(v).strip().lower()
    if c == 'gate_evidence':
        v = v.replace(' ', '')
        if v in ('nogate', 'notstated'): return 'none'
        if v.startswith('mixed'): return 'mixed:' + '+'.join(sorted(v.split(':')[1].split('+')))
        return v
    if c in ('n_iterations', 'n_accepted'): return 'nr' if v.startswith('not') else 'r'
    return v
P1d = {i: dict(zip(K, v)) for i, v in P1.items()}
agree = collections.Counter(); n = 0
for i in P1:
    for c1, c2 in zip(cells1, cells2):
        n += 1; agree[c2] += norm(c2, P1d[i][c1]) == norm(c2, S[i].get(c2, '?'))
changed = sum(1 for i, c, v, w in OV if '.' not in c)
out = dict(records=[dict(id=i, name=R1[i]['name'], year=R1[i]['year'], **F[i]) for i in F], agreement=dict(all=[sum(agree.values()), n], by_cell={k: [agree[k], 28] for k in cells2}),
           overrides=[dict(id=i, name=R1[i]['name'], cell=c, value=v, reason=w) for i, c, v, w in OV], changed_main_cells=changed,
           second_pass_partial_coverage=sorted(['2310.02304', '2505.22954', '2606.26294', '2608.07645', '2609.26457', '2603.19461', '2607.00871', '2603.23129', '2609.06396', '2609.35328', '2610.08995']))  # as reported by the second coder
json.dump(out, open('coding/final_round2.json', 'w'), indent=1)
print('agreement', out['agreement']['all'], 'changed main cells', changed, 'partial coverage', len(out['second_pass_partial_coverage']))
