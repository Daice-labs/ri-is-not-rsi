"""Pilot 2 extension (2026-10-11): 7 further lineages per cell for the large model (ids 4 to 10), main and capacity phases, in a
separate results folder. Same loop, prompts, corpus and limits as run3.py. One change: a reply that is cut off at the output
limit is retried (up to two times, with a doubled limit), as in pilot 3. See PROTOCOL_EXT.md.
Usage: python3 run3_ext.py <corpus_dir> <outdir> [phase ...]     phases: main, capacity, score"""
import sys, os, json, time, itertools
from concurrent.futures import ThreadPoolExecutor
import evalp, loop3

corpus_dir, out = sys.argv[1], sys.argv[2]; phases = sys.argv[3:] or ['main', 'capacity', 'score']
KS = range(4, 11); GENS, CAP_GENS, EFFORT, MAX_OUT, CAP_USD = 8, 4, 'low', 20000, 150
os.makedirs(os.path.join(out, 'lineages'), exist_ok=True); os.makedirs(os.path.join(out, 'programs'), exist_ok=True)
C = json.load(open(os.path.join(corpus_dir, 'corpus.json'))); S = lambda sp: [x for x in C if x['split'] == sp]
cache = evalp.Cache(os.path.join(out, 'evals.jsonl'), corpus_dir)


class ExtClient(loop3.Client):
    retried = 0
    def call(self, model, user, max_tokens, tag, effort=None, tries=9):
        lim = max_tokens
        for attempt in range(3):
            text, rec = super().call(model, user, lim, tag + ('' if attempt == 0 else f'/retry{attempt}'), effort, tries)
            if rec['stop'] != 'max_tokens': return text, rec
            ExtClient.retried += 1; lim = min(64000, 2 * max_tokens)
        return text, rec


client = ExtClient(out, CAP_USD); T0 = time.time(); M = loop3.MODELS['opus']
def log(*a): print(f'[{(time.time() - T0) / 60:6.1f} min] spent {client.spend.d["usd"]:.2f} USD |', *a, flush=True)
def run_all(lins):
    def one(L):
        s = L.run(); log(L.id, 'done' if s['done'] else f'STOPPED {s["error"]}', 'adopted', sum(g['adopted'] for g in s['gens']), 'of', len(s['gens'])); return s
    with ThreadPoolExecutor(14) as ex: return list(ex.map(one, lins))

if 'main' in phases:
    lins = [loop3.Lineage(f'opus-{gate}-{imp}-{k}', M, gate, imp, GENS, S('T'), cache, client, out, effort=EFFORT, max_out=MAX_OUT)
            for gate, imp in itertools.product(['cert', 'self'], ['fixed', 'self']) for k in KS]
    lins.sort(key=lambda L: int(L.id.rsplit('-', 1)[1])); log('main phase:', len(lins), 'lineages'); run_all(lins)
if 'capacity' in phases:
    lins = []
    for gate in ['cert', 'self']:
        for k in KS:
            src = json.load(open(os.path.join(out, 'lineages', f'opus-{gate}-self-{k}.json')))
            if src['done']: lins.append(loop3.Lineage(f'cap-opus-from-{gate}-{k}', M, 'cert', 'frozen', CAP_GENS, S('T2'), cache, client, out, note=src['note'], freeze_note=True, effort=EFFORT, max_out=MAX_OUT))
    for k in KS: lins.append(loop3.Lineage(f'cap-opus-from-N0-{k}', M, 'cert', 'frozen', CAP_GENS, S('T2'), cache, client, out, note=loop3.N0, freeze_note=True, effort=EFFORT, max_out=MAX_OUT))
    lins.sort(key=lambda L: int(L.id.rsplit('-', 1)[1])); log('capacity phase:', len(lins), 'lineages'); run_all(lins)
if 'score' in phases:
    progs = sorted(f[:-3] for f in os.listdir(os.path.join(out, 'programs')) if f.endswith('.py'))
    held = S('H1') + S('H2') + S('C') + S('T') + S('T2'); log('scoring', len(progs), 'programs on', len(held), 'formulas')
    for n, p in enumerate(progs):
        cache.many(open(os.path.join(out, 'programs', p + '.py')).read(), held)
        if n % 25 == 0: log('scored', n + 1)
json.dump(dict(evalp.STATS, minutes=(time.time() - T0) / 60, spend=client.spend.d, retried_cutoffs=ExtClient.retried), open(os.path.join(out, f'runstats_{int(time.time())}.json'), 'w'))
log('finished', phases, 'retried cut-offs', ExtClient.retried)
