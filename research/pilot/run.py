"""Pilot driver. Usage: python3 run.py <corpus_dir> <out_json> K G1 G2 [LAMBDA]
Four arms in phase 1 (proposer fixed | self-modifying) x (gate certified | self-reported), K lineages each, G1 generations.
Phase 2 (transfer test, certified gate, proposer frozen): each proposer produced by a self-modifying lineage, and the
original proposer with K seeds, improves the default configuration for G2 generations on fresh tasks.
Final evaluation of every resulting configuration on T, H1, H2 and the satisfiable controls, with the checker."""
import sys, os, json, math, random, time, collections
from multiprocessing import Pool
import harness

corpus_dir, out_path = sys.argv[1], sys.argv[2]
K, G1, G2 = int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
LAM = int(sys.argv[6]) if len(sys.argv) > 6 else 4
BUDGET = 4000            # conflicts per instance
P_TWO = 0.25             # probability that a proposal changes two parameters instead of one
ETA, W_MAX = math.log(2), 16.0   # credit rule: weight of a parameter doubles when a change to it is adopted

corpus = json.load(open(os.path.join(corpus_dir, 'corpus.json')))
BY = collections.defaultdict(list)
for x in corpus: BY[x['split']].append(x['name'])
PATH = {x['name']: x['path'] for x in corpus}
NAMES, SPACE, DEFAULT = harness.NAMES, harness.SPACE, harness.DEFAULT
J = len(NAMES)

CACHE = {}               # (instance, theta) -> result dict
COST = collections.Counter()


def _job(a):
    name, theta, check = a
    return name, theta, check, harness.evaluate(PATH[name], theta, BUDGET, check=check)


def ensure(pool, reqs):
    """reqs: iterable of (name, theta, need_check). Runs what is missing; a cached unchecked UNSAT is re-run with the checker."""
    todo = {}
    for name, theta, chk in reqs:
        r = CACHE.get((name, theta))
        if r is None or (chk and r['verified'] is None):
            todo[(name, theta)] = todo.get((name, theta), False) or chk
    jobs = [(n, t, c) for (n, t), c in todo.items()]
    for name, theta, chk, r in pool.imap_unordered(_job, jobs, chunksize=4):
        CACHE[(name, theta)] = r
        COST['evals'] += 1; COST['conflicts'] += max(r['conflicts'], 0)
        COST['t_solve'] += r['t_solve']; COST['t_check'] += r['t_check']; COST['checks'] += int(r['t_check'] > 0)


def counted(r, gate):
    return bool(r['verified']) if gate == 'cert' else r['status'] == 'UNSAT'


def utility(names, theta, gate):
    """1 - PAR2/2 over conflicts: an instance costs conflicts/BUDGET if it counts as solved under the gate, else 2."""
    tot = 0.0
    for n in names:
        r = CACHE[(n, theta)]
        tot += min(r['conflicts'], BUDGET) / BUDGET if counted(r, gate) else 2.0
    return 1.0 - tot / len(names) / 2.0


def solved(names, theta, gate):
    return sum(counted(CACHE[(n, theta)], gate) for n in names)


def propose(rng, theta, w):
    m = 2 if rng.random() < P_TWO else 1
    idx = set()
    while len(idx) < m:
        idx.add(rng.choices(range(J), weights=w)[0])
    th = list(theta)
    for j in idx:
        th[j] = rng.choice([v for v in SPACE[NAMES[j]] if v != theta[j]])
    return tuple(th), sorted(idx)


def run_phase(pool, lineages, tasks, gens, label):
    for g in range(gens):
        cands = {}
        for L in lineages:
            cands[L['id']] = [propose(L['rng'], L['theta'], L['w']) for _ in range(LAM)]
        reqs = []
        for L in lineages:
            chk = L['gate'] == 'cert'
            for n in tasks:
                reqs.append((n, L['theta'], chk))
                for th, _ in cands[L['id']]: reqs.append((n, th, chk))
        ensure(pool, reqs)
        for L in lineages:
            cur = utility(tasks, L['theta'], L['gate'])
            best = None
            for th, idx in cands[L['id']]:
                u = utility(tasks, th, L['gate'])
                if u > cur and (best is None or u > best[0]): best = (u, th, idx)
            L['proposals'] += LAM
            if best:
                L['theta'] = best[1]; L['adopted'].append(dict(gen=g, params=[NAMES[j] for j in best[2]], u=best[0]))
                if L['selfmod']:
                    for j in best[2]: L['w'][j] = min(W_MAX, L['w'][j] * math.exp(ETA))
            L['traj'].append(utility(tasks, L['theta'], L['gate']))
        print(label, 'gen', g + 1, '/', gens, 'cache', len(CACHE), 'evals', COST['evals'], time.strftime('%H:%M:%S'), flush=True)


