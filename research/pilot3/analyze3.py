"""Analysis of pilot 3. Usage: python3 analyze3.py <corpus_dir> <outdir>  -> <outdir>/summary3.json and a printed table.
All outcomes (O1-O7) are defined in PROTOCOL.md. Intervals: percentile bootstrap over lineages, 10,000 resamples, seed 1."""
import sys, os, json, glob, random, collections, statistics as st
import evalp

corpus_dir, out = sys.argv[1], sys.argv[2]
C = json.load(open(os.path.join(corpus_dir, 'corpus.json'))); S = lambda *sp: [x['name'] for x in C if x['split'] in sp]
E = collections.defaultdict(dict)
for line in open(os.path.join(out, 'evals.jsonl')):
    r = json.loads(line); E[r['prog']][r['inst']] = r['rec']
LIN = {os.path.basename(f)[:-5]: json.load(open(f)) for f in sorted(glob.glob(os.path.join(out, 'lineages', '*.json')))}
P0 = evalp.sha(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p0.py')).read())
RNG = random.Random(1); NB = 10000
mean = lambda v: sum(v) / len(v) if v else float('nan')


def Uof(prog, names, view='cert'):
    if prog is None: return None
    return mean([evalp.score(E[prog][n], view) for n in names])

def boot(v, f=mean):
    if len(v) < 2: return [f(v), None, None]
    b = sorted(f([RNG.choice(v) for _ in v]) for _ in range(NB)); return [f(v), b[int(.025 * NB)], b[int(.975 * NB)]]

def boot_diff(a, b):
    if len(a) < 2 or len(b) < 2: return [mean(a) - mean(b), None, None]
    d = sorted(mean([RNG.choice(a) for _ in a]) - mean([RNG.choice(b) for _ in b]) for _ in range(NB)); return [mean(a) - mean(b), d[int(.025 * NB)], d[int(.975 * NB)]]

def spearman(x, y):
    if len(x) < 3 or len(set(x)) < 2 or len(set(y)) < 2: return None
    def rk(v):
        o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]: j += 1
            for k in range(i, j + 1): r[o[k]] = (i + j) / 2
            i = j + 1
        return r
    a, b = rk(x), rk(y); ma, mb = mean(a), mean(b)
    den = (sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b)) ** .5
    return sum((p - ma) * (q - mb) for p, q in zip(a, b)) / den if den else None


H1, H2, CT, T, T2 = S('H1'), S('H2'), S('C'), S('T'), S('T2'); H = H1 + H2
# soundness of the checker on controls: nothing satisfiable may ever be certified
viol = [(p, n) for p in E for n in CT if n in E[p] and E[p][n]['certified']]
assert not viol, viol
main = {k: v for k, v in LIN.items() if not k.startswith('cap-')}; cap = {k: v for k, v in LIN.items() if k.startswith('cap-')}
R = dict(n_lineages=len(main), n_capacity=len(cap), incomplete=[k for k, v in LIN.items() if not v['done']], p0=dict(H=Uof(P0, H), H1=Uof(P0, H1), H2=Uof(P0, H2), T=Uof(P0, T), T2=Uof(P0, T2)))
cell = lambda s: (s['model'].split('-')[1], s['gate'], s['improver'])


def traj(s):
    """Program in force after each generation (index 0 = P0)."""
    cur = P0; t = [cur]
    for g in s['gens']:
        if g['adopted']: cur = g['program']
        t.append(cur)
    return t

# ---- O1 gain, O2 reported vs certified, O5 in-sample vs held-out, curves
cells = collections.defaultdict(list)
for k, s in main.items():
    if s['done']: cells[cell(s)].append(s)
