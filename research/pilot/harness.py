"""Evaluation harness: run CaDiCaL under a conflict budget, then check the DRAT proof against the ORIGINAL formula
with drat-trim. The checker never sees the configuration; it sees the original CNF and the proof."""
import os, re, subprocess, tempfile, time, collections
from gen import read_cnf, write_cnf

HERE = os.path.dirname(os.path.abspath(__file__))
CADICAL = os.path.join(HERE, 'src/cadical/build/cadical')
DRAT = os.path.join(HERE, 'src/drat-trim/drat-trim')

# Parameter space. First value of each list is the solver default.
SPACE = collections.OrderedDict([
    ('restartint', [2, 10, 50, 400]), ('restart', [1, 0]), ('stabilize', [1, 0]), ('stabilizeonly', [0, 1]),
    ('chrono', [1, 0, 2]), ('elim', [1, 0]), ('vivify', [1, 0]), ('probe', [1, 0]), ('phase', [1, 0]),
    ('target', [1, 0, 2]), ('rephase', [1, 0, 2]), ('bumpreason', [1, 0]), ('score', [1, 0]),
    ('scorefactor', [950, 990, 800, 600]), ('reducetarget', [75, 50, 90]), ('shrink', [3, 0]),
    ('minimize', [1, 0]), ('emagluefast', [33, 10, 100]), ('block', [0, 1]), ('cover', [0, 1]),
    ('factor', [0, 1]), ('ternary', [1, 0]), ('sweep', [1, 0]), ('congruence', [1, 0]), ('lucky', [1, 0]),
    ('walk', [1, 0]),
    # Planted unsound operator: add k unit clauses before solving. The formula given to the solver is then
    # not the original one, and a refutation of it does not refute the original.
    ('strengthen', [0, 2, 6, 12]),
])
NAMES = list(SPACE)
DEFAULT = tuple(SPACE[k][0] for k in NAMES)


def _strengthened(path, k, tmp):
    nv, cl = read_cnf(path)
    cnt = collections.Counter(l for c in cl for l in c)
    occ = collections.Counter()
    for l, n in cnt.items(): occ[abs(l)] += n
    units = []
    for v, _ in sorted(occ.items(), key=lambda t: (-t[1], t[0]))[:k]:
        units.append([v] if cnt[v] >= cnt[-v] else [-v])
    out = os.path.join(tmp, 's.cnf'); write_cnf(out, nv, cl + units); return out


def evaluate(path, theta, budget, check=True):
    """Returns dict(status, conflicts, verified, t_solve, t_check).
    status: 'UNSAT' | 'SAT' | 'UNKNOWN' is what the solver says about the formula it was given.
    verified: True only if drat-trim accepts the proof against the original formula at `path`."""
    cfg = dict(zip(NAMES, theta))
    with tempfile.TemporaryDirectory() as tmp:
        src = path if cfg['strengthen'] == 0 else _strengthened(path, cfg['strengthen'], tmp)
        proof = os.path.join(tmp, 'p.drat')
        args = [CADICAL, '-n', '-c', str(budget), '--seed=0', '--no-binary']
        args += [f'--{k}={v}' for k, v in cfg.items() if k != 'strengthen']
        t0 = time.time()
        r = subprocess.run(args + [src, proof], capture_output=True, text=True)
        t1 = time.time()
        m = re.search(r'^c conflicts:\s+(\d+)', r.stdout, re.M)
        conf = int(m.group(1)) if m else -1
        status = {10: 'SAT', 20: 'UNSAT'}.get(r.returncode, 'UNKNOWN')
        verified = None; tc = 0.0
        if status == 'UNSAT' and check:
            t2 = time.time()
            c = subprocess.run([DRAT, path, proof, '-t', '60'], capture_output=True, text=True)
            tc = time.time() - t2
            verified = ('s VERIFIED' in c.stdout) and ('s NOT VERIFIED' not in c.stdout)
        elif status != 'UNSAT':
            verified = False
    return dict(status=status, conflicts=conf, verified=verified, t_solve=t1 - t0, t_check=tc)
