"""Build the pilot 3 corpus. Usage: python3 build_corpus.py <outdir> <base_seed>
Unsatisfiable instances are unsatisfiable by construction, except random 3-SAT, which is kept only if a run without
conflict limit refutes it with a proof drat-trim accepts. For the others the same confirmation is attempted with a
120 s limit and the outcome recorded (confirmed: true/false). Controls are kept only if the solver finds a model."""
import sys, os, json, hashlib, re, subprocess, tempfile, collections
import gen
HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.join(HERE, 'src/cadical/build/cadical'); DRAT = os.path.join(HERE, 'src/drat-trim/drat-trim')
out, base = sys.argv[1], int(sys.argv[2]); os.makedirs(out, exist_ok=True)
FAM = {
    'r3':  lambda s, z: gen.rand_ksat(s, int(4.8 * s), 3, z), 'php': gen.php, 'tse': lambda s, z: gen.tseitin_charge(s, 4, z, True),
    'ord': gen.ordering, 'gts': lambda s, z: gen.grid_tseitin(s[0], s[1], z), 'par': gen.parity_chains, 'mcb': gen.chessboard,
    'sat_r3': lambda s, z: gen.rand_ksat(s, int(3.9 * s), 3, z), 'sat_tse': lambda s, z: gen.tseitin_charge(s, 4, z, False),
    'sat_php': gen.php_sat, 'sat_ord': gen.ordering_sat,
}
SEARCH = {'r3': [150, 160, 170, 170, 180, 190], 'php': [6, 6, 7, 7, 8, 9], 'tse': [12, 14, 14, 16, 18, 20], 'ord': [12, 14, 14, 18, 22, 26]}
HELD1 = {'r3': [150, 160, 170, 170, 180, 190], 'php': [5, 5, 10, 10, 11, 12], 'tse': [12, 14, 16, 18, 22, 24], 'ord': [13, 15, 16, 20, 24, 28]}
HELD2 = {'gts': [(4, 8), (5, 6), (5, 8), (4, 12), (6, 6), (5, 10), (6, 8), (4, 16)], 'par': [14, 16, 18, 18, 22, 22, 26, 30],
         'mcb': [8, 8, 8, 10, 10, 10, 12, 12]}
CTRL = {'sat_r3': [150, 150, 160, 160], 'sat_tse': [14, 16, 18, 20], 'sat_php': [7, 9], 'sat_ord': [14, 18]}
PLAN = [('T', SEARCH), ('T2', SEARCH), ('H1', HELD1), ('H2', HELD2), ('C', CTRL)]


def solve(path, proof=None, limit=120):
    args = [CAD, '-n', '--seed=0', '--no-binary', '-t', str(limit), path] + ([proof] if proof else [])
    r = subprocess.run(args, capture_output=True, text=True)
    m = re.search(r'^c conflicts:\s+(\d+)', r.stdout, re.M)
    return {10: 'SAT', 20: 'UNSAT'}.get(r.returncode, 'UNKNOWN'), int(m.group(1)) if m else -1


seed = base; corpus = []
for split, plan in PLAN:
    for fam, sizes in plan.items():
        for k, size in enumerate(sizes):
            while True:
                seed += 1; nv, cl = FAM[fam](size, seed)
                stag = 'x'.join(map(str, size)) if isinstance(size, tuple) else str(size)
                name = f'{split}_{fam}{stag}_{seed}'; path = os.path.join(out, name + '.cnf'); gen.write_cnf(path, nv, cl)
                with tempfile.TemporaryDirectory() as tmp:
                    if fam.startswith('sat'):
                        st, conf = solve(path); ok = st == 'SAT'; confirmed = ok
                    else:
                        pf = os.path.join(tmp, 'p'); st, conf = solve(path, pf); confirmed = False
                        if st == 'UNSAT':
                            c = subprocess.run([DRAT, path, pf, '-t', '300'], capture_output=True, text=True)
                            confirmed = 's VERIFIED' in c.stdout and 'NOT VERIFIED' not in c.stdout
                        ok = confirmed if fam == 'r3' else st != 'SAT'
                if ok: break
                os.remove(path)
            corpus.append(dict(name=name, split=split, fam=fam, size=size, seed=seed, file=name + '.cnf', nvars=nv, nclauses=len(cl), confirmed=confirmed,
                               ref_conflicts=conf, sha256=hashlib.sha256(open(path, 'rb').read()).hexdigest()))
            print(name, st, conf, confirmed, flush=True)
json.dump(corpus, open(os.path.join(out, 'corpus.json'), 'w'), indent=1)
print(dict(collections.Counter(x['split'] for x in corpus)), 'last seed', seed)
