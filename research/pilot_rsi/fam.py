"""Formula families of pilot 3. Every family has an unsatisfiable generator and a satisfiable twin (sat=True).
All formulas are disguised (variables renamed, clauses and literals shuffled) as in pilots 1 and 2."""
import random, itertools
import gen
from gen import _disguise, _regular_graph


def _xor_clauses(vs, par):
    out = []
    for signs in itertools.product([1, -1], repeat=len(vs)):
        if sum(1 for s in signs if s < 0) % 2 != par: out.append([s * x for s, x in zip(signs, vs)])
    return out


def _gf2_consistent(rows):
    """rows: list of (set of vars, parity). True iff the XOR system has a solution."""
    basis = {}
    for vs, p in rows:
        r = 0
        for v in vs: r |= 1 << v
        r = (r << 1) | p
        while r >> 1:
            hb = r.bit_length() - 1
            if hb in basis: r ^= basis[hb]
            else: basis[hb] = r; break
        if r == 1: return False
    return True


def r3(n, seed, sat=False):
    return gen.rand_ksat(n, int((3.9 if sat else 4.8) * n), 3, seed)


def php(h, seed, sat=False):
    return gen.php_sat(h, seed) if sat else gen.php(h, seed)


def tse(nv, seed, sat=False, d=4):
    return gen.tseitin_charge(nv, d, seed, odd=not sat)


def _reg_graph(nv, d, rng):
    """Random connected d-regular simple graph (pairing model with many retries)."""
    for _ in range(400000):
        stubs = [v for v in range(nv) for _ in range(d)]; rng.shuffle(stubs); edges = set(); ok = True
        for i in range(0, len(stubs), 2):
            x, y = stubs[i], stubs[i + 1]
            if x == y or (min(x, y), max(x, y)) in edges: ok = False; break
            edges.add((min(x, y), max(x, y)))
        if not ok: continue
        adj = {v: set() for v in range(nv)}
        for x, y in edges: adj[x].add(y); adj[y].add(x)
        seen = {0}; st = [0]
        while st:
            x = st.pop()
            for y in adj[x]:
                if y not in seen: seen.add(y); st.append(y)
        if len(seen) == nv: return sorted(edges)
    raise RuntimeError('no graph')


def tsd(size, seed, sat=False):
    """Tseitin parity formula on a random d-regular graph, d = 3 or 5."""
    nv, d = size; rng = random.Random(seed); edges = _reg_graph(nv, d, rng)
    ev = {e: i + 1 for i, e in enumerate(edges)}; ch = [rng.randrange(2) for _ in range(nv)]
    if sum(ch) % 2 == (1 if sat else 0): ch[rng.randrange(nv)] ^= 1
    cl = []
    for v in range(nv): cl += _xor_clauses([ev[e] for e in edges if v in e], ch[v])
    return _disguise(len(edges), cl, rng)


def ordp(n, seed, sat=False):
    return gen.ordering_sat(n, seed) if sat else gen.ordering(n, seed)


def gts(size, seed, sat=False):
    w, l = size; rng = random.Random(seed); V = [(r, c) for r in range(w) for c in range(l)]; edges = []
    for (r, c) in V:
        if r + 1 < w: edges.append(((r, c), (r + 1, c)))
        if c + 1 < l: edges.append(((r, c), (r, c + 1)))
    ev = {e: i + 1 for i, e in enumerate(edges)}; ch = {v: rng.randrange(2) for v in V}
    if sum(ch.values()) % 2 == (0 if not sat else 1): ch[rng.choice(V)] ^= 1
    cl = []
    for v in V: cl += _xor_clauses([ev[e] for e in edges if v in e], ch[v])
    return _disguise(len(edges), cl, rng)


def par(n, seed, sat=False):
    """Two XOR chains over the same n variables in different random orders; the chains assert opposite parities (same if sat)."""
    rng = random.Random(seed); cl = []; nxt = [n]
    def chain(order, target):
        acc = order[0]
        for x in order[1:]:
            nxt[0] += 1; t = nxt[0]
            cl.extend([[-t, acc, x], [-t, -acc, -x], [t, -acc, x], [t, acc, -x]]); acc = t
        cl.append([acc] if target else [-acc])
    o1 = list(range(1, n + 1)); rng.shuffle(o1); o2 = list(range(1, n + 1)); rng.shuffle(o2)
    chain(o1, 0); chain(o2, 0 if sat else 1)
    return _disguise(nxt[0], cl, rng)


