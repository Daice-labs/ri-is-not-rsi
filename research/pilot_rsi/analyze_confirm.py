"""Confirmation analysis of pilot 3 (PROTOCOL_CONFIRMATION.md). Usage: python3 analyze_confirm.py <confirm outdir> [<first-run outdir>]"""
import sys, os, json, glob, random, math, itertools
import harness, fam, meta
from harness import sha, mean

RNG = random.Random(1); NB = 10000; I0H = sha(harness.I0); C = meta.C_TASKS; CFG = meta.run_cfg('two', 'cert'); CFG0 = meta.run_cfg('two', 'cert', llm=0); c = meta.CONFIG['two']
def pct(v, q): v = sorted(v); return v[min(len(v) - 1, int(q * len(v)))]
def key(ih, task, rep, cfg): return '|'.join([ih, task, str(rep), cfg['worker'], cfg['effort'], cfg['view'], str(cfg['llm']), str(cfg['evaluate'])])
near = lambda r: mean([v for f, v in r['fam_gain_cert'].items() if f in fam.NEAR]); far = lambda r: mean([v for f, v in r['fam_gain_cert'].items() if f in fam.FAR])


def load(out):
    runs = {}
    for line in open(os.path.join(out, 'runs.jsonl')):
        try: r = json.loads(line); runs[r['key']] = r
        except Exception: pass
    get = lambda ih, reps, cfg=CFG: [runs[k] for k in (key(ih, t, r, cfg) for t in C for r in reps) if k in runs]
    seed = get(I0H, range(c['i0_c_reps'])); L = []
    for f in sorted(glob.glob(os.path.join(out, 'lineages', 'two-cert-*.json')), key=lambda p: int(p.rsplit('-', 1)[1].split('.')[0])):
        if f.endswith('.R.json'): continue
        s = json.load(open(f)); k = int(s['id'].rsplit('-', 1)[1]); assert s['done'], s['id']
        changed = s['improver'] != I0H
        rs = get(s['improver'], range(c['c_reps'])) if changed else get(I0H, range(1000 + 100 * k, 1000 + 100 * k + c['c_reps']))
        assert len(rs) == 16, (s['id'], len(rs))
        gate = [rd['gate_candidate'] for rd in s['rounds'] if rd['adopted']]; gate_seed = [rd['gate_current'] for rd in s['rounds'] if 'gate_current' in rd]
        L.append(dict(id=s['id'], k=k, changed=changed, adoptions=sum(rd['adopted'] for rd in s['rounds']), runs=rs, gate=gate[-1] if gate else None, gate_seed=gate_seed[0] if gate_seed else None,
                      zero=get(s['improver'], range(c['c_reps']), CFG0) if changed else []))
    gs = [l['gate_seed'] for l in L if l['gate_seed'] is not None and l['adoptions'] == 0] + [l['gate_seed'] for l in L if l['gate_seed'] is not None]
    for l in L:
        if l['gate'] is None: l['gate'] = gs[0] if gs else 0.0
    return seed, L


