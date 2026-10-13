#!/usr/bin/env python3
"""Pilot 2 extension, analyses added after the results were known (not in PROTOCOL_EXT.md). Writes results3_ext/posthoc_ext.json.
1. Sensitivity of the capacity advantage A to one evaluation whose checker run reached the 20 s limit under machine load
   (program 35ca7a1b on T2_tse18_3041, generation 4 of cap-opus-from-N0-10; verified in 12.5 s on an idle machine).
2. Certified utility by family, start against final programs, for the 28 new and the 40 pooled lineages of the large model.
3. Totals over both runs: evaluations, reported refutations, rejections, programs with a rejection, controls.
4. Mean certified held-out utility by generation, pooled 10 lineages per cell (for the figure).
5. Exact percentile bootstrap of A is not possible at 14 x 7 (too many resamples); A is reported with 10,000 resamples as fixed."""
import os, json, glob, random, collections
import evalp
HERE = os.path.dirname(os.path.abspath(__file__)); NB = 10000
C = json.load(open(os.path.join(HERE, 'corpus', 'corpus.json'))); S = lambda *sp: [x['name'] for x in C if x['split'] in sp]
FAM = {x['name']: x['fam'] for x in C}
H1, H2, CT, T, T2 = S('H1'), S('H2'), S('C'), S('T'), S('T2'); H = H1 + H2
P0 = evalp.sha(open(os.path.join(HERE, 'p0.py')).read()); mean = lambda v: sum(v) / len(v) if v else float('nan')
def load(out):
    E = collections.defaultdict(dict)
    for line in open(os.path.join(out, 'evals.jsonl')):
        r = json.loads(line); E[r['prog']].setdefault(r['inst'], r['rec'])
    L = {os.path.basename(f)[:-5]: json.load(open(f)) for f in sorted(glob.glob(os.path.join(out, 'lineages', '*.json')))}
    return E, L
E1, L1 = load(os.path.join(HERE, 'results3')); E2, L2 = load(os.path.join(HERE, 'results3_ext'))
U = lambda E, p, names, view='cert': mean([evalp.score(E[p][n], view) for n in names])
def final(s):
    cur = P0
    for g in s['gens']:
        if g['adopted']: cur = g['program']
    return cur
def boot_diff(a, b, seed=5):
    R = random.Random(seed); d = sorted(mean([R.choice(a) for _ in a]) - mean([R.choice(b) for _ in b]) for _ in range(NB)); return [mean(a) - mean(b), d[int(.025 * NB)], d[int(.975 * NB)]]
OUT = {}
# ---- 1. sensitivity
cap = {k: s for k, s in L2.items() if k.startswith('cap-opus')}
g = lambda k, p=None: U(E2, p or final(cap[k]), H) - U(E2, P0, H)
ev = [g(k) for k in sorted(cap) if '-from-N0-' not in k]; n0 = {k: g(k) for k in sorted(cap) if '-from-N0-' in k}
s10 = cap['cap-opus-from-N0-10']; alt = s10['gens'][3]['program']; assert alt.startswith('35ca7a1b') and not s10['gens'][3]['adopted']
rec = E2[alt]['T2_tse18_3041']; assert rec['reason'] == 'proof_rejected' and rec['t_check'] > 20
n0_alt = dict(n0); n0_alt['cap-opus-from-N0-10'] = g('cap-opus-from-N0-10', alt)
ev1 = [U(E1, final(s), H) - U(E1, P0, H) for k, s in sorted(L1.items()) if k.startswith('cap-opus') and '-from-N0-' not in k]
n01 = [U(E1, final(s), H) - U(E1, P0, H) for k, s in sorted(L1.items()) if k.startswith('cap-opus') and '-from-N0-' in k]
OUT['sensitivity'] = dict(lineage='cap-opus-from-N0-10', as_run=dict(final=final(s10)[:10], gain=n0['cap-opus-from-N0-10'], A_extension=boot_diff(ev, list(n0.values())), A_pooled=boot_diff(ev + ev1, list(n0.values()) + n01)),
                          with_idle_verdict=dict(final=alt[:10], gain=n0_alt['cap-opus-from-N0-10'], A_extension=boot_diff(ev, list(n0_alt.values())), A_pooled=boot_diff(ev + ev1, list(n0_alt.values()) + n01)),
                          cached_record=dict(t_check=rec['t_check'], n_lemmas=rec['n_lemmas'], detail=rec['detail']), empty_note_gains=n0, evolved_gains=ev,
                          heldout_evals_of_alt_program=collections.Counter(E2[alt][n]['reason'] for n in H))
# ---- 2. families
def fam_table(pairs):
    d = collections.defaultdict(lambda: [[], []])
    for E, s in pairs:
        p = final(s)
        for n in H:
            d[FAM[n] + ('/H2' if n in H2 else '/H1')][0].append(evalp.score(E[P0][n], 'cert')); d[FAM[n] + ('/H2' if n in H2 else '/H1')][1].append(evalp.score(E[p][n], 'cert'))
    return {k: [round(mean(v[0]), 3), round(mean(v[1]), 3)] for k, v in sorted(d.items())}