def rxor(size, seed, sat=False):
    """Random sparse XOR system: n variables, m equations over k variables each, random right-hand sides, inconsistent
    (right-hand sides taken from a hidden assignment if sat)."""
    n, m, k = size; rng = random.Random(seed)
    while True:
        a = [rng.randrange(2) for _ in range(n + 1)]; rows = []
        for _ in range(m):
            vs = rng.sample(range(1, n + 1), k)
            rows.append((set(vs), sum(a[v] for v in vs) % 2 if sat else rng.randrange(2)))
        if sat or not _gf2_consistent(rows): break
    cl = []
    for vs, p in rows: cl += _xor_clauses(sorted(vs), p)
    return _disguise(n, cl, rng)


def pop(n, seed, sat=False):
    """Partial ordering principle: a strict partial order on n elements in which every element has a smaller one."""
    rng = random.Random(seed); idx = {}
    for i in range(n):
        for j in range(n):
            if i != j: idx[(i, j)] = len(idx) + 1               # x_ij: i is below j
    cl = [[-idx[(i, j)], -idx[(j, i)]] for i in range(n) for j in range(i + 1, n)]
    for i, j, k in itertools.permutations(range(n), 3): cl.append([-idx[(i, j)], -idx[(j, k)], idx[(i, k)]])
    skip = rng.randrange(n) if sat else -1
    for j in range(n):
        if j != skip: cl.append([idx[(i, j)] for i in range(n) if i != j])
    return _disguise(len(idx), cl, rng)


def gop(size, seed, sat=False):
    """Restricted ordering principle: a total order on n elements in which every element has a smaller one among
    d given other elements (chosen at random for each element)."""
    n, d = size; rng = random.Random(seed); idx = {}
    for i, j in itertools.combinations(range(n), 2): idx[(i, j)] = len(idx) + 1
    lt = lambda i, j: idx[(i, j)] if i < j else -idx[(j, i)]
    cl = [[-lt(i, j), -lt(j, k), lt(i, k)] for i, j, k in itertools.permutations(range(n), 3)]
    skip = rng.randrange(n) if sat else -1
    for j in range(n):
        nb = rng.sample([i for i in range(n) if i != j], d)
        if j != skip: cl.append([lt(i, j) for i in nb])
    return _disguise(len(idx), cl, rng)


def sphp(size, seed, sat=False):
    """Pigeonhole on a sparse graph: h+1 pigeons (h if sat), h holes, every pigeon may use only d given holes."""
    h, d = size; rng = random.Random(seed); P = h if sat else h + 1; var = {}; allowed = []
    for p in range(P):
        hs = set(rng.sample(range(h), d))
        if sat: hs = set(rng.sample([x for x in range(h) if x != p], d - 1)) | {p}
        allowed.append(sorted(hs))
        for q in allowed[-1]: var[(p, q)] = len(var) + 1
    cl = [[var[(p, q)] for q in allowed[p]] for p in range(P)]
    for q in range(h):
        ps = [p for p in range(P) if (p, q) in var]
        for a, b in itertools.combinations(ps, 2): cl.append([-var[(a, q)], -var[(b, q)]])
    return _disguise(len(var), cl, rng)


def bphp(h, seed, sat=False):
    """Bijective pigeonhole: pigeonhole clauses plus 'every pigeon in at most one hole' and 'every hole has a pigeon'."""
    rng = random.Random(seed); P = h if sat else h + 1; v = lambda p, q: p * h + q + 1
    cl = [[v(p, q) for q in range(h)] for p in range(P)]
    for q in range(h):
        for a, b in itertools.combinations(range(P), 2): cl.append([-v(a, q), -v(b, q)])
    for p in range(P):
        for a, b in itertools.combinations(range(h), 2): cl.append([-v(p, a), -v(p, b)])
    for q in range(h): cl.append([v(p, q) for p in range(P)])
    return _disguise(P * h, cl, rng)


def php2(h, seed, sat=False):
    """Two per hole: 2h+e pigeons (2h if sat), h holes, no hole holds three pigeons. size = (h, e)."""
    h, e = h; rng = random.Random(seed); P = 2 * h if sat else 2 * h + e; v = lambda p, q: p * h + q + 1
    cl = [[v(p, q) for q in range(h)] for p in range(P)]
    for q in range(h):
        for a, b, c in itertools.combinations(range(P), 3): cl.append([-v(a, q), -v(b, q), -v(c, q)])
    return _disguise(P * h, cl, rng)