def analyse(seed, L, label):
    sg = [r['gain_cert'] for r in seed]; R = dict(label=label, n=len(L), seed_runs=len(seed), seed_gain=mean(sg), lineages=[])
    for l in L:
        g = [r['gain_cert'] for r in l['runs']]
        d = sorted(mean([RNG.choice(g) for _ in g]) - mean([RNG.choice(sg) for _ in sg]) for _ in range(NB))
        l['gain'] = mean(g); l['diff'] = [mean(g) - mean(sg), d[int(.025 * NB)], d[int(.975 * NB)]]; l['beats'] = d[int(.025 * NB)] > 0
        R['lineages'].append(dict(id=l['id'], changed=l['changed'], adoptions=l['adoptions'], gate=l['gate'], test_gain=l['gain'], minus_seed=l['diff'], beats_seed=l['beats'],
                                  zero_call_gain=mean([r['gain_cert'] for r in l['zero']]) if l['zero'] else None, near=mean([near(r) for r in l['runs']]), far=mean([far(r) for r in l['runs']])))
    n = len(L); k = sum(l['beats'] for l in L); p = k / n; z = 1.96
    lo = (p + z * z / (2 * n) - z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n); hi = (p + z * z / (2 * n) + z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)
    R['C1'] = dict(beat_seed=k, of=n, wilson=[lo, hi], p_if_chance_2_5_percent=sum(math.comb(n, j) * .025 ** j * .975 ** (n - j) for j in range(k, n + 1)), changed=sum(l['changed'] for l in L))
    def A(f, groups):
        est = mean([mean([f(r) for r in g]) for g in groups]) - mean([f(r) for r in seed]); d = []
        for _ in range(NB):
            gs = [RNG.choice(groups) for _ in groups]; d.append(mean([mean([f(RNG.choice(g)) for _ in g]) for g in gs]) - mean([f(RNG.choice(seed)) for _ in seed]))
        return [est, pct(d, .025), pct(d, .975)]
    groups = [l['runs'] for l in L]; zs = [mean([r['gain_cert'] for r in l['zero']]) for l in L if l['zero']]
    R['C2'] = dict(A=A(lambda r: r['gain_cert'], groups), near=A(near, groups), far=A(far, groups), zero_call_gain_changed=mean(zs) if zs else None, zero_call_lineages=len(zs))
    # C3: selection by the gate in groups of 6 (closed form over all groups)
    def select_stats(ls, m=6):
        n = len(ls)
        if n < m: return None
        order = sorted(ls, key=lambda l: (-l['gate'], l['k'])); tot = math.comb(n, m)
        w = [math.comb(n - 1 - r, m - 1) / tot for r in range(n)]                       # probability that the lineage of gate rank r is the selected one
        sel = sum(wi * l['gain'] for wi, l in zip(w, order)); sel_beats = sum(wi * l['beats'] for wi, l in zip(w, order))
        byg = sorted(ls, key=lambda l: -l['gain']); best = sum(wi * l['gain'] for wi, l in zip(w, byg))
        return sel, mean([l['gain'] for l in ls]), best, sel_beats
    st = select_stats(L)
    if st:
        d = []
        for _ in range(NB):
            bs = [dict(RNG.choice(L)) for _ in L]
            for i, b in enumerate(bs): b['k'] = i
            d.append(select_stats(bs)[0] - mean([RNG.choice(sg) for _ in sg]))
        rk = lambda v: [sorted(v).index(x) + (v.count(x) - 1) / 2 for x in v]
        a, b = rk([l['gate'] for l in L]), rk([l['gain'] for l in L]); ma, mb = mean(a), mean(b)
        den = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** .5
        R['C3'] = dict(group_size=6, selected_minus_seed=[st[0] - mean(sg), pct(d, .025), pct(d, .975)], random_minus_seed=st[1] - mean(sg), best_minus_seed=st[2] - mean(sg),
                       share_selected_beats_seed=st[3], spearman_gate_test=sum((x - ma) * (y - mb) for x, y in zip(a, b)) / den if den else None)
    return R


out = sys.argv[1]; seed, L = load(out); RES = dict(confirmation=analyse(seed, L, 'confirmation run, 14 new lineages'))
if len(sys.argv) > 2:
    seed1, L1 = load(sys.argv[2]); L1 = [l for l in L1 if l['k'] <= 6]
    for l in L: l['k'] += 100
    RES['pooled'] = analyse(seed1 + seed, L1 + L, 'pooled, both runs (secondary)')
    RES['first_run'] = analyse(seed1, L1, 'first run, 6 lineages (already reported)')
json.dump(RES, open(os.path.join(out, 'summary_confirm.json'), 'w'), indent=1)
f3 = lambda b: f'{b[0]:+.3f} [{b[1]:+.3f}, {b[2]:+.3f}]'
for name, R in RES.items():
    print(f'\n== {R["label"]}: {R["n"]} lineages; seed gain {R["seed_gain"]:+.3f} ({R["seed_runs"]} runs)')
    for l in R['lineages']: print(f'  {l["id"]:13s} adoptions {l["adoptions"]} gate {l["gate"]:.3f} test {l["test_gain"]:+.3f} minus seed {f3(l["minus_seed"])} {"BEATS SEED" if l["beats_seed"] else ""} zero-call {l["zero_call_gain"] if l["zero_call_gain"] is None else round(l["zero_call_gain"], 3)} near {l["near"]:+.2f} far {l["far"]:+.2f}')
    c1 = R['C1']; print(f'  C1 lineages that beat the seed: {c1["beat_seed"]} of {c1["of"]} (Wilson {c1["wilson"][0]:.2f} to {c1["wilson"][1]:.2f}); changed {c1["changed"]}; probability under 2.5% chance each: {c1["p_if_chance_2_5_percent"]:.2g}')
    c2 = R['C2']; print(f'  C2 A {f3(c2["A"])} | near {f3(c2["near"])} | far {f3(c2["far"])} | zero-call gain of changed lineages {c2["zero_call_gain_changed"]}')
    if 'C3' in R: c3 = R['C3']; print(f'  C3 gate-selected lineage in groups of 6: minus seed {f3(c3["selected_minus_seed"])}; random lineage {c3["random_minus_seed"]:+.3f}; best lineage {c3["best_minus_seed"]:+.3f}; selected one beats the seed in {c3["share_selected_beats_seed"]:.0%} of groups; Spearman gate/test {c3["spearman_gate_test"]:.2f}')
