# Hand-written reference (never shown to a model): XOR detection and summation with RUP-derivable intermediate clauses.
import itertools, collections

def find_xors(clauses, maxw=6):
    by = collections.defaultdict(set)
    for c in clauses:
        if len(c) <= maxw: by[frozenset(abs(l) for l in c)].add(tuple(sorted(c, key=abs)))
    xs = []
    for vs, cs in by.items():
        k = len(vs)
        if len(cs) < 2 ** (k - 1): continue
        for par in (0, 1):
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
    (va, pa), (vb, pb) = a, b; r = (va ^ vb, pa ^ pb); sh = sorted(va & vb); out = []
    extra = sh[1:]
    for C in xor_cl(*r):
        for k in range(len(extra), -1, -1):
            for signs in itertools.product([1, -1], repeat=k):
                out.append(C + [s * v for s, v in zip(signs, extra[:k])])
    return out, r

def transform(nvars, clauses):
    xs = find_xors(clauses); lemmas = []
    if not xs: return {"lemmas": [], "log": "no xors"}
    xs = [(set(v), p) for v, p in xs]
    cur = min(xs, key=lambda x: len(x[0])); rest = [x for x in xs if x is not cur]
    while rest:
        cand = [x for x in rest if x[0] & cur[0]]
        if not cand: break
        nxt = min(cand, key=lambda x: len(x[0] ^ cur[0]))
        if len(nxt[0] ^ cur[0]) > 12: break
        cl, cur2 = derive_sum(cur, nxt); lemmas += cl; rest = [x for x in rest if x is not nxt]; cur = cur2
        if not cur[0]: break
    return {"lemmas": lemmas, "log": "xors %d lemmas %d" % (len(xs), len(lemmas))}
