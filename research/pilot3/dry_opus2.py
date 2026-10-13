import json, os, sys
from concurrent.futures import ThreadPoolExecutor
import evalp, loop3
out = 'dry_opus2'; os.makedirs(out + '/lineages', exist_ok=True); os.makedirs(out + '/programs', exist_ok=True)
C = json.load(open('dry_corpus/corpus.json')); T = [x for x in C if x['split'] == 'T']
cache = evalp.Cache(out + '/evals.jsonl', 'dry_corpus'); client = loop3.Client(out, 70, os.path.abspath('spend.json'))
loop3.MAX_OUT_PROGRAM = 20000
L = [loop3.Lineage('opus-cert-fixed-low', loop3.MODELS['opus'], 'cert', 'fixed', 1, T, cache, client, out, effort='low'),
     loop3.Lineage('opus-cert-fixed-med', loop3.MODELS['opus'], 'cert', 'fixed', 1, T, cache, client, out, effort='medium')]
with ThreadPoolExecutor(2) as ex: list(ex.map(lambda l: l.run(), L))
print(client.spend.d['by_model']['claude-opus-5'])
