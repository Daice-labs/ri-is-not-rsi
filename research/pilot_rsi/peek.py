import json, glob
for f in sorted(glob.glob('results_rsi/lineages/*.json')):
    if f.endswith('.R.json'): continue
    s = json.load(open(f))
    print(s['id'], 'adopted', [r['adopted'] for r in s['rounds']], 'gate', [(round(r.get('gate_current', 9), 2), round(r.get('gate_candidate', 9), 2)) for r in s['rounds']],
          'A-evals', [[round(e['score'], 2) for e in r['evals']] for r in s['rounds']], 'fail', [bool(r['fail']) for r in s['rounds']], 'err', s['error'])
