import json, sys, time, re, harness
from concurrent.futures import ThreadPoolExecutor
L = harness.Lab('dry_corpus', 'dry_probe', 200)
ns = {}; exec(harness.I0, ns)
def one(args):
    eff, task, k = args
    W = L.W; start = W.evaluate(harness.P0, task, 'cert'); text = W.text(task, 'cert')
    p = "\n".join([text, "", "CURRENT VERSION (score %.3f)" % start["score"], "```python", harness.P0.rstrip(), "```", "", "REPORT FOR THE CURRENT VERSION", start["report"], "", "HISTORY", "(first proposal)", "",
                   "Write an improved version. Reply with a short explanation (at most 6 lines), then the complete new source in one ```python block. The first line of the source must be a comment that says what this version changes."])
    txt, rec = L.client.call('claude-haiku-5-5', p, f'probe/{eff}/{task}/{k}')
    src = ns['extract'](txt, 'transform'); r = W.evaluate(src, task, 'cert') if src else dict(score=-1)
    return eff, task, rec['usage']['output_tokens'], round(rec['seconds']), rec['stop'], round(r['score'] - start['score'], 3)
for eff in ('low', 'medium', None):
    harness.EFFORT['claude-haiku-5-5'] = eff
    with ThreadPoolExecutor(8) as ex: rs = list(ex.map(one, [(eff, t, k) for t in ('A1', 'A2', 'B1', 'B2') for k in range(2)]))
    toks = sorted(r[2] for r in rs)
    print(eff, 'tokens median', toks[len(toks) // 2], 'max', toks[-1], '| seconds', [r[3] for r in rs], '| stops', [r[4] for r in rs if r[4] != 'end_turn'], '| first-proposal gain on search', [r[5] for r in rs], flush=True)
print(L.client.spend['usd'])
