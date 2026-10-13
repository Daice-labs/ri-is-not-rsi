# Seed improver with the large model in both roles, budget 1 call / 1 evaluation, on dry A and B tasks (1 run each).
import json, sys, time, harness, fam, meta
L = harness.Lab('dry_corpus', 'dry_large', 450, concurrency=32); cfg = meta.run_cfg('large', 'cert')
tasks = [t for t in fam.TASKS if t[0] in 'AB']; t0 = time.time(); rs = L.runs_for(harness.I0, tasks, range(1), cfg)
refs = {'xor-ref': open('ref_prog.py').read()}
for lid in ('opus-cert-fixed-3', 'opus-self-fixed-1', 'opus-cert-self-3', 'opus-self-self-2'):
    s = json.load(open(f'../pilot3/results3/lineages/{lid}.json')); refs[lid] = open(f'../pilot3/results3/programs/{s["final_program"]}.py').read()
ref = []
for t, r in zip(tasks, rs):
    base = L.W.final(harness.P0, t); best = {}
    for name, src in refs.items():
        f = L.W.final(src, t)
        for fm, v in f['fam_cert'].items(): best[fm] = max(best.get(fm, -1), v - base['fam_cert'][fm])
    ref.append(sum(best.values()) / len(best))
    print(t, fam.TASKS[t][1], 'reference %.2f' % ref[-1], 'seed gain %.2f' % r['gain_cert'], {k: round(v, 2) for k, v in r['fam_gain_cert'].items()}, 'secs %d' % r['seconds'], 'usd %.2f' % r['usd'], 'fail', r['fail'])
m = harness.mean; print('reference %.3f | seed %.3f | ratio %.2f | minutes %.1f | spend %.2f' % (m(ref), m([r['gain_cert'] for r in rs]), m([r['gain_cert'] for r in rs]) / m(ref), (time.time() - t0) / 60, L.client.spend['usd']))
