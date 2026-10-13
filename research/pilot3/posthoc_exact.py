"""Post hoc (written 2026-10-10): exact percentile bootstrap interval of the capacity advantage A of the large model in
pilot 2 (frozen evolved notes, 6 lineages, against the empty note, 3 lineages), by enumerating all resamples. The frozen
analysis (analyze3.py) used 10,000 random resamples; with groups this small the distribution is discrete.
Usage: python3 posthoc_exact.py -> results3/posthoc_exact.json"""
import json, itertools, collections
S = json.load(open('results3/summary3.json'))['O4']['opus']
ev = S['cert']['values'] + S['self']['values']; n0 = S['N0']['values']; assert len(ev) == 6 and len(n0) == 3
de = collections.Counter(round(sum(c) / 6, 12) for c in itertools.product(ev, repeat=6)); d0 = collections.Counter(round(sum(c) / 3, 12) for c in itertools.product(n0, repeat=3))
dist = collections.Counter()
for a, wa in de.items():
    for b, wb in d0.items(): dist[round(a - b, 10)] += wa * wb
tot = sum(dist.values()); assert tot == 6 ** 6 * 3 ** 3
def q(p):
    acc = 0
    for v in sorted(dist):
        acc += dist[v]
        if acc > p * tot: return v
est = sum(ev) / 6 - sum(n0) / 3
OUT = dict(A=est, exact_interval=[q(.025), q(.975)], frozen_analysis=S['A_all_evolved'], resamples=tot, share_at_or_below_zero=sum(w for v, w in dist.items() if v <= 0) / tot)
json.dump(OUT, open('results3/posthoc_exact.json', 'w'), indent=1); print(OUT)
