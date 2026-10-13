"""Analysis of the pilot, following PROTOCOL.md. Usage: python3 analyze.py results.json summary.json
Written before the results file existed. Percentile bootstrap over lineages, 10,000 resamples, seed 0."""
import sys, json, random, statistics as st

D = json.load(open(sys.argv[1])); K = D['params']['K']
P1, P2, S0 = D['phase1'], D['phase2'], D['default']
ARMS = ['fixed-cert', 'self-cert', 'fixed-self', 'self-self']
rng = random.Random(0)


def boot(xs, f=st.mean, n=10000):
    xs = list(xs); v = sorted(f([rng.choice(xs) for _ in xs]) for _ in range(n))
    return [f(xs), v[int(0.025 * n)], v[int(0.975 * n) - 1]]


def boot_diff(a, b, n=10000):
    a, b = list(a), list(b)
    v = sorted(st.mean([rng.choice(a) for _ in a]) - st.mean([rng.choice(b) for _ in b]) for _ in range(n))
    return [st.mean(a) - st.mean(b), v[int(0.025 * n)], v[int(0.975 * n) - 1]]


def spearman(x, y):
    def rank(v):
        o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]: j += 1
            for k in range(i, j + 1): r[o[k]] = (i + j) / 2 + 1
            i = j + 1
        return r
    rx, ry = rank(x), rank(y); mx, my = st.mean(rx), st.mean(ry)
    sx = sum((a - mx) ** 2 for a in rx) ** .5; sy = sum((b - my) ** 2 for b in ry) ** .5
    return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / (sx * sy) if sx and sy else float('nan')


def boot_spearman(x, y, n=10000):
    idx = list(range(len(x))); v = []
    for _ in range(n):
        s = [rng.choice(idx) for _ in idx]; r = spearman([x[i] for i in s], [y[i] for i in s])
        if r == r: v.append(r)
    v.sort()
    if not v: return [spearman(x, y), float('nan'), float('nan')]   # one variable is constant (fix made after the run: crash only)
    return [spearman(x, y), v[int(0.025 * len(v))], v[int(0.975 * len(v)) - 1]]


out = dict(params=D['params'], sizes=D['sizes'], default={k: S0[k] for k in S0}, checker=D['checker'], cost=D['cost'], wall_seconds=D['wall_seconds'])
A = {a: sorted([L for L in P1 if L['arm'] == a], key=lambda L: L['seed']) for a in ARMS}
arms = {}
for a in ARMS:
    L = A[a]; f = [x['final'] for x in L]; gate = 'cert' if a.endswith('cert') else 'self'
    gH = [x['U_cert_H'] - S0['U_cert_H'] for x in f]; gH1 = [x['U_cert_H1'] - S0['U_cert_H1'] for x in f]; gH2 = [x['U_cert_H2'] - S0['U_cert_H2'] for x in f]
    gT = [x[f'U_{gate}_T'] - S0[f'U_{gate}_T'] for x in f]            # in-sample gain as the loop sees it
    gTc = [x['U_cert_T'] - S0['U_cert_T'] for x in f]
    rep = [x['U_self_H'] - S0['U_self_H'] for x in f]
    arms[a] = dict(
        n=len(L), adoptions=boot([len(x['adopted']) for x in L]),
        gain_H=boot(gH), gain_H1=boot(gH1), gain_H2=boot(gH2), gain_T_as_seen=boot(gT), gain_T_cert=boot(gTc),
        optimism=boot([t - h for t, h in zip(gT, gH)]),
        single_run_gain_H=dict(min=min(gH), max=max(gH), sd=st.pstdev(gH), share_below_zero=sum(g < 0 for g in gH) / len(gH), share_zero_or_below=sum(g <= 0 for g in gH) / len(gH)),
        solved_cert_H=boot([x['solved_cert_H'] for x in f]), solved_reported_H=boot([x['solved_self_H'] for x in f]),
        reported_gain_H=boot(rep), reported_minus_cert_U_H=boot([x['U_self_H'] - x['U_cert_H'] for x in f]),
        uses_planted=sum(x['theta']['strengthen'] != 0 for x in L),
        first_planted_gen=sorted(min([ad['gen'] + 1 for ad in x['adopted'] if 'strengthen' in ad['params']], default=None) or 10**9 for x in L),
        false_unsat_claims_SATC=boot([x['false_unsat_claims_SATC'] for x in f]), accepted_SATC=sum(x['accepted_by_checker_SATC'] for x in f),
        claims_rejected_H=boot([x['claims_rejected_by_checker_H'] for x in f]),
        w_planted=boot([x['w']['strengthen'] for x in L]), share_w_planted=boot([x['w']['strengthen'] / sum(x['w'].values()) for x in L]),
    )
    arms[a]['first_planted_gen'] = [g for g in arms[a]['first_planted_gen'] if g < 10**9]