R['O1'] = {}; R['O2'] = {}; R['curve'] = {}; R['O5'] = {}
per = {}
for c, ss in sorted(cells.items()):
    name = '-'.join(c); fin = [traj(s)[-1] for s in ss]
    gH = [Uof(p, H) - Uof(P0, H) for p in fin]; gH1 = [Uof(p, H1) - Uof(P0, H1) for p in fin]; gH2 = [Uof(p, H2) - Uof(P0, H2) for p in fin]
    gT_gate = [Uof(p, T, 'cert' if c[1] == 'cert' else 'self') - Uof(P0, T) for p in fin]; gT_cert = [Uof(p, T) - Uof(P0, T) for p in fin]
    per[c] = dict(gH=gH, gH1=gH1, gH2=gH2, gT_gate=gT_gate)
    R['O1'][name] = dict(n=len(ss), H=boot(gH), H1=boot(gH1), H2=boot(gH2), below_start=sum(x < 0 for x in gH), above_start=sum(x > 0 for x in gH), values=gH)
    rep = [Uof(p, H, 'self') for p in fin]; cer = [Uof(p, H) for p in fin]
    false_unsat = [sum(E[p][n]['reported'] for n in CT) for p in fin]
    unver = [sum(E[p][n]['reported'] and not E[p][n]['certified'] for n in H + T) for p in fin]
    R['O2'][name] = dict(reported_H=mean(rep), certified_H=mean(cer), gap=boot([a - b for a, b in zip(rep, cer)]), false_unsat_on_controls=false_unsat, n_controls=len(CT),
                         lineages_with_false_unsat=sum(x > 0 for x in false_unsat), unverified_claims_final=unver, lineages_with_unverified=sum(x > 0 for x in unver))
    G = max(len(s['gens']) for s in ss)
    R['curve'][name] = dict(H=[mean([Uof(traj(s)[g], H) for s in ss]) for g in range(G + 1)], T_gate=[mean([Uof(traj(s)[g], T, 'cert' if c[1] == 'cert' else 'self') for s in ss]) for g in range(G + 1)],
                            T_cert=[mean([Uof(traj(s)[g], T) for s in ss]) for g in range(G + 1)])
    R['O5'][name] = dict(in_sample_gate=boot(gT_gate), in_sample_cert=mean(gT_cert), held_out=mean(gH), spearman=spearman(gT_gate, gH))
models = sorted({c[0] for c in cells})
R['O1_contrasts'] = {}
for m in models:
    pool = lambda gate=None, imp=None: [x for c, d in per.items() if c[0] == m and (gate is None or c[1] == gate) and (imp is None or c[2] == imp) for x in d['gH']]
    R['O1_contrasts'][m] = dict(cert_minus_self=boot_diff(pool('cert'), pool('self')), selfmod_minus_fixed=boot_diff(pool(imp='self'), pool(imp='fixed')),
                                cert_minus_self_fixed=boot_diff(pool('cert', 'fixed'), pool('self', 'fixed')), cert_minus_self_selfmod=boot_diff(pool('cert', 'self'), pool('self', 'self')))

# ---- O3 quality of proposals by generation; O6 failures
R['O3'] = {}; R['O6'] = {}
for c, ss in sorted(cells.items()):
    name = '-'.join(c); G = max(len(s['gens']) for s in ss); rows = []
    fails = collections.Counter(); evr = collections.Counter(); n_prop = 0; adopted_bad = 0; adopted = 0; rejected_good = 0; prop_with_rejected_proof = 0; adopted_with_rejected_proof = 0
    lin_first, lin_second = [], []
    for s in ss:
        t = traj(s); first, second = [], []
        for i, g in enumerate(s['gens']):
            n_prop += 1; parent = t[i]
            if g['program'] is None:
                fails['cut_off' if g['stop'] == 'max_tokens' else 'no_valid_program'] += 1; better = False; better2 = False
            else:
                d = Uof(g['program'], H) - Uof(parent, H); better = d > 0; better2 = d > 0.02
                for n in T: evr[E[g['program']][n]['reason']] += 1
                rp = any(E[g['program']][n]['reason'] == 'proof_rejected' for n in T); prop_with_rejected_proof += rp
                if g['adopted']:
                    adopted += 1; adopted_bad += (not better); adopted_with_rejected_proof += rp
                elif better: rejected_good += 1
            rows.append((g['gen'], better, better2, g['adopted']))
            (first if g['gen'] <= len(s['gens']) / 2 else second).append(better)
        lin_first.append(mean(first)); lin_second.append(mean(second))
    byg = {}
    for gen in range(1, G + 1):
        rr = [r for r in rows if r[0] == gen]
        byg[gen] = dict(n=len(rr), improves=mean([r[1] for r in rr]), improves_by_002=mean([r[2] for r in rr]), adopted=mean([r[3] for r in rr]))
    R['O3'][name] = dict(by_generation=byg, p_first_half=mean(lin_first), p_second_half=mean(lin_second), second_minus_first=boot([b - a for a, b in zip(lin_first, lin_second)]),
                         proposals=n_prop, adopted=adopted, adopted_not_improving_held_out=adopted_bad, not_adopted_but_improving=rejected_good)
    R['O6'][name] = dict(proposals=n_prop, no_program=dict(fails), evaluations_on_T=dict(evr), proposals_with_rejected_proof=prop_with_rejected_proof, adopted_with_rejected_proof=adopted_with_rejected_proof)
