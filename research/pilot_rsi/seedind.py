"""Pilot 3 extension X1: independent seed samples. For each of the 20 lineages of the main configuration (certified gate),
48 new runs of the seed improver on the test tasks (4 tasks x 12 repetitions), so that every lineage is compared with its own
seed sample. Block j uses repetitions 5000 + 100 j .. + 11; blocks 0-5 belong to lineages 1-6 of the first run, blocks 6-19 to
lineages 1-14 of the confirmation run. Usage: python3 seedind.py corpus results_seedind <cap_usd>"""
import sys, os, json, time
from concurrent.futures import ThreadPoolExecutor
import harness, meta
corpus, out, cap = sys.argv[1], sys.argv[2], float(sys.argv[3])
lab = harness.Lab(corpus, out, cap, 96); cfg = meta.run_cfg('two', 'cert'); T0 = time.time()
def block(j):
    rs = lab.runs_for(harness.I0, meta.C_TASKS, range(5000 + 100 * j, 5000 + 100 * j + 12), cfg)
    print(f'[{(time.time() - T0) / 60:6.1f} min] {lab.client.spend["usd"]:7.2f} USD | block {j} gain %.4f fails {sum(bool(r["fail"]) for r in rs)}' % harness.mean([r['gain_cert'] for r in rs]), flush=True); return rs
with ThreadPoolExecutor(20) as ex: list(ex.map(block, range(20)))
json.dump(dict(evalp=harness.evalp.STATS, minutes=(time.time() - T0) / 60, spend=lab.client.spend), open(os.path.join(out, f'runstats_{int(time.time())}.json'), 'w'))
print('finished seedind', flush=True)
