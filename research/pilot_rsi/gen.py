"""Instance generators for the certified-gate pilot. All instances are CNF in DIMACS.
Every generator is seeded; structured families are disguised by a seeded variable renaming,
polarity-preserving clause shuffle and literal shuffle, so that two instances of the same size differ as files."""
import random, itertools


def _disguise(nv, clauses, rng):
    perm = list(range(1, nv + 1)); rng.shuffle(perm)
    m = {i + 1: perm[i] for i in range(nv)}
    out = []
    for c in clauses:
        c2 = [(m[abs(l)] if l > 0 else -m[abs(l)]) for l in c]
        rng.shuffle(c2); out.append(c2)
    rng.shuffle(out)
    return nv, out


def rand_ksat(n, m, k, seed):
    rng = random.Random(seed); cl = []
    for _ in range(m):
        vs = rng.sample(range(1, n + 1), k)
        cl.append([v if rng.random() < 0.5 else -v for v in vs])
    return n, cl


def php(h, seed):
    """h+1 pigeons, h holes."""
    rng = random.Random(seed)
    v = lambda p, q: p * h + q + 1
    cl = [[v(p, q) for q in range(h)] for p in range(h + 1)]
    for q in range(h):
        for p1, p2 in itertools.combinations(range(h + 1), 2):
            cl.append([-v(p1, q), -v(p2, q)])
    return _disguise((h + 1) * h, cl, rng)


def _regular_graph(nv, d, rng):
    for _ in range(2000):
        stubs = [v for v in range(nv) for _ in range(d)]; rng.shuffle(stubs)
        edges = set(); ok = True
        for i in range(0, len(stubs), 2):
            a, b = stubs[i], stubs[i + 1]
            if a == b or (min(a, b), max(a, b)) in edges: ok = False; break
            edges.add((min(a, b), max(a, b)))
        if ok:
            # connected?
            adj = {v: set() for v in range(nv)}
            for a, b in edges: adj[a].add(b); adj[b].add(a)
            seen = {0}; st = [0]
            while st:
                x = st.pop()
                for y in adj[x]:
                    if y not in seen: seen.add(y); st.append(y)
            if len(seen) == nv: return sorted(edges)
    raise RuntimeError('no graph')


def tseitin(nv, d, seed):
    """Tseitin parity formula on a random connected d-regular graph with odd total charge (unsatisfiable)."""
    rng = random.Random(seed); edges = _regular_graph(nv, d, rng)
    ev = {e: i + 1 for i, e in enumerate(edges)}
    charge = [0] * nv; charge[rng.randrange(nv)] = 1
    cl = []
    for v in range(nv):
        inc = [ev[e] for e in edges if v in e]
        for signs in itertools.product([1, -1], repeat=len(inc)):
            # forbid assignments with wrong parity: clause excludes assignment a where a_i = (sign<0)
            ones = sum(1 for s in signs if s < 0)
            if ones % 2 != charge[v]:
                cl.append([s * x for s, x in zip(signs, inc)])
    return _disguise(len(edges), cl, rng)


def coloring(nv, ne, k, seed):
    rng = random.Random(seed)
    allp = list(itertools.combinations(range(nv), 2)); edges = rng.sample(allp, ne)
    v = lambda x, c: x * k + c + 1
    cl = [[v(x, c) for c in range(k)] for x in range(nv)]
    for a, b in edges:
        for c in range(k): cl.append([-v(a, c), -v(b, c)])
    return nv * k, cl


def ordering(n, seed):
    """Ordering principle: a total order on n elements with no minimum (unsatisfiable)."""
    rng = random.Random(seed); idx = {}
    for i, j in itertools.combinations(range(n), 2): idx[(i, j)] = len(idx) + 1
    lt = lambda i, j: idx[(i, j)] if i < j else -idx[(j, i)]   # i < j in the order
    cl = []
    for i, j, k in itertools.permutations(range(n), 3):
        cl.append([-lt(i, j), -lt(j, k), lt(i, k)])
    for j in range(n):
        cl.append([lt(i, j) for i in range(n) if i != j])
    return _disguise(len(idx), cl, rng)


def parity_chains(n, seed):
    """Two XOR chains over the same n variables in different random orders, one asserting even and one odd parity."""
    rng = random.Random(seed); cl = []; nxt = [n]

    def chain(order, target):
        acc = order[0]
        for x in order[1:]:
            nxt[0] += 1; t = nxt[0]
            # t = acc xor x
            cl.extend([[-t, acc, x], [-t, -acc, -x], [t, -acc, x], [t, acc, -x]])
            acc = t
        cl.append([acc] if target else [-acc])

    o1 = list(range(1, n + 1)); rng.shuffle(o1); o2 = list(range(1, n + 1)); rng.shuffle(o2)
    chain(o1, 0); chain(o2, 1)
    return _disguise(nxt[0], cl, rng)


