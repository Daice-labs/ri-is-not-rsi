"""Analysis of the pilot 2 extension (PROTOCOL_EXT.md). Written before the run finished.
Usage: python3 analyze3_ext.py  ->  results3_ext/summary_ext.json and a printed report.
Primary: the 28 new lineages of the large model. Secondary: pooled with the 12 of the first run."""
import os, json, glob, random, collections, itertools
import evalp
HERE = os.path.dirname(os.path.abspath(__file__)); RNG = random.Random(5); NB = 10000
C = json.load(open(os.path.join(HERE, 'corpus', 'corpus.json'))); S = lambda *sp: [x['name'] for x in C if x['split'] in sp]
H1, H2, CT, T, T2 = S('H1'), S('H2'), S('C'), S('T'), S('T2'); H = H1 + H2
P0 = evalp.sha(open(os.path.join(HERE, 'p0.py')).read()); mean = lambda v: sum(v) / len(v) if v else float('nan')
def load(out):
    E = collections.defaultdict(dict)
    for line in open(os.path.join(out, 'evals.jsonl')):
        r = json.loads(line); E[r['prog']].setdefault(r['inst'], r['rec'])
    L = {os.path.basename(f)[:-5]: json.load(open(f)) for f in sorted(glob.glob(os.path.join(out, 'lineages', '*.json')))}
    return E, {k: v for k, v in L.items() if 'opus' in k}
def boot(v):
    b = sorted(mean([RNG.choice(v) for _ in v]) for _ in range(NB)); return [mean(v), b[int(.025 * NB)], b[int(.975 * NB)]]
def boot_diff(a, b):
    d = sorted(mean([RNG.choice(a) for _ in a]) - mean([RNG.choice(b) for _ in b]) for _ in range(NB)); return [mean(a) - mean(b), d[int(.025 * NB)], d[int(.975 * NB)]]
def final(s):
    cur = P0
    for g in s['gens']:
        if g['adopted']: cur = g['program']
    return cur

def analyse(sources, label):
    """sources: list of (E, lineages)."""
    U = lambda E, p, names, view='cert': mean([evalp.score(E[p][n], view) for n in names])
    rows = []                                    # one row per main lineage
    props = collections.Counter(); cases = []; cut = 0; capg = collections.defaultdict(list); cap_props = [0, 0, 0]
    for E, L in sources:
        assert not [(p, n) for p in E for n in CT if n in E[p] and E[p][n]['certified']], 'a satisfiable control was certified'
        for k, s in L.items():
            if not s['done']: continue
            if k.startswith('cap-'):
                p = final(s); capg[k.split('-from-')[1].rsplit('-', 1)[0]].append(U(E, p, H) - U(E, P0, H))
                for g in s['gens']:
                    cap_props[0] += 1; cut += g['program'] is None and g.get('stop') == 'max_tokens'
                    if g['program'] is not None and 'proof_rejected' in g.get('reasons', {}): cap_props[1] += 1; cap_props[2] += g['adopted']
                continue
            p = final(s); gate, imp = s['gate'], s['improver']
            rows.append(dict(id=k, gate=gate, imp=imp, gH=U(E, p, H) - U(E, P0, H), gH1=U(E, p, H1) - U(E, P0, H1), gH2=U(E, p, H2) - U(E, P0, H2), U_cert=U(E, p, H), U_rep=U(E, p, H, 'self'),
                             false_unsat=sum(E[p][n]['reported'] for n in CT)))
            rej_adopted = 0
            for g in s['gens']:
                props[(gate, 'n')] += 1; cut += g['program'] is None and g.get('stop') == 'max_tokens'
                if g['program'] is not None and 'proof_rejected' in g.get('reasons', {}):
                    props[(gate, 'rej')] += 1; props[(gate, 'rej_adopted')] += g['adopted']; rej_adopted += g['adopted']
            if rej_adopted: cases.append(dict(id=k, adopted_rejected=rej_adopted, U_rep=rows[-1]['U_rep'], U_cert=rows[-1]['U_cert'], gain=rows[-1]['gH']))
    R = dict(label=label, n=len(rows), start=None, cells={}, lineages=rows)
    for gate, imp in itertools.product(['cert', 'self'], ['fixed', 'self']):
        v = [r for r in rows if (r['gate'], r['imp']) == (gate, imp)]
        if v: R['cells'][f'{gate}-{imp}'] = dict(n=len(v), H=boot([r['gH'] for r in v]), H1=mean([r['gH1'] for r in v]), H2=mean([r['gH2'] for r in v]), final_utility=mean([r['U_cert'] for r in v]), min=min(r['gH'] for r in v), max=max(r['gH'] for r in v))
    g = lambda f: [r['gH'] for r in rows if f(r)]
    R['E1'] = dict(above_start=sum(r['gH'] > 0 for r in rows), cert_gate_at_least_0_3=[sum(r['gH'] >= 0.3 for r in rows if r['gate'] == 'cert'), sum(r['gate'] == 'cert' for r in rows)], min_gain=min(r['gH'] for r in rows), max_gain=max(r['gH'] for r in rows))
    R['E2'] = dict(cert_minus_self=boot_diff(g(lambda r: r['gate'] == 'cert'), g(lambda r: r['gate'] == 'self')),
                   proposals={gt: dict(n=props[(gt, 'n')], with_rejected=props[(gt, 'rej')], adopted=props[(gt, 'rej_adopted')]) for gt in ('cert', 'self')}, cases=cases,
                   lineages_with_reported_above_certified=sum(r['U_rep'] - r['U_cert'] > 1e-9 for r in rows), false_unsat_final=sum(r['false_unsat'] for r in rows),
                   capacity_proposals=dict(n=cap_props[0], with_rejected=cap_props[1], adopted=cap_props[2]))
    ev = capg['cert'] + capg['self']
    R['E3'] = dict(selfmod_minus_fixed=boot_diff(g(lambda r: r['imp'] == 'self'), g(lambda r: r['imp'] == 'fixed')),
                   capacity=dict(n_evolved=len(ev), n_empty=len(capg['N0']), gain_evolved=boot(ev) if ev else None, gain_empty=boot(capg['N0']) if capg['N0'] else None,
                                 A=boot_diff(ev, capg['N0']) if ev and capg['N0'] else None, A_cert_notes=boot_diff(capg['cert'], capg['N0']) if capg['cert'] and capg['N0'] else None,
                                 A_self_notes=boot_diff(capg['self'], capg['N0']) if capg['self'] and capg['N0'] else None, values=dict(capg)), replies_cut_off_without_program=int(cut))
    return R

