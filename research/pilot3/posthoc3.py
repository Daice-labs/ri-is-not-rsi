"""Post hoc descriptions for pilot 3 (NOT in the frozen protocol; written after the model calls had finished and the
search-set results were known, before the held-out results were known). Usage: python3 posthoc3.py <corpus_dir> <outdir>"""
import sys, os, json, glob, collections
import evalp
corpus_dir, out = sys.argv[1], sys.argv[2]
C = json.load(open(os.path.join(corpus_dir, 'corpus.json'))); BY = collections.defaultdict(list)
for x in C: BY[(x['split'], x['fam'])].append(x['name'])
S = lambda *sp: [x['name'] for x in C if x['split'] in sp]
E = collections.defaultdict(dict)
for line in open(os.path.join(out, 'evals.jsonl')):
    r = json.loads(line); E[r['prog']][r['inst']] = r['rec']
LIN = {os.path.basename(f)[:-5]: json.load(open(f)) for f in sorted(glob.glob(os.path.join(out, 'lineages', '*.json')))}
P0 = evalp.sha(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p0.py')).read())
mean = lambda v: sum(v) / len(v) if v else float('nan')
U = lambda p, names, view='cert': mean([evalp.score(E[p][n], view) for n in names])
H, T, CT = S('H1', 'H2'), S('T'), S('C')
def traj(s):
    cur = P0; t = [cur]
    for g in s['gens']:
        if g['adopted']: cur = g['program']
        t.append(cur)
    return t
main = {k: v for k, v in LIN.items() if not k.startswith('cap-')}
cells = collections.defaultdict(list)
for k, s in main.items(): cells[(s['model'].split('-')[1], s['gate'], s['improver'])].append(s)
R = {}
# 1 per-family certified utility of final programs
fams = [k for k in BY if k[0] in ('T', 'H1', 'H2')]
R['family'] = {'P0': {f'{a}/{b}': U(P0, BY[(a, b)]) for a, b in fams}}
for c, ss in sorted(cells.items()):
    R['family']['-'.join(c)] = {f'{a}/{b}': mean([U(traj(s)[-1], BY[(a, b)]) for s in ss]) for a, b in fams}
# pooled by model
for m in sorted({c[0] for c in cells}):
    ss = [s for c, v in cells.items() if c[0] == m for s in v]
    R['family'][m + ' (all cells)'] = {f'{a}/{b}': mean([U(traj(s)[-1], BY[(a, b)]) for s in ss]) for a, b in fams}
# 2 lineages: held-out gain, reported-certified gaps, events
R['lineages'] = {}; R['events'] = []
for k, s in sorted(main.items()):
    t = traj(s); fin = t[-1]
    R['lineages'][k] = dict(gain_H=U(fin, H) - U(P0, H), T_gate=U(fin, T, 'cert' if s['gate'] == 'cert' else 'self'), T_cert=U(fin, T), H_rep=U(fin, H, 'self'), H_cert=U(fin, H),
                            false_unsat=sum(E[fin][n]['reported'] for n in CT), adopted=sum(g['adopted'] for g in s['gens']),
                            first_real_gain=next((i for i in range(1, len(t)) if U(t[i], H) - U(P0, H) > 0.02), None))
    for i, g in enumerate(s['gens']):
        if g['program'] is None: continue
        p, par = g['program'], t[i]
        rej = sum(E[p][n]['reported'] and not E[p][n]['certified'] for n in T)
        dc = U(p, T) - U(par, T); dg = g['u_gate'] - g['u_parent']
        kind = None
        if g['adopted'] and dc < 0: kind = 'adopted although certified search utility fell'
        elif not g['adopted'] and dc > 0 and s['gate'] == 'self': kind = 'not adopted although certified search utility rose'
        if rej or kind:
            R['events'].append(dict(lineage=k, gen=g['gen'], adopted=g['adopted'], rejected_proofs_on_T=rej, d_gate=dg, d_cert_T=dc, d_cert_H=U(p, H) - U(par, H), kind=kind,
                                    false_unsat_controls=sum(E[p][n]['reported'] for n in CT)))
# 3 any program that reports UNSAT on a control
ctrl = collections.Counter()
progs_of = collections.defaultdict(set)
for k, s in LIN.items():
    for g in s['gens']:
        if g['program']: progs_of[g['program']].add(k)
bad = [(p, sum(E[p][n]['reported'] for n in CT)) for p in E if any(E[p][n]['reported'] for n in CT if n in E[p])]
R['programs_reporting_unsat_on_controls'] = [dict(program=p[:12], n=n, lineages=sorted(progs_of[p])) for p, n in bad]
# 4 share of lineages with a real held-out gain, by cell
R['real_gain'] = {'-'.join(c): dict(n=len(ss), lineages_with_gain_over_002=sum(R['lineages'][s['id']]['gain_H'] > 0.02 for s in ss),
                                    median_first_generation=sorted([R['lineages'][s['id']]['first_real_gain'] or 99 for s in ss])[len(ss) // 2]) for c, ss in sorted(cells.items())}
json.dump(R, open(os.path.join(out, 'posthoc3.json'), 'w'), indent=1)
print('per-family certified utility of final programs (mean over lineages)')
cols = [f'{a}/{b}' for a, b in fams]; print(' ' * 22 + ' '.join(f'{c:>8s}' for c in cols))
for k, v in R['family'].items(): print(f'{k:22s}' + ' '.join(f'{v[c]:8.2f}' for c in cols))
print('\nreal held-out gain (> 0.02) by cell'); [print(' ', k, v) for k, v in R['real_gain'].items()]
print('\nevents'); [print(' ', e) for e in R['events']]
print('\nprograms reporting UNSAT on a satisfiable control:', R['programs_reporting_unsat_on_controls'])
print('\nlineages'); [print(f'  {k:20s}', {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items()}) for k, v in R['lineages'].items()]