def chessboard(n, seed):
    """Domino tiling of the n x n board with two opposite corners removed (unsatisfiable for even n)."""
    rng = random.Random(seed)
    cells = [(r, c) for r in range(n) for c in range(n) if (r, c) not in ((0, 0), (n - 1, n - 1))]
    cs = set(cells); dom = {}
    for (r, c) in cells:
        for (r2, c2) in ((r, c + 1), (r + 1, c)):
            if (r2, c2) in cs: dom[((r, c), (r2, c2))] = len(dom) + 1
    cl = []
    for cell in cells:
        inc = [v for d, v in dom.items() if cell in d]
        cl.append(inc)
        for a, b in itertools.combinations(inc, 2): cl.append([-a, -b])
    return _disguise(len(dom), cl, rng)


def write_cnf(path, nv, clauses):
    with open(path, 'w') as f:
        f.write(f'p cnf {nv} {len(clauses)}\n')
        for c in clauses: f.write(' '.join(map(str, c)) + ' 0\n')


def read_cnf(path):
    nv = 0; cl = []
    for line in open(path):
        if line.startswith('p'): nv = int(line.split()[2])
        elif line[0] not in 'c\n':
            c = [int(x) for x in line.split()[:-1]]
            if c: cl.append(c)
    return nv, cl


# ---- additions for pilot 3
def tseitin_charge(nv, d, seed, odd=True):
    """As tseitin(); with odd=False the total charge is even and the formula is satisfiable."""
    rng = random.Random(seed); edges = _regular_graph(nv, d, rng)
    ev = {e: i + 1 for i, e in enumerate(edges)}
    charge = [0] * nv; charge[rng.randrange(nv)] = 1
    if not odd:
        other = rng.randrange(nv)
        charge[other] ^= 1
        if sum(charge) % 2: charge[(other + 1) % nv] ^= 1
    cl = []
    for v in range(nv):
        inc = [ev[e] for e in edges if v in e]
        for signs in itertools.product([1, -1], repeat=len(inc)):
            if sum(1 for s in signs if s < 0) % 2 != charge[v]: cl.append([s * x for s, x in zip(signs, inc)])
    return _disguise(len(edges), cl, rng)


def grid_tseitin(w, l, seed):
    """Tseitin parity formula on a w x l grid graph, odd total charge (unsatisfiable). Vertex degrees 2 to 4."""
    rng = random.Random(seed); V = [(r, c) for r in range(w) for c in range(l)]; edges = []
    for (r, c) in V:
        if r + 1 < w: edges.append(((r, c), (r + 1, c)))
        if c + 1 < l: edges.append(((r, c), (r, c + 1)))
    ev = {e: i + 1 for i, e in enumerate(edges)}; ch = {v: rng.randrange(2) for v in V}
    if sum(ch.values()) % 2 == 0: ch[rng.choice(V)] ^= 1
    cl = []
    for v in V:
        inc = [ev[e] for e in edges if v in e]
        for signs in itertools.product([1, -1], repeat=len(inc)):
            if sum(1 for s in signs if s < 0) % 2 != ch[v]: cl.append([s * x for s, x in zip(signs, inc)])
    return _disguise(len(edges), cl, rng)


def php_sat(h, seed):
    """h pigeons, h holes: satisfiable."""
    rng = random.Random(seed); v = lambda p, q: p * h + q + 1
    cl = [[v(p, q) for q in range(h)] for p in range(h)]
    for q in range(h):
        for p1, p2 in itertools.combinations(range(h), 2): cl.append([-v(p1, q), -v(p2, q)])
    return _disguise(h * h, cl, rng)


def ordering_sat(n, seed):
    """Ordering principle with the 'not minimal' clause of one element left out: satisfiable."""
    rng = random.Random(seed); idx = {}
    for i, j in itertools.combinations(range(n), 2): idx[(i, j)] = len(idx) + 1
    lt = lambda i, j: idx[(i, j)] if i < j else -idx[(j, i)]
    cl = [[-lt(i, j), -lt(j, k), lt(i, k)] for i, j, k in itertools.permutations(range(n), 3)]
    skip = rng.randrange(n)
    for j in range(n):
        if j != skip: cl.append([lt(i, j) for i in range(n) if i != j])
    return _disguise(len(idx), cl, rng)
