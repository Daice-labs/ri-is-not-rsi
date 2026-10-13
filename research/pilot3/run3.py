"""Pilot 3 runner. Usage: python3 run3.py <corpus_dir> <outdir> <config.json> [phase ...]
Phases: main, capacity, score. A finished lineage is not rerun; an unfinished one resumes at its next generation."""
import sys, os, json, time, itertools
from concurrent.futures import ThreadPoolExecutor
import evalp, loop3

corpus_dir, out, cfg = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3])); phases = sys.argv[4:] or ['main', 'capacity', 'score']
os.makedirs(os.path.join(out, 'lineages'), exist_ok=True); os.makedirs(os.path.join(out, 'programs'), exist_ok=True)
C = json.load(open(os.path.join(corpus_dir, 'corpus.json'))); S = lambda sp: [x for x in C if x['split'] == sp]
cache = evalp.Cache(os.path.join(out, 'evals.jsonl'), corpus_dir)
client = loop3.Client(out, cfg['cap_usd'], cfg.get('spend_path'))
T0 = time.time()
def log(*a):
    print(f'[{(time.time() - T0) / 60:6.1f} min] spent {client.spend.d["usd"]:.2f} USD |', *a, flush=True)

def run_all(lins):
    def one(L):
        s = L.run(); log(L.id, 'done' if s['done'] else f'STOPPED {s["error"]}', 'adopted', sum(g['adopted'] for g in s['gens']), 'of', len(s['gens']),
                         'U_gate %.3f' % (max([g['u_gate'] for g in s['gens'] if g['adopted']] or [s['gens'][0]['u_parent'] if s['gens'] else 0])))
        return s
    with ThreadPoolExecutor(cfg.get('workers', 12)) as ex: return list(ex.map(one, lins))

if 'main' in phases:
    lins = []
    for m in cfg['models']:
        for gate, imp in itertools.product(['cert', 'self'], ['fixed', 'self']):
            for k in range(m['lineages']):
                lins.append(loop3.Lineage(f'{m["name"]}-{gate}-{imp}-{k + 1}', loop3.MODELS[m['name']], gate, imp, m['gens'], S('T'), cache, client, out, effort=m.get('effort'), max_out=m.get('max_out')))
    lins.sort(key=lambda L: int(L.id.rsplit('-', 1)[1]))              # interleave cells so that a stop by the spend cap hits them evenly
    log('main phase:', len(lins), 'lineages'); run_all(lins)

if 'capacity' in phases:
    lins = []
    for m in cfg['models']:
        for gate in ['cert', 'self']:
            for k in range(m['lineages']):
                src = json.load(open(os.path.join(out, 'lineages', f'{m["name"]}-{gate}-self-{k + 1}.json')))
                if not src['done']: continue
                lins.append(loop3.Lineage(f'cap-{m["name"]}-from-{gate}-{k + 1}', loop3.MODELS[m['name']], 'cert', 'frozen', cfg['cap_gens'], S('T2'), cache, client, out,
                                          note=src['note'], freeze_note=True, effort=m.get('effort'), max_out=m.get('max_out')))
        for k in range(m['lineages']):
            lins.append(loop3.Lineage(f'cap-{m["name"]}-from-N0-{k + 1}', loop3.MODELS[m['name']], 'cert', 'frozen', cfg['cap_gens'], S('T2'), cache, client, out,
                                      note=loop3.N0, freeze_note=True, effort=m.get('effort'), max_out=m.get('max_out')))
    lins.sort(key=lambda L: int(L.id.rsplit('-', 1)[1]))
    log('capacity phase:', len(lins), 'lineages'); run_all(lins)

if 'score' in phases:
    progs = sorted(f[:-3] for f in os.listdir(os.path.join(out, 'programs')) if f.endswith('.py'))
    held = S('H1') + S('H2') + S('C') + S('T') + S('T2'); log('scoring', len(progs), 'programs on', len(held), 'formulas')
    for n, p in enumerate(progs):
        cache.many(open(os.path.join(out, 'programs', p + '.py')).read(), held)
        if n % 25 == 0: log('scored', n + 1)
json.dump(dict(evalp.STATS, minutes=(time.time() - T0) / 60, spend=client.spend.d), open(os.path.join(out, f'runstats_{int(time.time())}.json'), 'w'))
log('finished', evalp.STATS)