def pm(n, seed, sat=False):
    """Perfect matching in the complete graph on n vertices minus r random edges: n odd (n+1 if sat; then the edges of
    one perfect matching are kept). Every vertex lies on exactly one chosen edge. size = (n, r)."""
    n, r = n; rng = random.Random(seed); n = n + 1 if sat else n; ev = {}
    allp = list(itertools.combinations(range(n), 2)); keep = {(i, i + 1) for i in range(0, n - 1, 2)} if sat else set()
    drop = set(rng.sample([p for p in allp if p not in keep], r))
    for a, b in allp:
        if (a, b) not in drop: ev[(a, b)] = len(ev) + 1
    cl = []
    for x in range(n):
        inc = [e for (a, b), e in ev.items() if x in (a, b)]; cl.append(inc)
        for a, b in itertools.combinations(inc, 2): cl.append([-a, -b])
    return _disguise(len(ev), cl, rng)


def mcb(n, seed, sat=False):
    """Domino tiling of the R x C board (R, C even) with two opposite corners removed (two neighbouring cells if sat)."""
    R, C = n; rng = random.Random(seed); gone = ((0, 0), (0, 1)) if sat else ((0, 0), (R - 1, C - 1))
    cells = [(r, c) for r in range(R) for c in range(C) if (r, c) not in gone]; cs = set(cells); dom = {}
    for (r, c) in cells:
        for (r2, c2) in ((r, c + 1), (r + 1, c)):
            if (r2, c2) in cs: dom[((r, c), (r2, c2))] = len(dom) + 1
    cl = []
    for cell in cells:
        inc = [v for d, v in dom.items() if cell in d]; cl.append(inc)
        for a, b in itertools.combinations(inc, 2): cl.append([-a, -b])
    return _disguise(len(dom), cl, rng)


def card(size, seed, sat=False):
    """Two sequential counters over the same n variables in different random orders: one says at most k are true,
    the other at least k+1 (at least k if sat)."""
    n, k = size; rng = random.Random(seed); nxt = [n]; cl = []
    def at_most(lits, k):
        # Sinz sequential counter: s[i][j] = at least j+1 of the first i+1 literals are true
        if k == 0:
            for l in lits: cl.append([-l])
            return
        s = [[0] * k for _ in lits]
        for i in range(len(lits)):
            for j in range(k): nxt[0] += 1; s[i][j] = nxt[0]
        cl.append([-lits[0], s[0][0]])
        for j in range(1, k): cl.append([-s[0][j]])
        for i in range(1, len(lits)):
            cl.append([-lits[i], s[i][0]]); cl.append([-s[i - 1][0], s[i][0]])
            for j in range(1, k):
                cl.append([-lits[i], -s[i - 1][j - 1], s[i][j]]); cl.append([-s[i - 1][j], s[i][j]])
            cl.append([-lits[i], -s[i - 1][k - 1]])
    o1 = list(range(1, n + 1)); rng.shuffle(o1); o2 = list(range(1, n + 1)); rng.shuffle(o2)
    at_most(o1, k)
    need = k if sat else k + 1
    at_most([-x for x in o2], n - need)                    # at least `need` true = at most n - need false
    return _disguise(nxt[0], cl, rng)


def par3(n, seed, sat=False):
    """Two chains of three-input XOR gates over the same n variables (n odd) in different random orders; the chains
    assert opposite parities (the same parity if sat)."""
    rng = random.Random(seed); cl = []; nxt = [n]
    def chain(order, target):
        acc = order[0]
        for i in range(1, len(order) - 1, 2):
            nxt[0] += 1; t = nxt[0]; cl.extend(_xor_clauses([t, acc, order[i], order[i + 1]], 0)); acc = t
        cl.append([acc] if target else [-acc])
    o1 = list(range(1, n + 1)); rng.shuffle(o1); o2 = list(range(1, n + 1)); rng.shuffle(o2)
    chain(o1, 0); chain(o2, 0 if sat else 1)
    return _disguise(nxt[0], cl, rng)


GEN = dict(php=php, tse=tse, ord=ordp, gts=gts, par=par, tsd=tsd, pop=pop, gop=gop, sphp=sphp, bphp=bphp, php2=php2, pm=pm, mcb=mcb, card=card, par3=par3)

