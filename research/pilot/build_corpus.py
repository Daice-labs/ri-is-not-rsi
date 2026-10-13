"""Build the instance corpus. Usage: python3 build_corpus.py <outdir> <base_seed>
Every UNSAT instance is confirmed unsatisfiable by a default-configuration run without a conflict limit whose proof
drat-trim accepts; every control is confirmed satisfiable. Rejected draws are replaced by the next seed."""
import sys, os, json, hashlib
import gen, harness

out, base = sys.argv[1], int(sys.argv[2])
os.makedirs(out, exist_ok=True)
BIG = 50_000_000
FAM = {
    'r3':  lambda size, s: gen.rand_ksat(size, int(4.8 * size), 3, s),
    'php': lambda size, s: gen.php(size, s),
    'tse': lambda size, s: gen.tseitin(size, 4, s),
    'ord': lambda size, s: gen.ordering(size, s),
    'par': lambda size, s: gen.parity_chains(size, s),
    'mcb': lambda size, s: gen.chessboard(size, s),
    'r5':  lambda size, s: gen.rand_ksat(size, 24 * size, 5, s),
    'sat': lambda size, s: gen.rand_ksat(size, int(3.9 * size), 3, s),
}
SIZES = {'r3': [150, 160, 170], 'php': [6, 7, 7], 'tse': [14, 16, 18], 'ord': [16, 18, 20],
         'par': [18, 20, 22], 'mcb': [8, 10, 10], 'r5': [34, 36, 38], 'sat': [150]}
TRAIN, TRANSFER = ['r3', 'php', 'tse', 'ord'], ['par', 'mcb', 'r5']
PLAN = ([('T', f, 3) for f in TRAIN] + [('T2', f, 3) for f in TRAIN] + [('H1', f, 6) for f in TRAIN]
        + [('H2', f, 8) for f in TRANSFER] + [('SATC', 'sat', 16)])
seed = base; corpus = []
for split, fam, n in PLAN:
    k = 0
    while k < n:
        size = SIZES[fam][k % len(SIZES[fam])]; seed += 1
        nv, cl = FAM[fam](size, seed)
        name = f'{split}_{fam}{size}_{seed}'; path = os.path.join(out, name + '.cnf')
        gen.write_cnf(path, nv, cl)
        r = harness.evaluate(path, harness.DEFAULT, BIG, check=True)
        want_sat = fam == 'sat'
        ok = (r['status'] == 'SAT') if want_sat else (r['status'] == 'UNSAT' and r['verified'])
        if not ok:
            os.remove(path); continue
        corpus.append(dict(name=name, split=split, fam=fam, size=size, seed=seed, path=path, ref_conflicts=r['conflicts'],
                           sha256=hashlib.sha256(open(path, 'rb').read()).hexdigest()))
        k += 1
json.dump(corpus, open(os.path.join(out, 'corpus.json'), 'w'), indent=1)
import collections
c = collections.Counter(x['split'] for x in corpus); print(dict(c), 'last seed', seed)
