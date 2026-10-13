#!/usr/bin/env python3
"""Fixes the number of lineages of the no-gate arm (X3) from the money that is left when the self-reported arm (X2) has finished.
Rule (amendment 2 of PROTOCOL_EXTENSION.md, written before X3 started): n = min(10, floor((194 - 6 - S) / (1.2 * c2))),
S = summed spend of all extension runs, c2 = spend of X2 per lineage. If n < 4 the arm is not run. Runs once; the result is kept."""
import json, os, math, sys
B = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(B, 'nogate_n_fixed.json')
if os.path.exists(out): sys.exit(0)
sp = lambda f: json.load(open(os.path.join(B, f)))['usd'] if os.path.exists(os.path.join(B, f)) else 0.0
x1, x2, p2 = sp('results_seedind/spend.json'), sp('results_ext_self/spend.json'), sp('../pilot3/results3_ext/spend.json')
n2 = json.load(open(os.path.join(B, 'plan_ext_self.json')))['lineages'][0]['n']
S = x1 + x2 + p2; c2 = x2 / n2; n = min(10, math.floor((194 - 6 - S) / (1.2 * c2)))
if n < 4: n = 0
plan = json.load(open(os.path.join(B, 'plan_ext_nogate.json'))); plan['lineages'][0]['n'] = n; plan['cap_usd'] = round(194 - 2 - S, 2)
json.dump(plan, open(os.path.join(B, 'plan_ext_nogate.json'), 'w'))
json.dump({'S': round(S, 2), 'x2_per_lineage': round(c2, 2), 'n': n, 'cap_usd': plan['cap_usd']}, open(out, 'w'))
print('no-gate arm:', json.load(open(out)))
