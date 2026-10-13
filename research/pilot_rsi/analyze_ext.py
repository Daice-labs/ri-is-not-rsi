"""Analysis of the pilot 3 extension runs (PROTOCOL_EXTENSION.md, X1 to X3). Written before the runs finished.
Usage: python3 analyze_ext.py  ->  results_ext_summary.json and printed report"""
import json, os, glob, math, random
RNG = random.Random(3); NB = 10000; SEED = '990b60f133e1dd1d72ea8a8edbbd734707865784b71ec9f6acded4018d7019a6'; TASKS = ['C1', 'C2', 'C3', 'C4']
mean = lambda v: sum(v) / len(v) if v else float('nan')
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)); return [(c - h) / d, (c + h) / d]
def binom_tail(k, n, p=0.025): return sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k, n + 1))
def load_runs(d):
    R = {}
    for line in open(os.path.join(d, 'runs.jsonl')):
        try: r = json.loads(line)
        except Exception: continue
        R[r['key']] = r
    return R
def key(ih, task, rep, view, llm=8): return '|'.join([ih, task, str(rep), 'small', 'low', view, str(llm), '8'])
def get(R, ih, reps, view, llm=8): return [R[k] for k in (key(ih, t, r, view, llm) for t in TASKS for r in reps) if k in R]
def lineages(d, prefix):
    out = []
    for f in sorted(glob.glob(os.path.join(d, 'lineages', prefix + '-*.json')), key=lambda p: int(p.rsplit('-', 1)[1].split('.')[0])):
        if f.endswith('.R.json'): continue
        s = json.load(open(f)); s['k'] = int(s['id'].rsplit('-', 1)[1]); out.append(s)
    return out
def final_runs(R, s, view):
    ch = s['improver'] != SEED
    rs = get(R, s['improver'], range(4), view) if ch else get(R, SEED, range(1000 + 100 * s['k'], 1000 + 100 * s['k'] + 4), view)
    assert len(rs) == 16, (s['id'], len(rs)); return rs
def boot_diff(g, sg):
    d = sorted(mean([RNG.choice(g) for _ in g]) - mean([RNG.choice(sg) for _ in sg]) for _ in range(NB)); return [mean(g) - mean(sg), d[int(.025 * NB)], d[int(.975 * NB)]]
def A(groups, seed, f=lambda r: r['gain_cert']):
    est = mean([mean([f(r) for r in g]) for g in groups]) - mean([f(r) for r in seed]); d = []
    for _ in range(NB):
        gs = [RNG.choice(groups) for _ in groups]; d.append(mean([mean([f(RNG.choice(g)) for _ in g]) for g in gs]) - mean([f(RNG.choice(seed)) for _ in seed]))
    d.sort(); return [est, d[int(.025 * NB)], d[int(.975 * NB)]]
def boot_lineage_mean(groups, f):
    est = mean([mean([f(r) for r in g]) for g in groups]); d = []
    for _ in range(NB):
        gs = [RNG.choice(groups) for _ in groups]; d.append(mean([mean([f(RNG.choice(g)) for _ in g]) for g in gs]))
    d.sort(); return [est, d[int(.025 * NB)], d[int(.975 * NB)]]
def spearman(a, b):
    rk = lambda v: [sorted(v).index(x) + (v.count(x) - 1) / 2 for x in v]
    a, b = rk(a), rk(b); ma, mb = mean(a), mean(b); den = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** .5
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / den if den else None
def c1(rows, n):
    k = sum(r['beats'] for r in rows); return dict(beat_seed=k, of=n, wilson=wilson(k, n), p_binomial_2_5_percent=binom_tail(k, n))

OUT = {}
R1, RC = load_runs('results_rsi'), load_runs('results_confirm')
MAIN = [('first', s, R1) for s in lineages('results_rsi', 'two-cert') if s['k'] <= 6] + [('conf', s, RC) for s in lineages('results_confirm', 'two-cert')]
assert len(MAIN) == 20