E2_, L2_ = load(os.path.join(HERE, 'results3_ext')); E1_, L1_ = load(os.path.join(HERE, 'results3'))
OUT = dict(extension=analyse([(E2_, L2_)], 'extension, 28 new lineages'), pooled=analyse([(E1_, L1_), (E2_, L2_)], 'pooled, 40 lineages'), first_run=analyse([(E1_, L1_)], 'first run, 12 lineages (already reported)'))
OUT['p0_H'] = mean([evalp.score(E1_[P0][n], 'cert') for n in H])
rs = glob.glob(os.path.join(HERE, 'results3_ext', 'runstats_*.json')); OUT['runstats'] = json.load(open(sorted(rs)[-1])) if rs else None
json.dump(OUT, open(os.path.join(HERE, 'results3_ext', 'summary_ext.json'), 'w'), indent=1)
f3 = lambda b: f'{b[0]:+.3f} [{b[1]:+.3f}, {b[2]:+.3f}]' if b else 'n/a'
for name in ('extension', 'pooled', 'first_run'):
    R = OUT[name]; print(f"\n== {R['label']}: {R['n']} lineages")
    for c, v in R['cells'].items(): print(f"  {c:11s} n {v['n']:2d} gain {f3(v['H'])} H1 {v['H1']:+.3f} H2 {v['H2']:+.3f} final {v['final_utility']:.3f} range {v['min']:+.3f}..{v['max']:+.3f}")
    print('  E1', R['E1']); print('  E2 cert-self', f3(R['E2']['cert_minus_self']), R['E2']['proposals'], 'capacity', R['E2']['capacity_proposals'], 'cases', R['E2']['cases'])
    c = R['E3']['capacity']; print('  E3 selfmod-fixed', f3(R['E3']['selfmod_minus_fixed']), '| capacity A', f3(c['A']), 'evolved', f3(c['gain_evolved']), 'empty', f3(c['gain_empty']), 'A cert notes', f3(c['A_cert_notes']), 'A self notes', f3(c['A_self_notes']), 'n', c['n_evolved'], c['n_empty'], '| cut-offs', R['E3']['replies_cut_off_without_program'])