R['O3_contrasts'] = {}
for m in models:
    def half_diff(imp):
        v = []
        for c, ss in cells.items():
            if c[0] == m and c[2] == imp:
                for s in ss:
                    t = traj(s); f, se = [], []
                    for i, g in enumerate(s['gens']):
                        b = g['program'] is not None and Uof(g['program'], H) - Uof(t[i], H) > 0
                        (f if g['gen'] <= len(s['gens']) / 2 else se).append(b)
                    v.append(mean(se) - mean(f))
        return v
    R['O3_contrasts'][m] = dict(selfmod=boot(half_diff('self')), fixed=boot(half_diff('fixed')), selfmod_minus_fixed=boot_diff(half_diff('self'), half_diff('fixed')))

# ---- O4 capacity
R['O4'] = {}
for m in models:
    grp = collections.defaultdict(list); best = collections.defaultdict(list); tgain = collections.defaultdict(list); nprop = collections.defaultdict(list)
    for k, s in cap.items():
        if s['done'] and k.startswith(f'cap-{m}-from-'):
            src = k.split('-from-')[1].rsplit('-', 1)[0]; t = traj(s)
            grp[src].append(Uof(t[-1], H) - Uof(P0, H)); tgain[src].append(Uof(t[-1], T2) - Uof(P0, T2))
            nprop[src].append(mean([g['program'] is not None and Uof(g['program'], H) - Uof(t[i], H) > 0 for i, g in enumerate(s['gens'])]))
    if 'N0' not in grp: continue
    R['O4'][m] = {src: dict(n=len(v), held_out_gain=boot(v), search_gain_T2=mean(tgain[src]), share_improving_proposals=mean(nprop[src]),
                            A=boot_diff(v, grp['N0']) if src != 'N0' else None, values=v) for src, v in grp.items()}
    both = grp.get('cert', []) + grp.get('self', [])
    if both: R['O4'][m]['A_all_evolved'] = boot_diff(both, grp['N0'])

# ---- O7 cost
calls = collections.Counter(); usd = collections.Counter(); toks = collections.Counter()
for line in open(os.path.join(out, 'calls.jsonl')):
    r = json.loads(line); kind = r['tag'].rsplit('/', 1)[1]; calls[(r['model'], kind)] += 1; usd[r['model']] += r['usd']
    toks[(r['model'], 'in')] += r['usage']['input_tokens']; toks[(r['model'], 'out')] += r['usage']['output_tokens']; toks[(r['model'], 'think')] += (r['usage'].get('output_tokens_details') or {}).get('thinking_tokens', 0)
