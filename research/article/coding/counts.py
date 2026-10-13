import json, math
from collections import Counter
d = json.load(open('final.json')); R = d['records']
def wil(k, n, z=1.959964):
    p = k / n; den = 1 + z*z/n; c = (p + z*z/(2*n)) / den; h = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / den
    return f'{k}/{n} = {100*p:.0f}% (95% CI {100*(c-h):.0f} to {100*(c+h):.0f}%)'
N = len(R); print('N', N, 'new', sum(r['new'] for r in R))
for k in ['level', 'fam', 'year', 'proposer', 'sandbox', 'iso', 'tamper', 'heldout', 'capacity', 'cost']:
    print(k, dict(sorted(Counter(r[k] for r in R).items(), key=lambda x: str(x[0]))))
print('weights updated', [r['name'] for r in R if r.get('weights')])
print('rep', wil(sum(r['rep'] for r in R), N))
print('iso Full', [f"{r['name']} ({r['year']})" for r in R if r['iso'] == 'Full'])
print('iso Partial', [f"{r['name']} ({r['year']})" for r in R if r['iso'] == 'Partial'])
print('tamper', [f"{r['name']} ({r['year']})" for r in R if r['tamper'] == 'Yes'])
print('sandbox', [r['name'] for r in R if r['sandbox'] == 'Yes'])
print('capacity Direct', [r['name'] for r in R if r['capacity'] == 'Direct'], 'Ablation', [r['name'] for r in R if r['capacity'] == 'Ablation'])
L3 = [r for r in R if r['level'] in ('3', '3p')]; L2 = [r for r in R if r['level'] in ('1', '2')]
print('L3 n', len(L3), 'full', [r['name'] for r in L3 if r['level'] == '3'])
print('L3 capacity', Counter(r['capacity'] for r in L3), 'L3 names none', [r['name'] for r in L3 if r['capacity'] == 'None'])
print('tamper by level: L3', wil(sum(r['tamper'] == 'Yes' for r in L3), len(L3)), '| L1-2', wil(sum(r['tamper'] == 'Yes' for r in L2), len(L2)))
for y0, y1 in ((2023, 2024), (2025, 2025), (2026, 2026)):
    S = [r for r in R if y0 <= r['year'] <= y1]
    print(y0, y1, 'n', len(S), 'iso any', wil(sum(r['iso'] != 'None' for r in S), len(S)), '| Full', sum(r['iso'] == 'Full' for r in S), '| tamper', sum(r['tamper'] == 'Yes' for r in S), '| sandbox', sum(r['sandbox'] == 'Yes' for r in S), '| rep', sum(r['rep'] for r in S))
print('iso any', wil(sum(r['iso'] != 'None' for r in R), N)); print('iso full', wil(sum(r['iso'] == 'Full' for r in R), N)); print('tamper', wil(sum(r['tamper'] == 'Yes' for r in R), N)); print('sandbox', wil(sum(r['sandbox'] == 'Yes' for r in R), N))
print('heldout yes', wil(sum(r['heldout'] == 'Yes' for r in R), N)); print('cost', wil(sum(r['cost'] == 'Yes' for r in R), N))
print('rep names', [f"{r['name']}: {r['runs']}" for r in R if r['rep']])
print('L3 rep', sum(r['rep'] for r in L3), len(L3))
print('agreement', d['agreement'])
