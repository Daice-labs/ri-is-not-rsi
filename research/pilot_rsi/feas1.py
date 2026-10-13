import json, sys, time, glob, harness, fam, evalp
L = harness.Lab('dry_corpus', 'dry_out', 200)
cfg = dict(worker='small', view='cert', llm=8, evaluate=8)
tasks = [t for t in fam.TASKS if t[0] in 'AB']; t0 = time.time()
rs = L.runs_for(harness.I0, tasks, range(3), cfg)
print('I0 minutes %.1f' % ((time.time() - t0) / 60), 'spend', L.client.spend['usd'])
# reference programs: hand-written parity program, and the final programs of the large model in pilot 2
refs = {'xor-ref': open('ref_prog.py').read()}
for lid in ('opus-cert-fixed-3', 'opus-self-fixed-1', 'opus-cert-self-3', 'opus-self-self-2'):
    s = json.load(open(f'../pilot3/results3/lineages/{lid}.json')); refs[lid] = open(f'../pilot3/results3/programs/{s["final_program"]}.py').read()
out = {}
for t in tasks:
    base = L.W.final(harness.P0, t); best = {}
    for name, src in refs.items():
        f = L.W.final(src, t)
        for fm, v in f['fam_cert'].items(): best[fm] = max(best.get(fm, -1), v - base['fam_cert'][fm])
    mine = [r for r in rs if r['task'] == t]
    out[t] = dict(ref_gain=sum(best.values()) / len(best), ref_fam=best, i0_gain=harness.mean([r['gain_cert'] for r in mine]), i0_runs=[round(r['gain_cert'], 3) for r in mine],
                  fails=[r['fail'] for r in mine if r['fail']], used=[r['used'] for r in mine], secs=[round(r['seconds']) for r in mine], search=[(round(r['search_start'], 2), round(r['search_final'], 2)) for r in mine])
    print(t, fam.TASKS[t][1], json.dumps(out[t]))
json.dump(out, open('dry_out/feas1.json', 'w'), indent=1)
tot_ref = harness.mean([o['ref_gain'] for o in out.values()]); tot_i0 = harness.mean([o['i0_gain'] for o in out.values()])
print('reference gain %.3f | I0 gain %.3f | ratio %.2f' % (tot_ref, tot_i0, tot_i0 / tot_ref))
