import json, os, sys
from concurrent.futures import ThreadPoolExecutor
import evalp, loop3
out = 'dry_opus'; os.makedirs(out + '/lineages', exist_ok=True); os.makedirs(out + '/programs', exist_ok=True)
C = json.load(open('dry_corpus/corpus.json')); T = [x for x in C if x['split'] == 'T']
cache = evalp.Cache(out + '/evals.jsonl', 'dry_corpus'); client = loop3.Client(out, 70, os.path.abspath('spend.json'))
L = [loop3.Lineage('opus-cert-fixed-1', loop3.MODELS['opus'], 'cert', 'fixed', 2, T, cache, client, out),
     loop3.Lineage('opus-self-self-1', loop3.MODELS['opus'], 'self', 'self', 2, T, cache, client, out)]
with ThreadPoolExecutor(2) as ex: list(ex.map(lambda l: l.run(), L))
print(client.spend.d)