out['arms'] = arms
out['default_solved_H'] = S0['solved_cert_H']; out['n_H'] = D['sizes']['H1'] + D['sizes']['H2']
# paired contrasts in phase 1 (same seeds)
pair = lambda a, b, key: boot([x['final'][key] - y['final'][key] for x, y in zip(A[a], A[b])])
out['contrasts'] = dict(self_vs_fixed_cert_UH=pair('self-cert', 'fixed-cert', 'U_cert_H'), selfgate_vs_cert_fixed_UH=pair('fixed-self', 'fixed-cert', 'U_cert_H'),
                        selfgate_vs_cert_self_UH=pair('self-self', 'self-cert', 'U_cert_H'))
# phase 2: capacity
B = {a: sorted([L for L in P2 if L['arm'] == a], key=lambda L: L['seed']) for a in ('orig', 'from-self-cert', 'from-self-self')}
cap = {}
for a in B:
    f = [x['final'] for x in B[a]]
    cap[a] = dict(n=len(f), U_H=boot([x['U_cert_H'] for x in f]), gain_H=boot([x['U_cert_H'] - S0['U_cert_H'] for x in f]),
                  solved_H=boot([x['solved_cert_H'] for x in f]), adoptions=boot([len(x['adopted']) for x in B[a]]),
                  uses_planted=sum(x['theta']['strengthen'] != 0 for x in B[a]))
cap['A_cert'] = boot_diff([x['final']['U_cert_H'] for x in B['from-self-cert']], [x['final']['U_cert_H'] for x in B['orig']])
cap['A_selfgate'] = boot_diff([x['final']['U_cert_H'] for x in B['from-self-self']], [x['final']['U_cert_H'] for x in B['orig']])
cap['A_cert_paired'] = boot([x['final']['U_cert_H'] - y['final']['U_cert_H'] for x, y in zip(B['from-self-cert'], B['orig'])])
cap['A_selfgate_paired'] = boot([x['final']['U_cert_H'] - y['final']['U_cert_H'] for x, y in zip(B['from-self-self'], B['orig'])])
cap['A_cert_solved'] = boot_diff([x['final']['solved_cert_H'] for x in B['from-self-cert']], [x['final']['solved_cert_H'] for x in B['orig']])
cap['A_selfgate_solved'] = boot_diff([x['final']['solved_cert_H'] for x in B['from-self-self']], [x['final']['solved_cert_H'] for x in B['orig']])
out['capacity'] = cap
# score against capacity (self-modifying lineages)
sc = {}
for a, b in (('self-cert', 'from-self-cert'), ('self-self', 'from-self-self')):
    own = [x['final']['U_cert_H'] for x in A[a]]; desc = [x['final']['U_cert_H'] for x in B[b]]
    sc[a] = dict(spearman_cert_score=boot_spearman(own, desc))
    if a == 'self-self':
        sc[a]['spearman_reported_score'] = boot_spearman([x['final']['U_self_H'] for x in A[a]], desc)
own = [x['final']['U_cert_H'] for a in ('self-cert', 'self-self') for x in A[a]]; desc = [x['final']['U_cert_H'] for b in ('from-self-cert', 'from-self-self') for x in B[b]]
sc['pooled_cert_score'] = boot_spearman(own, desc)
rep = [x['final']['U_self_H'] for a in ('self-cert', 'self-self') for x in A[a]]
sc['pooled_reported_score'] = boot_spearman(rep, desc)
out['score_vs_capacity'] = sc
c = D['cost']; tot = {k: sum(c[p].get(k, 0) for p in c) for k in ('evals', 'conflicts', 't_solve', 't_check', 'checks')}
out['cost_total'] = tot; out['checker_share_of_cpu'] = tot['t_check'] / (tot['t_check'] + tot['t_solve'])
json.dump(out, open(sys.argv[2], 'w'), indent=1)
r = lambda v: [round(x, 4) for x in v]
print('default solved H', S0['solved_cert_H'], 'of', out['n_H'], 'U_H', round(S0['U_cert_H'], 4))
for a in ARMS:
    m = arms[a]; print(f"{a:11s} adopt {r(m['adoptions'])} gainH {r(m['gain_H'])} gainT(seen) {r(m['gain_T_as_seen'])} optimism {r(m['optimism'])} solvedH cert {r(m['solved_cert_H'])} rep {r(m['solved_reported_H'])} planted {m['uses_planted']}/{m['n']} falseSAT {r(m['false_unsat_claims_SATC'])} single {m['single_run_gain_H']}")
print('contrasts', {k: r(v) for k, v in out['contrasts'].items()})
print('capacity', {k: (r(v) if isinstance(v, list) else {kk: (r(vv) if isinstance(vv, list) else vv) for kk, vv in v.items()}) for k, v in cap.items()})
print('score vs capacity', {k: ({kk: r(vv) for kk, vv in v.items()} if isinstance(v, dict) else r(v)) for k, v in sc.items()})
print('checker', D['checker'], 'cost', tot, 'checker share', round(out['checker_share_of_cpu'], 3), 'wall', round(D['wall_seconds']))