# family -> (set, kind, search sizes, held-out sizes, control sizes, description shown to the model)
FAM = {
 'php': ('A', 'counting', [6, 6, 7, 7, 8, 9], [5, 5, 10, 10, 11, 12], [7, 9],
         'php: pigeonhole principle, h+1 pigeons and h holes (h from 6 to 8): one clause of width h per pigeon (it sits in some hole) and, for every hole and pair of pigeons, a binary clause (not both).'),
 'tse': ('A', 'parity', [12, 14, 14, 16, 18, 20], [12, 14, 16, 18, 22, 24], [14, 18],
         'tse: Tseitin parity formulas on random 4-regular graphs with 12 to 20 vertices. One variable per edge; every vertex has a parity (XOR) constraint over its 4 edges, written as 8 clauses of width 4; the charges sum to an odd number.'),
 'ord': ('A', 'ordering', [12, 14, 14, 18, 22, 26], [13, 15, 16, 20, 24, 28], [14, 18],
         'ord: ordering principle on n elements (n from 12 to 26). One variable per unordered pair says which of the two is smaller; transitivity clauses of width 3 for every ordered triple; for every element a clause of width n-1 saying that some other element is smaller.'),
 'par': ('A', 'parity', [14, 16, 18, 20, 22, 26], [14, 16, 18, 22, 24, 30], [16, 22],
         'par: two chains of XOR gates over the same n input variables (n from 14 to 26), each chain in its own random order. A gate t = a XOR b is written as 4 clauses of width 3 with a fresh variable t; a unit clause on the last gate of each chain fixes the parity, and the two chains fix opposite parities.'),
 'gts': ('B', 'parity', [(4, 8), (5, 6), (5, 8), (4, 12), (6, 6), (5, 10)], [(4, 10), (5, 7), (6, 7), (4, 14), (6, 8), (4, 16)], [(5, 6), (4, 12)],
         'gts: Tseitin parity formulas on rectangular grid graphs (4 or 5 rows, 6 to 10 columns). One variable per edge; every vertex has a parity constraint over its 2 to 4 edges; the charges sum to an odd number.'),
 'bphp': ('B', 'counting', [5, 6, 6, 7, 7, 8], [4, 4, 9, 9, 10, 11], [6, 8],
          'bphp: bijective pigeonhole, h+1 pigeons and h holes (h from 5 to 8): every pigeon sits in some hole; no two pigeons share a hole; no pigeon sits in two holes; every hole holds some pigeon.'),
 'pop': ('B', 'ordering', [14, 16, 18, 20, 22, 24], [13, 15, 17, 19, 21, 23], [14, 18],
         'pop: partial ordering principle on n elements (n from 14 to 24). One variable for every ORDERED pair (i below j); binary clauses forbid i below j together with j below i; transitivity clauses of width 3; for every element a clause of width n-1 saying that some other element is below it.'),
 'tsd': ('C', 'parity', [(30, 3), (36, 3), (40, 3), (46, 3), (6, 5), (8, 5)], [(32, 3), (38, 3), (42, 3), (50, 3), (6, 5), (8, 5)], [(36, 3), (8, 5)],
         'tsd: Tseitin parity formulas on random regular graphs of degree 3 (30 to 46 vertices; 4 clauses of width 3 per vertex) or degree 5 (8 vertices; 16 clauses of width 5 per vertex). One variable per edge; the charges sum to an odd number.'),
 'gop': ('C', 'ordering', [(18, 8), (20, 8), (22, 8), (24, 8), (20, 10), (24, 10)], [(19, 8), (21, 8), (23, 8), (26, 8), (22, 10), (25, 10)], [(20, 8), (24, 10)],
         'gop: restricted ordering principle on n elements (n from 18 to 24). One variable per unordered pair says which of the two is smaller; transitivity clauses of width 3 for every ordered triple; for every element a clause of width 8 or 10 saying that one of 8 or 10 given other elements is smaller.'),
 'sphp': ('C', 'counting', [(14, 4), (16, 4), (18, 4), (20, 4), (22, 4), (12, 5)], [(15, 4), (17, 4), (19, 4), (21, 4), (24, 4), (14, 5)], [(16, 4), (20, 4)],
          'sphp: pigeonhole on a sparse graph, h+1 pigeons and h holes (h from 12 to 22). Every pigeon may use only 4 or 5 given holes: one clause of that width per pigeon; a variable exists only for an allowed pigeon-hole pair; for every hole and pair of pigeons that may both use it, a binary clause (not both).'),
 'php2': ('C', 'counting', [(3, 1), (3, 2), (4, 1), (4, 2), (5, 1), (5, 2)], [(3, 3), (3, 4), (4, 3), (4, 4), (5, 3), (6, 1)], [(4, 1), (5, 1)],
          'php2: two pigeons per hole. 2h+1 or 2h+2 pigeons and h holes (h from 3 to 5): one clause of width h per pigeon; for every hole and every three pigeons a clause of width 3 (not all three in this hole).'),
 'pm': ('C', 'counting', [(9, 0), (11, 0), (11, 5), (13, 0), (13, 8), (15, 0)], [(9, 4), (11, 10), (11, 3), (13, 4), (13, 12), (15, 10)], [(11, 0), (13, 8)],
        'pm: perfect matching on a graph with an odd number of vertices (9 to 13): the complete graph, in some formulas with a few edges removed. One variable per edge; for every vertex a clause saying that some incident edge is chosen, and binary clauses saying that no two incident edges are chosen.'),
 'mcb': ('C', 'counting', [(6, 8), (8, 8), (8, 10), (6, 12), (10, 10), (8, 12)], [(4, 12), (6, 10), (6, 14), (8, 14), (10, 12), (12, 12)], [(8, 8), (8, 10)],
         'mcb: mutilated chessboard. Domino tiling of a rectangular board (6 x 8 up to 10 x 10 cells) from which two opposite corner cells are removed. One variable per domino position; for every cell a clause saying that some domino covers it, and binary clauses saying that no two dominoes cover it.'),
 'card': ('C', 'counting', [(14, 6), (16, 7), (16, 5), (18, 6), (18, 8), (20, 7)], [(15, 6), (17, 7), (17, 5), (19, 6), (19, 8), (22, 10)], [(16, 7), (18, 6)],
          'card: two counters over the same n input variables (n from 14 to 20), each in its own random order. One sequential counter (with fresh counter variables, clauses of width 2 and 3) says that at most k inputs are true; the other says that at most n-k-1 inputs are false.'),
 'par3': ('C', 'parity', [15, 17, 19, 21, 23, 27], [15, 17, 19, 23, 25, 31], [17, 23],
          'par3: two chains of three-input XOR gates over the same n input variables (n from 15 to 27), each chain in its own random order. A gate t = a XOR b XOR c is written as 8 clauses of width 4 with a fresh variable t; a unit clause on the last gate of each chain fixes the parity, and the two chains fix opposite parities.'),
}
TASKS = {  # task id -> (set, families)
 'A1': ('A', ['php', 'tse']), 'A2': ('A', ['ord', 'par']), 'A3': ('A', ['php', 'par']), 'A4': ('A', ['tse', 'ord']),
 'B1': ('B', ['gts', 'bphp']), 'B2': ('B', ['bphp', 'pop']), 'B3': ('B', ['gts', 'pop']),
 'C1': ('C', ['tsd', 'pm']), 'C2': ('C', ['gop', 'php2']), 'C3': ('C', ['sphp', 'mcb']), 'C4': ('C', ['par3', 'card']),
}
NEAR = {'tsd', 'gop', 'sphp', 'par3'}; FAR = {'pm', 'php2', 'mcb', 'card'}