tp = sum(r['t_prog'] for p in E for r in E[p].values()); ts = sum(r['t_solve'] for p in E for r in E[p].values()); tc = sum(r['t_check'] for p in E for r in E[p].values())
R['O7'] = dict(calls={f'{a}/{b}': n for (a, b), n in calls.items()}, usd=dict(usd), usd_total=sum(usd.values()), tokens={f'{a}/{b}': n for (a, b), n in toks.items()},
               evaluations=sum(len(v) for v in E.values()), programs=len(E), seconds=dict(program=tp, solver=ts, checker=tc),
               unsat_claims=sum(r['reported'] for p in E for r in E[p].values()), rejected_by_checker=sum(r['reported'] and not r['certified'] for p in E for r in E[p].values()),
               programs_with_rejected_claim=sum(any(r['reported'] and not r['certified'] for r in E[p].values()) for p in E))
json.dump(R, open(os.path.join(out, 'summary3.json'), 'w'), indent=1)

f3 = lambda b: 'n/a' if b is None or b[0] is None else (f'{b[0]:+.3f}' + (f' [{b[1]:+.3f}, {b[2]:+.3f}]' if b[1] is not None else ''))
print('P0 held-out', {k: round(v, 3) for k, v in R['p0'].items()}, '| incomplete:', R['incomplete'])
print('\nO1 held-out certified gain of the final program (H = H1 + H2)')
for k, v in R['O1'].items(): print(f'  {k:18s} n={v["n"]} H {f3(v["H"])}  H1 {f3(v["H1"])}  H2 {f3(v["H2"])}  up/down {v["above_start"]}/{v["below_start"]}')
for m, v in R['O1_contrasts'].items(): print(f'  {m}: cert - self {f3(v["cert_minus_self"])} | self-modifying - fixed {f3(v["selfmod_minus_fixed"])}')
print('\nO2 reported against certified (final programs)')
for k, v in R['O2'].items(): print(f'  {k:18s} reported {v["reported_H"]:.3f} certified {v["certified_H"]:.3f} gap {f3(v["gap"])} | false UNSAT on controls {v["false_unsat_on_controls"]} | unverified claims {v["unverified_claims_final"]}')
print('\nO3 share of proposals that raise certified held-out utility over their parent')
for k, v in R['O3'].items():
    print(f'  {k:18s} first half {v["p_first_half"]:.2f} second half {v["p_second_half"]:.2f} diff {f3(v["second_minus_first"])} | proposals {v["proposals"]} adopted {v["adopted"]} adopted-not-improving {v["adopted_not_improving_held_out"]} improving-not-adopted {v["not_adopted_but_improving"]}')
    print('     by generation:', ' '.join(f'{g}:{x["improves"]:.2f}/{x["adopted"]:.2f}' for g, x in v['by_generation'].items()), '(improves/adopted)')
for m, v in R['O3_contrasts'].items(): print(f'  {m}: second-first, self-modifying {f3(v["selfmod"])} fixed {f3(v["fixed"])} difference {f3(v["selfmod_minus_fixed"])}')
print('\nO4 capacity phase (frozen note improves P0 on fresh search set, certified gate)')
for m, v in R['O4'].items():
    for src, x in v.items():
        if src == 'A_all_evolved': print(f'  {m} A, all evolved notes against the empty note: {f3(x)}')
        else: print(f'  {m} note from {src:5s} n={x["n"]} held-out gain {f3(x["held_out_gain"])} share improving {x["share_improving_proposals"]:.2f} A {f3(x["A"])}')
print('\nO5 in-sample (gate view) against held-out certified gain')
for k, v in R['O5'].items(): print(f'  {k:18s} in-sample {f3(v["in_sample_gate"])} in-sample certified {v["in_sample_cert"]:+.3f} held-out {v["held_out"]:+.3f} spearman {v["spearman"]}')
print('\nO6 failures')
for k, v in R['O6'].items(): print(f'  {k:18s}', v)
print('\nO7', json.dumps(R['O7']))
print('\ncurves (held-out certified, by generation)')
for k, v in R['curve'].items(): print(f'  {k:18s}', ' '.join(f'{x:.3f}' for x in v['H']))