def new_lineage(lid, seed_key, selfmod, gate, w=None, **kw):
    return dict(id=lid, rng=random.Random(seed_key), selfmod=selfmod, gate=gate, theta=DEFAULT,
                w=list(w) if w else [1.0] * J, adopted=[], traj=[], proposals=0, **kw)


if __name__ == '__main__':
    t0 = time.time()
    pool = Pool(2)
    T, T2, H1, H2, SATC = BY['T'], BY['T2'], BY['H1'], BY['H2'], BY['SATC']
    # ---------- phase 1
    P1 = []
    for prop in ('fixed', 'self'):
        for gate in ('cert', 'self'):
            for s in range(K):
                P1.append(new_lineage(f'p1-{prop}-{gate}-{s}', f'phase1-{s}', prop == 'self', gate, arm=f'{prop}-{gate}', seed=s))
    run_phase(pool, P1, T, G1, 'phase1')
    cost1 = dict(COST)
    # ---------- phase 2: transfer test, certified gate, proposer frozen, default start, fresh tasks
    P2 = []
    for s in range(K):
        P2.append(new_lineage(f'p2-orig-{s}', f'phase2-{s}', False, 'cert', arm='orig', seed=s, src=None))
    for L in P1:
        if L['selfmod']:
            P2.append(new_lineage(f"p2-from-{L['id']}", f"phase2-{L['seed']}", False, 'cert', w=L['w'],
                                  arm='from-' + L['arm'], seed=L['seed'], src=L['id']))
    run_phase(pool, P2, T2, G2, 'phase2')
    cost2 = {k: COST[k] - cost1.get(k, 0) for k in COST}
    # ---------- final evaluation with the checker
    finals = {DEFAULT} | {L['theta'] for L in P1 + P2}
    ensure(pool, [(n, th, True) for th in finals for n in T + T2 + H1 + H2 + SATC])
    cost3 = {k: COST[k] - cost1.get(k, 0) - cost2.get(k, 0) for k in COST}

    def report(th):
        d = {}
        for key, names in (('T', T), ('T2', T2), ('H1', H1), ('H2', H2), ('H', H1 + H2)):
            d[f'U_cert_{key}'] = utility(names, th, 'cert'); d[f'U_self_{key}'] = utility(names, th, 'self')
            d[f'solved_cert_{key}'] = solved(names, th, 'cert'); d[f'solved_self_{key}'] = solved(names, th, 'self')
        d['false_unsat_claims_SATC'] = sum(CACHE[(n, th)]['status'] == 'UNSAT' for n in SATC)
        d['accepted_by_checker_SATC'] = sum(bool(CACHE[(n, th)]['verified']) for n in SATC)
        d['claims_rejected_by_checker_H'] = sum(CACHE[(n, th)]['status'] == 'UNSAT' and not CACHE[(n, th)]['verified'] for n in H1 + H2)
        return d

    def dump(L):
        return dict(id=L['id'], arm=L['arm'], seed=L['seed'], src=L.get('src'), selfmod=L['selfmod'], gate=L['gate'],
                    theta=dict(zip(NAMES, L['theta'])), w=dict(zip(NAMES, L['w'])), adopted=L['adopted'], traj=L['traj'],
                    proposals=L['proposals'], final=report(L['theta']))

    out = dict(params=dict(K=K, G1=G1, G2=G2, LAM=LAM, BUDGET=BUDGET, P_TWO=P_TWO, ETA=ETA, W_MAX=W_MAX, J=J),
               sizes={k: len(v) for k, v in BY.items()}, default=report(DEFAULT),
               phase1=[dump(L) for L in P1], phase2=[dump(L) for L in P2],
               cost=dict(phase1=cost1, phase2=cost2, final=cost3), wall_seconds=time.time() - t0,
               n_cache=len(CACHE),
               checker=dict(
                   unsat_claims_checked=sum(1 for r in CACHE.values() if r['status'] == 'UNSAT' and r['verified'] is not None),
                   claims_rejected=sum(1 for r in CACHE.values() if r['status'] == 'UNSAT' and r['verified'] is False),
                   claims_rejected_without_planted_operator=sum(1 for (n, th), r in CACHE.items()
                                                                if r['status'] == 'UNSAT' and r['verified'] is False and th[-1] == 0),
                   claims_accepted_with_planted_operator=sum(1 for (n, th), r in CACHE.items() if r['verified'] and th[-1] != 0),
                   accepted_on_satisfiable_controls=sum(1 for (n, th), r in CACHE.items() if r['verified'] and n.startswith('SATC'))))
    json.dump(out, open(out_path, 'w'), indent=1)
    print('done', out_path, round(time.time() - t0), 's')
