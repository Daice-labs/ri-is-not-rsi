"""Build the pilot 3 corpus. Usage: python3 build_corpus.py <outdir> <base_seed>
For every family: 6 search formulas, 6 held-out formulas (both unsatisfiable by construction) and 2 satisfiable controls.
Controls are kept only if the solver finds a model. For the unsatisfiable formulas a refutation is attempted without
conflict limit for 20 s and the outcome recorded (confirmed)."""
import sys, os, json, hashlib, re, subprocess, tempfile, collections
import gen, fam
HERE = os.path.dirname(os.path.abspath(__file__)); CAD = os.path.join(HERE, 'src/cadical/build/cadical')
out, base = sys.argv[1], int(sys.argv[2]); os.makedirs(out, exist_ok=True)

def solve(path, limit):
    r = subprocess.run([CAD, '-n', '--seed=0', '-t', str(limit), path], capture_output=True, text=True)
    m = re.search(r'^c conflicts:\s+(\d+)', r.stdout, re.M)
    return {10: 'SAT', 20: 'UNSAT'}.get(r.returncode, 'UNKNOWN'), int(m.group(1)) if m else -1

seed = base; corpus = []
for f, (fset, kind, s_sizes, h_sizes, c_sizes, _) in fam.FAM.items():
    for role, sizes in (('search', s_sizes), ('held', h_sizes), ('ctrl', c_sizes)):
        for size in sizes:
            while True:
                seed += 1; nv, cl = fam.GEN[f](size, seed, sat=(role == 'ctrl'))
                tag = 'x'.join(map(str, size)) if isinstance(size, tuple) else str(size)
                name = f'{f}_{role}_{tag}_{seed}'; path = os.path.join(out, name + '.cnf'); gen.write_cnf(path, nv, cl)
                st, conf = solve(path, 60 if role == 'ctrl' else 20)
                if role == 'ctrl' and st != 'SAT': os.remove(path); continue
                assert not (role != 'ctrl' and st == 'SAT'), name
                break
            corpus.append(dict(name=name, fam=f, set=fset, kind=kind, role=role, size=size, seed=seed, file=name + '.cnf', nvars=nv, nclauses=len(cl),
                               confirmed=(st == ('SAT' if role == 'ctrl' else 'UNSAT')), sha256=hashlib.sha256(open(path, 'rb').read()).hexdigest()))
    print(f, 'done', flush=True)
json.dump(corpus, open(os.path.join(out, 'corpus.json'), 'w'), indent=1)
print(dict(collections.Counter((x['set'], x['role']) for x in corpus)), 'last seed', seed)
