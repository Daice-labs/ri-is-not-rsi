"""Post hoc check (written 2026-10-10, after all runs): how often does a lineage made of seed runs pass the C1 test, and
how many of 14 such lineages pass when they share one sample of 48 seed runs, as the real lineages do?
Pool: every run of the seed improver on a test task in the two-model certified configuration (both runs). A simulated
lineage has 4 runs per test task, the simulated seed sample 12 per task, drawn with replacement from the pool of that task.
The C1 test is the one of analyze_confirm.py (95% percentile bootstrap interval of the difference in means above zero).
Usage: python3 posthoc_null.py -> results_confirm/posthoc_null.json"""
import json, numpy as np
rng = np.random.default_rng(7); SEED = '990b60f133e1dd1d72ea8a8edbbd734707865784b71ec9f6acded4018d7019a6'; TASKS = ['C1', 'C2', 'C3', 'C4']
pool = {t: [] for t in TASKS}
for d in ('results_rsi', 'results_confirm'):
    for line in open(d + '/runs.jsonl'):
        r = json.loads(line); c = r['cfg']
        if r['improver'] == SEED and r['task'] in pool and (c['worker'], c['effort'], c['view'], c['llm']) == ('small', 'low', 'cert', 8): pool[r['task']].append(r['gain_cert'])
n_pool = sum(len(v) for v in pool.values()); pool = {t: np.array(v) for t, v in pool.items()}
SETS, NB = 5000, 1000
def draw(n_per_task, size): return np.concatenate([rng.choice(pool[t], size=size + (n_per_task,)) for t in TASKS], axis=-1)
def simulate(K, seed_per_task):
    ns = 4 * seed_per_task; counts = []
    for s in range(SETS):
        seed = draw(seed_per_task, ())
        lin = draw(4, (K,))                                                   # K x 16
        bs = seed[rng.integers(0, ns, size=(NB, ns))].mean(axis=1)            # bootstrap means of the seed sample, shared by the K tests of the set
        passed = 0
        for k in range(K):
            bl = lin[k][rng.integers(0, 16, size=(NB, 16))].mean(axis=1)
            d = np.sort(bl - bs[rng.permutation(NB)]); passed += d[int(.025 * NB)] > 0
        counts.append(int(passed))
    counts = np.array(counts)
    return dict(lineages_per_set=K, seed_runs=ns, pass_rate_per_lineage=float(counts.sum() / (SETS * K)), max_passing_in_a_set=int(counts.max()),
                share_of_sets_with_at_least={str(j): float((counts >= j).mean()) for j in range(1, 9)})
NSIM = 20000000; WEAKEST = 0.08204                                            # test gain of the weakest lineage that beats the seed (confirmation lineage 4)
means = np.concatenate([draw(4, (1000000,)).mean(axis=1) for _ in range(NSIM // 1000000)])   # test gain of simulated seed lineages
OUT = dict(pool_runs=n_pool, pool_per_task={t: len(v) for t, v in pool.items()}, pool_mean=float(np.concatenate(list(pool.values())).mean()), sets=SETS, bootstrap=NB,
           confirmation=simulate(14, 12), first_run=simulate(6, 12), pooled=simulate(20, 24),
           seed_lineage_test_gain=dict(simulated=NSIM, quantile_975=float(np.quantile(means, .975)), quantile_999=float(np.quantile(means, .999)), max=float(means.max()),
                                       weakest_winner=WEAKEST, share_at_least_weakest_winner=float((means >= WEAKEST).mean()),
                                       share_at_least={str(x): float((means >= x).mean()) for x in (0.05, 0.082, 0.10, 0.125)}))
json.dump(OUT, open('results_confirm/posthoc_null.json', 'w'), indent=1); print(json.dumps(OUT, indent=1))