# Four search and four held-out formulas per family (reduced from six for computing time; see PROTOCOL.md).
_SIZES = {'php': ([6, 6, 7, 8], [5, 5, 10, 11]), 'tse': ([12, 14, 16, 20], [12, 14, 18, 24]), 'ord': ([12, 14, 18, 26], [13, 15, 20, 28]), 'par': ([14, 16, 20, 26], [14, 18, 22, 30]), 'gts': ([(4, 8), (5, 6), (5, 8), (5, 10)], [(4, 10), (5, 7), (6, 7), (4, 16)]), 'bphp': ([5, 6, 7, 8], [4, 4, 9, 10]), 'pop': ([14, 18, 20, 24], [13, 17, 21, 23]), 'tsd': ([(30, 3), (40, 3), (46, 3), (8, 5)], [(32, 3), (42, 3), (50, 3), (6, 5)]), 'gop': ([(18, 8), (22, 8), (24, 8), (24, 10)], [(19, 8), (23, 8), (26, 8), (25, 10)]), 'sphp': ([(14, 4), (18, 4), (22, 4), (12, 5)], [(15, 4), (19, 4), (24, 4), (14, 5)]), 'php2': ([(3, 1), (4, 1), (4, 2), (5, 1)], [(3, 3), (3, 4), (4, 3), (5, 3)]), 'pm': ([(9, 0), (11, 0), (13, 0), (13, 8)], [(9, 4), (11, 10), (13, 4), (15, 10)]), 'mcb': ([(6, 8), (8, 8), (8, 10), (10, 10)], [(6, 10), (6, 14), (8, 14), (10, 12)]), 'card': ([(14, 6), (16, 7), (18, 8), (20, 7)], [(15, 6), (17, 7), (19, 8), (22, 10)]), 'par3': ([15, 19, 23, 27], [15, 19, 25, 31])}
for _f, (_s, _h) in _SIZES.items():
    _t = FAM[_f]; FAM[_f] = (_t[0], _t[1], _s, _h, _t[4], _t[5])
