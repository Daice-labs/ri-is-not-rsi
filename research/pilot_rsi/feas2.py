import json, sys, time, harness, fam
out = sys.argv[1]; L = harness.Lab('dry_corpus', out, 200, concurrency=64)
cfg = dict(worker='small', view='cert', llm=8, evaluate=8)
tasks = [t for t in fam.TASKS if t[0] in 'AB']; reps = range(int(sys.argv[2])); t0 = time.time()
IREF = open('iref.py').read()
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(2) as ex:
    f0 = ex.submit(L.runs_for, harness.I0, tasks, reps, cfg); f1 = ex.submit(L.runs_for, IREF, tasks, reps, cfg); r0, r1 = f0.result(), f1.result()
print('minutes %.1f' % ((time.time() - t0) / 60), 'spend', round(L.client.spend['usd'], 2), 'cutoffs retried', L.client.spend['retried_cutoffs'])
refs = {'xor-ref': open('ref_prog.py').read()}
for lid in ('opus-cert-fixed-3', 'opus-self-fixed-1', 'opus-cert-self-3', 'opus-self-self-2'):
    s = json.load(open(f'../pilot3/results3/lineages/{lid}.json')); refs[lid] = open(f'../pilot3/results3/programs/{s["final_program"]}.py').read()
tot = dict(ref=[], i0=[], iref=[])
for t in tasks:
    base = L.W.final(harness.P0, t); best = {}
    for name, src in refs.items():
        f = L.W.final(src, t)
        for fm, v in f['fam_cert'].items(): best[fm] = max(best.get(fm, -1), v - base['fam_cert'][fm])
    a = [r for r in r0 if r['task'] == t]; b = [r for r in r1 if r['task'] == t]; rg = sum(best.values()) / len(best)
    tot['ref'].append(rg); tot['i0'] += [r['gain_cert'] for r in a]; tot['iref'] += [r['gain_cert'] for r in b]
    print(t, fam.TASKS[t][1], 'reference %.2f' % rg, {k: round(v, 2) for k, v in best.items()}, '| I0', [round(r['gain_cert'], 2) for r in a], '| hand-written', [round(r['gain_cert'], 2) for r in b],
          '| fails', [r['fail'][-80:] for r in a + b if r['fail']], '| secs', [round(r['seconds']) for r in a + b], '| rejected/false', sum(r['final']['rejected'] for r in a + b), sum(r['final']['false_unsat'] for r in a + b))
m = harness.mean
print('reference %.3f | I0 %.3f (ratio %.2f) | hand-written improver %.3f (ratio %.2f) | usd per run %.3f' % (m(tot['ref']), m(tot['i0']), m(tot['i0']) / m(tot['ref']), m(tot['iref']), m(tot['iref']) / m(tot['ref']), m([r['usd'] for r in r0 + r1])))
import random
rng = random.Random(1); d = []
for _ in range(10000): d.append(m([rng.choice(tot['iref']) for _ in tot['iref']]) - m([rng.choice(tot['i0']) for _ in tot['i0']]))
d.sort(); print('hand-written minus I0: %.3f [%.3f, %.3f]' % (m(tot['iref']) - m(tot['i0']), d[250], d[9750]))
