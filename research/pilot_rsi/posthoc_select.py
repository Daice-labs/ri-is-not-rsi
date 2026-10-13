"""Post hoc sensitivity check (written 2026-10-10, after all runs), not part of either protocol.
(1) The interval of the gate-selected gain (C3) in analyze_confirm.py resamples lineages and seed runs and holds the 16
    test runs of each lineage fixed, as PROTOCOL_CONFIRMATION.md specifies. Here the test runs of each resampled lineage
    are resampled as well.
(2) For every lineage: is the 95% bootstrap interval of its difference from the seed entirely below zero?
Usage: python3 posthoc_select.py -> results_confirm/posthoc_select.json"""
import json, glob, math, numpy as np
rng = np.random.default_rng(11); NB = 10000; SEED = '990b60f133e1dd1d72ea8a8edbbd734707865784b71ec9f6acded4018d7019a6'; TASKS = ['C1', 'C2', 'C3', 'C4']


def load(d, kmax=None):
    runs = {}
    for line in open(d + '/runs.jsonl'):
        r = json.loads(line); c = r['cfg']
        if r['task'] in TASKS and (c['worker'], c['effort'], c['view'], c['llm']) == ('small', 'low', 'cert', 8): runs[(r['improver'], r['task'], r['rep'])] = r['gain_cert']
    seed = np.array([runs[(SEED, t, r)] for t in TASKS for r in range(12)]); L = []
    for f in sorted(glob.glob(d + '/lineages/two-cert-*.json'), key=lambda p: int(p.rsplit('-', 1)[1].split('.')[0])):
        if f.endswith('.R.json'): continue
        s = json.load(open(f)); k = int(s['id'].rsplit('-', 1)[1])
        if kmax and k > kmax: continue
        ch = s['improver'] != SEED; reps = range(4) if ch else range(1000 + 100 * k, 1000 + 100 * k + 4)
        g = np.array([runs[(s['improver'], t, r)] for t in TASKS for r in reps]); gate = [rd['gate_candidate'] for rd in s['rounds'] if rd['adopted']]
        L.append(dict(id=s['id'], k=k, changed=ch, runs=g, gate=gate[-1] if gate else [rd['gate_current'] for rd in s['rounds'] if rd.get('gate_current') is not None][0]))
    return seed, L


def selected(gates, gains, ks, m=6):
    n = len(gates); order = sorted(range(n), key=lambda i: (-gates[i], ks[i])); tot = math.comb(n, m)
    return sum(math.comb(n - 1 - r, m - 1) / tot * gains[i] for r, i in enumerate(order))


def analyse(seed, L):
    n = len(L); gates = [l['gate'] for l in L]; est = selected(gates, [l['runs'].mean() for l in L], [l['k'] for l in L]) - seed.mean(); fixed, both = [], []
    for _ in range(NB):
        pick = rng.integers(0, n, n); sm = seed[rng.integers(0, len(seed), len(seed))].mean()
        fixed.append(selected([gates[i] for i in pick], [L[i]['runs'].mean() for i in pick], list(range(n))) - sm)
        both.append(selected([gates[i] for i in pick], [L[i]['runs'][rng.integers(0, 16, 16)].mean() for i in pick], list(range(n))) - sm)
    q = lambda v: [float(np.quantile(v, .025)), float(np.quantile(v, .975))]
    below = []
    for l in L:
        d = np.sort(l['runs'][rng.integers(0, 16, (NB, 16))].mean(axis=1) - seed[rng.integers(0, len(seed), (NB, len(seed)))].mean(axis=1))
        if d[int(.975 * NB)] < 0: below.append(dict(id=l['id'], changed=l['changed'], minus_seed=[float(l['runs'].mean() - seed.mean()), float(d[int(.025 * NB)]), float(d[int(.975 * NB)])]))
    return dict(n=n, selected_minus_seed=float(est), interval_lineage_runs_fixed=q(fixed), interval_lineage_runs_resampled=q(both), lineages_with_interval_below_zero=below)


s1, L1 = load('results_rsi', 6); s2, L2 = load('results_confirm')
for l in L2: l['k'] += 100
OUT = dict(first_run=analyse(s1, L1), confirmation=analyse(s2, L2), pooled=analyse(np.concatenate([s1, s2]), L1 + L2))
json.dump(OUT, open('results_confirm/posthoc_select.json', 'w'), indent=1); print(json.dumps(OUT, indent=1))