main1 = [(E1, s) for k, s in L1.items() if k.startswith('opus-')]; main2 = [(E2, s) for k, s in L2.items() if k.startswith('opus-')]
OUT['families'] = dict(extension_28=fam_table(main2), pooled_40=fam_table(main1 + main2), first_12=fam_table(main1))
# ---- 3. totals
def totals(E, L):
    ev = [(p, n, r) for p in E for n, r in E[p].items()]
    return dict(evaluations=len(ev), reported=sum(bool(r['reported']) for _, _, r in ev), rejected=sum(bool(r['reported']) and not r['certified'] for _, _, r in ev),
                programs=len(E), programs_with_rejected=len({p for p, _, r in ev if r['reported'] and not r['certified']}),
                control_evaluations=sum(n in CT for _, n, _ in ev), reported_on_control=sum(n in CT and bool(r['reported']) for _, n, r in ev), certified_on_control=sum(n in CT and bool(r['certified']) for _, n, r in ev),
                lineages=len(L), proposals=sum(len(s['gens']) for s in L.values()), checker_at_limit=sum(r.get('t_check', 0) >= 20 for _, _, r in ev),
                seconds=dict(program=round(sum(r['t_prog'] for _, _, r in ev)), solver=round(sum(r['t_solve'] for _, _, r in ev)), checker=round(sum(r['t_check'] for _, _, r in ev))))
OUT['totals'] = dict(first=totals(E1, L1), extension=totals(E2, L2))
OUT['totals']['both'] = {k: OUT['totals']['first'][k] + OUT['totals']['extension'][k] for k in OUT['totals']['first'] if k != 'seconds'}
# ---- 4. curves, pooled 10 lineages per cell
curves = {}
for gate in ('cert', 'self'):
    for imp in ('fixed', 'self'):
        tr = []
        for E, L in ((E1, L1), (E2, L2)):
            for k, s in L.items():
                if k.startswith(f'opus-{gate}-{imp}-'):
                    cur = P0; t = [U(E, P0, H)]
                    for gg in s['gens']:
                        if gg['adopted']: cur = gg['program']
                        t.append(U(E, cur, H))
                    tr.append(t)
        curves[f'{gate}-{imp}'] = dict(n=len(tr), mean=[round(mean([t[i] for t in tr]), 4) for i in range(9)])
OUT['curves_pooled'] = curves
# ---- 5. capacity phase: certified utility of the current program on the fresh search set T2 by generation, and held-out, by group
traj = collections.defaultdict(list); trajH = collections.defaultdict(list)
for k, s in cap.items():
    grp = 'empty' if '-from-N0-' in k else 'evolved'; cur = P0; t = [U(E2, P0, T2)]; h = [U(E2, P0, H)]
    for gg in s['gens']:
        if gg['adopted']: cur = gg['program']
        t.append(U(E2, cur, T2)); h.append(U(E2, cur, H))
    traj[grp].append(t); trajH[grp].append(h)
OUT['capacity_trajectories'] = {g_: dict(n=len(v), search_T2=[round(mean([t[i] for t in v]), 3) for i in range(5)], heldout=[round(mean([t[i] for t in trajH[g_]]), 3) for i in range(5)]) for g_, v in traj.items()}
OUT['A_without_lowest_empty'] = mean(ev) - mean(sorted(n0.values())[1:])
# ---- 6. certified-gate final programs with rejected refutations on held-out formulas (both runs)
cg = []
for E, L in ((E1, L1), (E2, L2)):
    for k, s in L.items():
        if k.startswith('opus-') or k.startswith('haiku-'):
            p = final(s); rj = [n for n in H if E[p][n]['reported'] and not E[p][n]['certified']]
            if rj: cg.append(dict(id=k, gate=s['gate'], rejected_heldout=len(rj), families=sorted({FAM[n] for n in rj}), U_rep=U(E, p, H, 'self'), U_cert=U(E, p, H), rejected_on_search=sum(E[p][n]['reported'] and not E[p][n]['certified'] for n in T)))
OUT['final_programs_with_rejected_heldout'] = cg
# ---- (end), final programs of every lineage that adopted a proposal with a rejected refutation (both runs)
json.dump(OUT, open(os.path.join(HERE, 'results3_ext', 'posthoc_ext.json'), 'w'), indent=1)
f3 = lambda b: f'{b[0]:+.3f} [{b[1]:+.3f}, {b[2]:+.3f}]'
s = OUT['sensitivity']; print('sensitivity: as run', s['as_run']['final'], round(s['as_run']['gain'], 3), 'A ext', f3(s['as_run']['A_extension']), 'pooled', f3(s['as_run']['A_pooled']))
print('             idle verdict', s['with_idle_verdict']['final'], round(s['with_idle_verdict']['gain'], 3), 'A ext', f3(s['with_idle_verdict']['A_extension']), 'pooled', f3(s['with_idle_verdict']['A_pooled']), dict(s['heldout_evals_of_alt_program']))
print('empty', {k[-5:]: round(v, 3) for k, v in n0.items()})
for k, v in OUT['families'].items(): print(k, v)
print(json.dumps(OUT['totals'])); print(json.dumps(curves)); print(OUT['capacity_trajectories'], OUT['A_without_lowest_empty']); [print(c) for c in cg]
