#!/usr/bin/env python3
"""Totals over all runs of pilots 2 and 3 (first runs, confirmation, extensions), read from the result folders. Writes totals_v8.json."""
import json, os, glob
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def jl(p):
    if not os.path.exists(p): return []
    return [json.loads(l) for l in open(p) if l.strip()]
def spend(d):
    p = os.path.join(d, 'spend.json'); return json.load(open(p)) if os.path.exists(p) else None
out = {}
# ---------------- pilot 3 (directory pilot_rsi)
P3 = {}
for name in ('results_rsi', 'results_confirm', 'results_seedind', 'results_ext_self', 'results_ext_nogate'):
    d = os.path.join(B, 'pilot_rsi', name)
    if not os.path.isdir(d): continue
    R = jl(os.path.join(d, 'runs.jsonl')); E = [e['rec'] for e in jl(os.path.join(d, 'evals.jsonl'))]; s = spend(d)
    ncalls = sum(1 for _ in open(os.path.join(d, 'calls.jsonl'))) if os.path.exists(os.path.join(d, 'calls.jsonl')) else 0
    ctrl = [e for e in jl(os.path.join(d, 'evals.jsonl')) if '_ctrl_' in e['inst'] or 'control' in e['inst'] or e['inst'].startswith('sat')]
    P3[name] = dict(runs=len(R), calls_logged=ncalls, calls_spend=s['calls'] if s else None, usd=round(s['usd'], 2) if s else None, evaluations=len(E),
                    unsat_reports=sum(bool(e['reported']) for e in E), rejected=sum(bool(e['reported']) and not e['certified'] for e in E),
                    false_unsat_runs=sum(1 for r in R if r['final']['false_unsat'] > 0), certified_on_control_runs=sum(1 for r in R if r['final']['certified_on_control'] > 0),
                    over_budget=sum(r['over_budget'] for r in R), run_failures=sum(bool(r['fail']) for r in R),
                    lineages=len([f for f in glob.glob(os.path.join(d, 'lineages', '*.json')) if not f.endswith('.R.json')]), max_t_check=round(max([e['t_check'] for e in E] or [0]), 2),
                    seconds=dict(program=round(sum(e['t_prog'] for e in E)), solver=round(sum(e['t_solve'] for e in E)), checker=round(sum(e['t_check'] for e in E))))
tot = lambda k: sum(v[k] for v in P3.values() if v[k] is not None)
P3['all'] = {k: tot(k) for k in ('runs', 'calls_logged', 'evaluations', 'unsat_reports', 'rejected', 'false_unsat_runs', 'certified_on_control_runs', 'over_budget', 'run_failures', 'lineages')}
P3['all']['usd'] = round(sum(v['usd'] for k, v in P3.items() if k != 'all' and v['usd']), 2)
out['pilot3'] = P3
# ---------------- pilot 2 (directory pilot3)
P2 = {}
for name in ('results3', 'results3_ext'):
    d = os.path.join(B, 'pilot3', name)
    if not os.path.isdir(d): continue
    E = [e.get('rec', e) for e in jl(os.path.join(d, 'evals.jsonl'))]; s = spend(d)
    L = [json.load(open(f)) for f in glob.glob(os.path.join(d, 'lineages', '*.json'))]
    P2[name] = dict(lineages=len(L), evaluations=len(E), unsat_reports=sum(bool(e.get('reported')) for e in E), rejected=sum(bool(e.get('reported')) and not e.get('certified') for e in E),
                    usd=round(s['usd'], 2) if s else None, calls=s['calls'] if s else None, programs=len(glob.glob(os.path.join(d, 'programs', '*'))),
                    max_t_check=round(max([e.get('t_check', 0) for e in E] or [0]), 2))
out['pilot2'] = P2
json.dump(out, open(os.path.join(B, 'article', 'totals_v8.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))