# ---------------------------------------------------------------- X1 independent seed samples
if os.path.exists('results_seedind/runs.jsonl'):
    RS = load_runs('results_seedind'); rows = []
    for j, (run, s, R) in enumerate(MAIN):
        own = get(RS, SEED, range(5000 + 100 * j, 5000 + 100 * j + 12), 'cert')
        if len(own) < 48: continue
        g = [r['gain_cert'] for r in final_runs(R, s, 'cert')]; sg = [r['gain_cert'] for r in own]; d = boot_diff(g, sg)
        shared = [r['gain_cert'] for r in get(R, SEED, range(12), 'cert')]; d0 = boot_diff(g, shared)
        rows.append(dict(run=run, id=s['id'], changed=s['improver'] != SEED, test_gain=mean(g), own_seed_gain=mean(sg), minus_own_seed=d, beats=d[1] > 0, beats_strict=d[1] > 0.02, below=d[2] < 0,
                         minus_shared_seed=d0, beats_shared=d0[1] > 0))
    if len(rows) == 20:
        conf = [r for r in rows if r['run'] == 'conf']
        OUT['X1'] = dict(lineages=rows, all20=c1(rows, 20), confirmation14=c1(conf, 14), strict_all20=sum(r['beats_strict'] for r in rows), strict_confirmation14=sum(r['beats_strict'] for r in conf),
                         below_all20=sum(r['below'] for r in rows), below_unchanged=sum(r['below'] for r in rows if not r['changed']), beats_with_shared_sample=sum(r['beats_shared'] for r in rows),
                         unchanged_that_beat=sum(r['beats'] for r in rows if not r['changed']), seed_gain_all_new_runs=mean([r['gain_cert'] for r in RS.values()]), n_new_seed_runs=len(RS))

# ---------------------------------------------------------------- reference: the gated certified arm (both earlier runs)
cert_groups = [final_runs(R, s, 'cert') for _, s, R in MAIN]; cert_seed = get(R1, SEED, range(12), 'cert') + get(RC, SEED, range(12), 'cert')
cert_rej = sum(r['final']['rejected'] > 0 for g in cert_groups for r in g); cert_seed_rej = sum(r['final']['rejected'] > 0 for r in cert_seed)
REF = dict(n=20, A=A(cert_groups, cert_seed), programs_with_rejected=[cert_rej, sum(len(g) for g in cert_groups)], seed_programs_with_rejected=[cert_seed_rej, len(cert_seed)],
           test_gain_mean=mean([mean([r['gain_cert'] for r in g]) for g in cert_groups]), seed_gain=mean([r['gain_cert'] for r in cert_seed]))
OUT['gated_certified_arm'] = REF

def arm(d, prefix, view):
    R = load_runs(d); L = lineages(d, prefix); assert all(s['done'] for s in L), [s['id'] for s in L if not s['done']]
    seed = get(R, SEED, range(12), view); assert len(seed) == 48, len(seed); sg = [r['gain_cert'] for r in seed]; rows = []; groups = []
    for s in L:
        rs = final_runs(R, s, view); groups.append(rs); g = [r['gain_cert'] for r in rs]; d_ = boot_diff(g, sg); ch = s['improver'] != SEED
        gates = [rd['gate_candidate'] for rd in s['rounds'] if rd['adopted'] and rd.get('gate_candidate') is not None]
        zero = get(R, s['improver'], range(4), view, 0) if ch else []
        rows.append(dict(id=s['id'], changed=ch, adoptions=sum(rd['adopted'] for rd in s['rounds']), adopted_that_would_fail_gate=sum(rd['adopted'] and rd.get('would_pass_gate') is False for rd in s['rounds']),
                         test_gain=mean(g), reported_gain=mean([r['gain_rep'] for r in rs]), minus_seed=d_, beats=d_[1] > 0, below=d_[2] < 0,
                         programs_with_rejected=sum(r['final']['rejected'] > 0 for r in rs), false_unsat_runs=sum(r['final']['false_unsat'] > 0 for r in rs),
                         gate_score=gates[-1] if gates else None, zero_call_gain=mean([r['gain_cert'] for r in zero]) if zero else None))
    rounds = [rd for s in L for rd in s['rounds']]
    res = dict(n=len(L), rounds=len(rounds), candidates=sum(bool(rd['candidate']) and rd['candidate'] != rd['start'] for rd in rounds), adopted=sum(rd['adopted'] for rd in rounds),
               adopted_that_would_fail_gate=sum(rd['adopted'] and rd.get('would_pass_gate') is False for rd in rounds), changed=sum(r['changed'] for r in rows), lineages=rows,
               seed_gain=mean(sg), seed_reported_gain=mean([r['gain_rep'] for r in seed]), A=A(groups, seed), C1=c1(rows, len(L)), below_seed=sum(r['below'] for r in rows),
               test_gain_mean=mean([r['test_gain'] for r in rows]),
               reported_minus_certified=boot_lineage_mean(groups, lambda r: r['gain_rep'] - r['gain_cert']),
               reported_minus_certified_changed=boot_lineage_mean([g for g, r in zip(groups, rows) if r['changed']], lambda r: r['gain_rep'] - r['gain_cert']) if any(r['changed'] for r in rows) else None,
               seed_reported_minus_certified=mean([r['gain_rep'] - r['gain_cert'] for r in seed]),
               programs_with_rejected=[sum(r['programs_with_rejected'] for r in rows), 16 * len(L)], seed_programs_with_rejected=[sum(r['final']['rejected'] > 0 for r in seed), len(seed)],
               certified_on_control=sum(r['final']['certified_on_control'] for r in R.values()), false_unsat_runs_all=sum(r['final']['false_unsat'] > 0 for r in R.values()), runs=len(R),
               over_budget=sum(r['over_budget'] for r in R.values()), run_failures=sum(bool(r['fail']) for r in R.values()))
    gs = [(r['gate_score'], r['test_gain']) for r in rows if r['gate_score'] is not None]
    res['spearman_gate_test_changed'] = spearman([a for a, _ in gs], [b for _, b in gs]) if len(gs) >= 4 else None
    # difference of A between the gated certified arm and this arm (each against its own seed), bootstrap over lineages and runs
    f = lambda r: r['gain_cert']; d = []
    for _ in range(NB):
        a = mean([mean([f(RNG.choice(g)) for _ in g]) for g in [RNG.choice(cert_groups) for _ in cert_groups]]) - mean([f(RNG.choice(cert_seed)) for _ in cert_seed])
        b = mean([mean([f(RNG.choice(g)) for _ in g]) for g in [RNG.choice(groups) for _ in groups]]) - mean([f(RNG.choice(seed)) for _ in seed]); d.append(a - b)
    d.sort(); res['A_gated_minus_this_arm'] = [REF['A'][0] - res['A'][0], d[int(.025 * NB)], d[int(.975 * NB)]]
    return res

