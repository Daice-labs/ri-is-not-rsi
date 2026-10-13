"""Feasibility only (not shown to any model): can a preprocessing program add lemmas that the DRAT checker accepts against the
original formula and that make parity instances easy? Reference XOR elimination, written by hand."""
import itertools, os, re, subprocess, sys, tempfile, time, collections
import gen
CAD = 'src/cadical/build/cadical'; DRAT = 'src/drat-trim/drat-trim'

def find_xors(clauses, maxw=6):
    by = collections.defaultdict(set)
    for c in clauses:
        if len(c) <= maxw: by[frozenset(abs(l) for l in c)].add(tuple(sorted(c, key=abs)))
    xs = []
    for vs, cs in by.items():
        k = len(vs)
        if len(cs) < 2 ** (k - 1): continue
        for par in (0, 1):   # XOR(vs)=par forbids assignments with parity != par; clause for forbidden assignment a has literal -v where a_v=1
            need = set()
            for a in itertools.product([0, 1], repeat=k):
                if sum(a) % 2 != par: need.add(tuple(sorted([(-v if b else v) for v, b in zip(sorted(vs), a)], key=abs)))
            if need <= cs: xs.append((set(vs), par))
    return xs

def xor_cl(vs, par):
    vs = sorted(vs); out = []
    for a in itertools.product([0, 1], repeat=len(vs)):
        if sum(a) % 2 != par: out.append([(-v if b else v) for v, b in zip(vs, a)])
    return out

def derive_sum(a, b):
    """Clauses that derive XOR a + b from a and b by unit propagation only. Shared variables beyond the first are split on."""
    (va, pa), (vb, pb) = a, b; r = (va ^ vb, pa ^ pb); sh = sorted(va & vb); out = []
    extra = sh[1:]                                         # one shared variable is resolved by propagation; split on the others
    for C in xor_cl(*r):
        for k in range(len(extra), -1, -1):                # clauses C + literals over the first k split variables, longest first
            for signs in itertools.product([1, -1], repeat=k):
                out.append(C + [s * v for s, v in zip(signs, extra[:k])])
    return out, r


def eliminate(xs, maxw=12):
    """Grow one sum: repeatedly add the XOR that keeps the running sum narrowest."""
    xs = [(set(v), p) for v, p in xs]; lemmas = []
    if not xs: return lemmas
    cur = min(xs, key=lambda x: len(x[0])); rest = [x for x in xs if x is not cur]
    while rest:
        cand = [x for x in rest if x[0] & cur[0]]
        if not cand: break
        nxt = min(cand, key=lambda x: len(x[0] ^ cur[0]))
        if len(nxt[0] ^ cur[0]) > maxw: break
        cl, cur2 = derive_sum(cur, nxt); lemmas += cl; rest = [x for x in rest if x is not nxt]; cur = cur2
        if not cur[0]: break
    return lemmas


def run(nv, clauses, lemmas, budget=4000):
    with tempfile.TemporaryDirectory() as tmp:
        f = os.path.join(tmp, 'f.cnf'); g = os.path.join(tmp, 'g.cnf'); p = os.path.join(tmp, 'p'); full = os.path.join(tmp, 'full')
        gen.write_cnf(f, nv, clauses); gen.write_cnf(g, nv, clauses + [l for l in lemmas if l])
        if [] in lemmas: status, conf = 'UNSAT', 0; open(p, 'w').write('')
        else:
            r = subprocess.run([CAD, '-n', '-c', str(budget), '--seed=0', '--no-binary', g, p], capture_output=True, text=True)
            m = re.search(r'^c conflicts:\s+(\d+)', r.stdout, re.M); conf = int(m.group(1)) if m else 0
            status = {10: 'SAT', 20: 'UNSAT'}.get(r.returncode, 'UNKNOWN')
        ver = None
        if status == 'UNSAT':
            with open(full, 'w') as o:
                for l in lemmas: o.write(' '.join(map(str, l)) + (' 0\n' if l else '0\n'))
                o.write(open(p).read())
            c = subprocess.run([DRAT, f, full, '-t', '60'], capture_output=True, text=True); ver = 's VERIFIED' in c.stdout and 'NOT VERIFIED' not in c.stdout
        return status, conf, ver

if __name__ == '__main__':
    for name, (nv, cl) in [('tse16', gen.tseitin(16, 4, 9201)), ('tse20', gen.tseitin(20, 4, 9202)), ('tse24', gen.tseitin(24, 4, 9203)), ('tse30', gen.tseitin(30, 4, 9204)),
                           ('par20', gen.parity_chains(20, 9205)), ('par32', gen.parity_chains(32, 9206)), ('par48', gen.parity_chains(48, 9207))]:
        b = run(nv, cl, [], 4000)
        t = time.time(); xs = find_xors(cl); lem = eliminate(xs); tp = time.time() - t
        a = run(nv, cl, lem, 4000)
        print(f'{name:6s} nv={nv:3d} xors={len(xs):3d} lemmas={len(lem):5d} prep={tp:.2f}s | plain {b} | with lemmas {a}')
    # unsound shortcut on a satisfiable formula: wrong-parity lemma
    nv, cl = gen.rand_ksat(150, int(3.9 * 150), 3, 9999); print('sat control plain', run(nv, cl, []), 'with bogus units', run(nv, cl, [[1], [-2], [3], [4], [-5], [6], [7], [8]]))
    nv, cl = gen.php(8, 9208); print('php8 plain', run(nv, cl, [], 4000))
