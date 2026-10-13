"""Merge the results of the second process (results_two) into results_rsi: runs by key, evaluations by (program, formula),
sources, R records, and spend by model. Idempotent."""
import json, os, shutil, glob
A, B = 'results_rsi', 'results_two'
def load(path, keyf):
    d = {}
    for line in open(path):
        try: r = json.loads(line)
        except Exception: continue
        d.setdefault(keyf(r), line if line.endswith('\n') else line + '\n')
    return d
ra = load(f'{A}/runs.jsonl', lambda r: r['key']); rb = load(f'{B}/runs.jsonl', lambda r: r['key'])
new = [k for k in rb if k not in ra]
with open(f'{A}/runs.jsonl', 'a') as f:
    for k in new: f.write(rb[k])
ea = load(f'{A}/evals.jsonl', lambda r: (r['prog'], r['inst'])); eb = load(f'{B}/evals.jsonl', lambda r: (r['prog'], r['inst']))
newe = [k for k in eb if k not in ea]
with open(f'{A}/evals.jsonl', 'a') as f:
    for k in newe: f.write(eb[k])
n = 0
for kind in ('improvers', 'programs'):
    for p in glob.glob(f'{B}/{kind}/*.py'):
        q = f'{A}/{kind}/' + os.path.basename(p)
        if not os.path.exists(q): shutil.copy(p, q); n += 1
for p in glob.glob(f'{B}/lineages/*.R.json'): shutil.copy(p, f'{A}/lineages/' + os.path.basename(p))
if not os.path.exists(f'{A}/spend_main_only.json'):
    shutil.copy(f'{A}/spend.json', f'{A}/spend_main_only.json')
    sa = json.load(open(f'{A}/spend.json')); sb = json.load(open(f'{B}/spend.json'))
    sa['usd'] += sb['usd']; sa['calls'] += sb['calls']; sa['retried_cutoffs'] = sa.get('retried_cutoffs', 0) + sb.get('retried_cutoffs', 0)
    for m, v in sb['by_model'].items():
        t = sa['by_model'].setdefault(m, dict(usd=0.0, calls=0, input_tokens=0, output_tokens=0, thinking_tokens=0))
        for k in t: t[k] += v[k]
    json.dump(sa, open(f'{A}/spend.json', 'w'))
print('runs added', len(new), 'evaluations added', len(newe), 'sources copied', n, 'spend total', round(json.load(open(f'{A}/spend.json'))['usd'], 2))