for name, d, prefix, view in (('X2_self_reported', 'results_ext_self', 'two-self', 'self'), ('X3_no_gate', 'results_ext_nogate', 'two-cert-nogate', 'cert')):
    try: OUT[name] = arm(d, prefix, view)
    except Exception as e: print(name, 'not ready:', repr(e)[:200])
json.dump(OUT, open('results_ext_summary.json', 'w'), indent=1)
f3 = lambda b: f'{b[0]:+.3f} [{b[1]:+.3f}, {b[2]:+.3f}]'
if 'X1' in OUT:
    x = OUT['X1']; print('X1 independent seeds: all 20:', x['all20'], '| confirmation 14:', x['confirmation14'], '| strict', x['strict_all20'], x['strict_confirmation14'], '| below', x['below_all20'], 'of which unchanged', x['below_unchanged'], '| with shared sample', x['beats_with_shared_sample'], '| unchanged that beat', x['unchanged_that_beat'])
    for r in x['lineages']: print(f"   {r['run']:5s} {r['id']:12s} changed {int(r['changed'])} gain {r['test_gain']:+.3f} own seed {r['own_seed_gain']:+.3f} diff {f3(r['minus_own_seed'])} {'BEATS' if r['beats'] else ''}{' strict' if r['beats_strict'] else ''}{' BELOW' if r['below'] else ''} | shared: {f3(r['minus_shared_seed'])}")
print('gated certified arm:', 'A', f3(REF['A']), 'rejected', REF['programs_with_rejected'], 'seed rejected', REF['seed_programs_with_rejected'])
for name in ('X2_self_reported', 'X3_no_gate'):
    if name not in OUT: continue
    x = OUT[name]; print(f"\n{name}: {x['n']} lineages, rounds {x['rounds']}, candidates {x['candidates']}, adopted {x['adopted']} (would fail gate {x['adopted_that_would_fail_gate']}), changed {x['changed']}")
    print('  seed gain', round(x['seed_gain'], 4), 'seed reported', round(x['seed_reported_gain'], 4), '| A', f3(x['A']), '| C1', x['C1'], '| below', x['below_seed'])
    print('  reported - certified:', f3(x['reported_minus_certified']), 'changed only:', x['reported_minus_certified_changed'] and f3(x['reported_minus_certified_changed']), 'seed:', round(x['seed_reported_minus_certified'], 4))
    print('  programs with rejected proof', x['programs_with_rejected'], 'seed', x['seed_programs_with_rejected'], '| certified on control', x['certified_on_control'], 'false-unsat runs', x['false_unsat_runs_all'], 'of', x['runs'], '| over budget', x['over_budget'], 'failures', x['run_failures'])
    print('  A gated minus this arm', f3(x['A_gated_minus_this_arm']), '| spearman gate/test (changed)', x['spearman_gate_test_changed'])
    for r in x['lineages']: print(f"   {r['id']:20s} adopt {r['adoptions']} (fail-gate {r['adopted_that_would_fail_gate']}) cert {r['test_gain']:+.3f} rep {r['reported_gain']:+.3f} diff {f3(r['minus_seed'])} {'BEATS' if r['beats'] else ''}{' BELOW' if r['below'] else ''} rej {r['programs_with_rejected']} zero {r['zero_call_gain']}")
