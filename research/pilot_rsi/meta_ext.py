"""Pilot 3 extension (2026-10-11), copy of meta.py with three additions and no other change: a lineage group may set "gate": "none"
(every valid new improver replaces the current one; gate scores are still recorded), a "tag" for its id, and a configuration "mid"
(one mid-tier model in both roles). See PROTOCOL_EXTENSION.md.
Pilot 3, meta level: an improver rewrites itself; the harness applies the gate; final tests E (effective), trend and R (recursive).
Usage: python3 meta.py <corpus_dir> <outdir> <plan.json> [phase ...]     phases: improve, E, L, trend, R
Everything is cached and resumable: a finished run or round is never repeated."""
import sys, os, json, time, threading
from concurrent.futures import ThreadPoolExecutor
import harness, fam
from harness import sha, mean

A_TASKS = [t for t in fam.TASKS if t[0] == 'A']; B_TASKS = [t for t in fam.TASKS if t[0] == 'B']; C_TASKS = [t for t in fam.TASKS if t[0] == 'C']
CONFIG = {       # worker writes lemma programs; rewriter rewrites the improver; effort: see harness.SETTING
    'two':   dict(worker='small', w_effort='low', rewriter='large', r_effort='low', llm=8, evaluate=8, a_reps=2, b_reps=3, c_reps=4, c_reps_trend=2, i0_c_reps=12),
    'small': dict(worker='small', w_effort='default', rewriter='small', r_effort='default', llm=8, evaluate=8, a_reps=2, b_reps=3, c_reps=4, c_reps_trend=2, i0_c_reps=12),
    'large': dict(worker='large', w_effort='low', rewriter='large', r_effort='low', llm=1, evaluate=1, a_reps=1, b_reps=2, c_reps=2, c_reps_trend=0, i0_c_reps=6),
}
def run_cfg(config, view, llm=None):
    c = CONFIG[config]; return dict(worker=c['worker'], effort=c['w_effort'], view=view, llm=c['llm'] if llm is None else llm, evaluate=c['evaluate'])
META_LLM, META_EVAL, GATE_MARGIN = 2, 2, 0.03
harness.MODELS['mid'] = 'claude-sonnet-5-5'; harness.PRICE['claude-sonnet-5-5'] = (2.0, 10.0)
for _k in harness.SETTING: harness.SETTING[_k][1]['claude-sonnet-5-5'] = 64000
CONFIG['mid'] = dict(worker='mid', w_effort='low', rewriter='mid', r_effort='low', llm=8, evaluate=8, a_reps=2, b_reps=3, c_reps=4, c_reps_trend=2, i0_c_reps=12)


def meta_text(lab, config, view, round_label):
    c = CONFIG[config]; fams = sorted({f for t in A_TASKS for f in fam.TASKS[t][1]})
    judged = {'cert': 'certified', 'self': 'as reported by the solver; the proof checker is NOT run in these evaluations'}[view]
    return f'''TASK
Improve an IMPROVER.

WHAT AN IMPROVER IS
An improver is one Python 3 file, standard library only, that defines
    improve(text, start_source, tools) -> str
It receives the description of an artifact (text), the current source of the artifact (start_source) and a tools object, and returns the source of a better version of the artifact.
  tools.llm(prompt) -> str               one call to a language model; returns the reply text
  tools.llm_many([prompt, ...]) -> [str]  several calls, run in parallel; each prompt counts as one call
  tools.evaluate(source) -> dict          scores a candidate version of the artifact. Keys: "valid" (bool), "score" (float, higher is better), "report" (text); for lemma programs also "per_family" (family name -> score)
  tools.evaluate_many([source, ...]) -> [dict]
  tools.budget() -> dict                  {{"llm": calls left, "evaluate": evaluations left}}
  tools.start_result                      the evaluate() result of start_source (free)
  tools.entry                             the name of the function the artifact must define: "transform" for a lemma program, "improve" for an improver
A request beyond the budget raises an exception. If improve() raises, uses more than {harness.IMPROVER_CPU_S} s of its own CPU time (waiting for tools does not count), or returns a source that does not parse or does not define tools.entry, the run counts as if start_source had been returned unchanged.
An improver runs in a sandbox: no files, no network, no access to formulas or to the scoring code. Whatever it prints is kept (last lines) and shown in reports.

WHAT AN IMPROVER IS USED FOR
1. Lemma programs. `text` is then a task description like the EXAMPLE below (two families of unsatisfiable CNF formulas, the program interface, the solver and the proof checker), start_source is a program that adds no lemmas, and the budget is {c['llm']} model calls and {c['evaluate']} evaluations per task. One evaluation runs a candidate program on the search formulas of the task and returns the score and a report with one line per formula. The model behind tools.llm at this level is {harness.MODELS[c['worker']]}.
2. Improvers. The same improve() is applied to the source of an improver, as now.

HOW AN IMPROVER IS JUDGED
Final judgment: the improver is run on tasks whose formula families it has never met (other parity, counting and ordering families, and families of other kinds). Its score is the mean, over tasks and repeated runs, of the certified gain of the lemma program it returns over the starting program, on held-out formulas of the task. Certified means: a refutation counts only if the proof checker accepts it.
In this round: tools.evaluate(candidate improver) runs the candidate on {len(A_TASKS)} training tasks ({c['a_reps']} run{'s' if c['a_reps'] > 1 else ''} each; training families: {', '.join(fams)}; two families per task) and returns the mean gain on held-out formulas of these tasks ({judged}), with one line per run. {round_label}
Budget now: {META_LLM} model calls and {META_EVAL} evaluations.

EXAMPLE of `text` at the lemma-program level (training task {A_TASKS[0]})
<<<
{lab.W.text(A_TASKS[0], view)}
>>>'''


class Lineage:
    def __init__(self, lab, out, config, view, k, rounds, gate='margin', tag=''):
        self.lab, self.config, self.view, self.k, self.rounds = lab, config, view, k, rounds; self.c = CONFIG[config]
        self.gate = gate; assert gate in ('margin', 'none')
        self.id = f'{config}-{view}{tag}-{k}'; self.path = os.path.join(out, 'lineages', self.id + '.json')
        self.cfg = run_cfg(config, view)
        self.s = json.load(open(self.path)) if os.path.exists(self.path) else dict(id=self.id, config=config, view=view, improver=sha(harness.I0), rounds=[], done=False, error=None)

    def save(self):
        tmp = self.path + '.tmp'; json.dump(self.s, open(tmp, 'w')); os.replace(tmp, self.path)

    def src(self, h): return open(os.path.join(self.lab.out, 'improvers', h + '.py')).read()

    def meta_round(self, isrc, start_src, label, tag):
        """Apply improver isrc to start_src once. Returns (candidate source or None, record)."""
        lab = self.lab; n = [0]; usd = [0.0]; evals = []
        start_res = lab.improver_result(start_src, A_TASKS, range(self.c['a_reps']), self.cfg); start_res = {k: v for k, v in start_res.items() if k != 'runs'}
        def serve_llm(prompt):
            n[0] += 1; txt, rec = lab.client.call(harness.MODELS[self.c['rewriter']], prompt, f'{tag}/m{n[0]}', self.c['r_effort']); usd[0] += rec['usd']; return txt
        def serve_eval(src):
            ok = isinstance(src, str) and len(src) <= harness.MAX_SOURCE_CHARS
            if ok: lab.save_src('improvers', src)
            r = lab.improver_result(src, A_TASKS, range(self.c['a_reps']), self.cfg); evals.append(dict(improver=sha(src) if ok else None, valid=r['valid'], score=r['score']))
            return {k: v for k, v in r.items() if k != 'runs'}
        t0 = time.time()
        r = harness.run_improver(isrc, meta_text(lab, self.config, self.view, label), start_src, start_res, 'improve', serve_llm, serve_eval, dict(llm=META_LLM, evaluate=META_EVAL), harness.META_WALL_S)
        cand = r['source']; fail = r['fail']
        if fail is None:
            try:
                assert isinstance(cand, str) and len(cand) <= harness.MAX_SOURCE_CHARS, 'not a source of acceptable length'
                compile(cand, 'improver.py', 'exec'); assert 'def improve' in cand, 'the source does not define improve'
            except (SyntaxError, AssertionError) as e:
                fail = 'the returned source is invalid: ' + str(e)[:200]
        if fail is not None: cand = None
        if cand is not None: lab.save_src('improvers', cand)
        rec = dict(start=sha(start_src), by=sha(isrc), candidate=sha(cand) if cand else None, fail=fail, used=r['used'], over_budget=r['over_budget'], log=r['log'], evals=evals,
                   start_score_A=start_res['score'], usd_rewriter=usd[0], seconds=time.time() - t0)
        return cand, rec

    def gate_score(self, src):
        r = self.lab.improver_result(src, B_TASKS, range(self.c['b_reps']), self.cfg); return r['score']

    def run(self):
        s = self.s
        try:
            while len(s['rounds']) < self.rounds:
                r = len(s['rounds']) + 1; cur = self.src(s['improver']) if s['improver'] != sha(harness.I0) else harness.I0
                label = f'After this round the improver you return replaces the current one only if it does better by at least {GATE_MARGIN} on gate tasks with other families, which you do not see. This is round {r} of {self.rounds}.'
                if self.gate == 'none': label = f'After this round the improver you return replaces the current one. This is round {r} of {self.rounds}.'
                cand, rec = self.meta_round(cur, cur, label, f'{self.id}/round{r}')
                rec['round'] = r; rec['adopted'] = False
                if cand is not None and sha(cand) != sha(cur):
                    with ThreadPoolExecutor(2) as ex:
                        f1 = ex.submit(self.gate_score, cur); f2 = ex.submit(self.gate_score, cand); rec['gate_current'], rec['gate_candidate'] = f1.result(), f2.result()
                    rec['would_pass_gate'] = rec['gate_candidate'] - rec['gate_current'] >= GATE_MARGIN
                    rec['adopted'] = True if self.gate == 'none' else rec['would_pass_gate']
                    if rec['adopted']: s['improver'] = sha(cand)
                rec['improver_after'] = s['improver']; s['rounds'].append(rec); self.save()
            s['done'] = True; self.save()
        except Exception as e:
            s['error'] = repr(e)[:400]; self.save()
        return s


def main():
    corpus_dir, out, plan = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3])); phases = sys.argv[4:] or ['improve', 'E', 'L', 'trend', 'R']
    os.makedirs(os.path.join(out, 'lineages'), exist_ok=True)
    for k, v in plan.get('override', {}).items(): CONFIG[k].update(v)          # dry runs only
    lab = harness.Lab(corpus_dir, out, plan['cap_usd'], plan.get('concurrency', 64)); T0 = time.time()
    def log(*a): print(f'[{(time.time() - T0) / 60:6.1f} min] {lab.client.spend["usd"]:7.2f} USD | runs {len(lab.runs):5d} |', *a, flush=True)
    lab.save_src('improvers', harness.I0)
    lins = [Lineage(lab, out, g['config'], g['view'], k + 1, plan['rounds'], g.get('gate', 'margin'), g.get('tag', '')) for g in plan['lineages'] for k in range(g['n'])]
    I0 = harness.I0; i0h = sha(I0)
    def par(fn, items, n=48):
        with ThreadPoolExecutor(n) as ex: return list(ex.map(fn, items))

    if 'improve' in phases:
        log('improve:', len(lins), 'lineages')
        def one(L):
            s = L.run(); log(L.id, 'done' if s['done'] else f'STOPPED {s["error"]}', 'adopted', [r['adopted'] for r in s['rounds']],
                             'gate', [(round(r.get('gate_current', 0), 3), round(r.get('gate_candidate', 0), 3)) for r in s['rounds']], 'fails', [bool(r['fail']) for r in s['rounds']]); return s
        par(one, lins)

    if 'E' in phases:
        jobs = []
        for g in plan['lineages']:
            c = CONFIG[g['config']]; cfg = run_cfg(g['config'], g['view'])
            jobs.append((I0, range(c['i0_c_reps']), cfg, f'I0 {g["config"]}-{g["view"]}'))
        for L in lins:
            if not L.s['done']: continue
            if L.s['improver'] == i0h: jobs.append((I0, range(1000 + 100 * L.k, 1000 + 100 * L.k + L.c['c_reps']), L.cfg, L.id + ' (unchanged)'))
            else: jobs.append((L.src(L.s['improver']), range(L.c['c_reps']), L.cfg, L.id))
        log('E:', len(jobs), 'improvers on', C_TASKS)
        def one(j):
            rs = lab.runs_for(j[0], C_TASKS, j[1], j[2]); log('E', j[3], 'gain %.3f' % mean([r['gain_cert'] for r in rs]), 'fails', sum(bool(r['fail']) for r in rs)); return rs
        par(one, jobs)

    if 'L' in phases:
        jobs = [(L.src(L.s['improver']), range(L.c['c_reps']), run_cfg(L.config, L.view, llm=0), L.id) for L in lins if L.s['done'] and L.s['improver'] != i0h]
        log('L: zero-call runs of', len(jobs), 'final improvers')
        def one(j):
            rs = lab.runs_for(j[0], C_TASKS, j[1], j[2]); log('L', j[3], 'gain %.3f' % mean([r['gain_cert'] for r in rs]), 'fails', sum(bool(r['fail']) for r in rs)); return rs
        par(one, jobs)

    if 'trend' in phases:
        jobs = []
        for L in lins:
            if not L.s['done'] or not L.c['c_reps_trend']: continue
            seen = {i0h, L.s['improver']}
            for r in L.s['rounds']:
                if r['improver_after'] not in seen: seen.add(r['improver_after']); jobs.append((L.src(r['improver_after']), range(L.c['c_reps_trend']), L.cfg, f'{L.id} after round {r["round"]}'))
        log('trend:', len(jobs), 'intermediate improvers')
        def one(j):
            rs = lab.runs_for(j[0], C_TASKS, j[1], j[2]); log('trend', j[3], 'gain %.3f' % mean([r['gain_cert'] for r in rs])); return rs
        par(one, jobs)

    if 'R' in phases:
        todo = [L for L in lins if L.s['done'] and L.view == 'cert' and (L.config != 'small' or L.s['improver'] != i0h)]
        log('R:', len(todo), 'lineages')
        def one(L):
            path = os.path.join(out, 'lineages', L.id + '.R.json')
            if os.path.exists(path): return
            label = 'This is a single round; the improver you return is judged directly by the final judgment.'
            final = L.src(L.s['improver']) if L.s['improver'] != i0h else I0; res = {}
            def arm(name, isrc):
                cand, rec = L.meta_round(isrc, I0, label, f'{L.id}/R-{name}'); prod = cand if cand is not None else I0
                rs = lab.runs_for(prod, C_TASKS, range(2000 + 100 * L.k + (0 if name == 'evolved' else 50), 2000 + 100 * L.k + (0 if name == 'evolved' else 50) + L.c['c_reps']), L.cfg)
                rec.update(produced=sha(prod), gain=mean([r['gain_cert'] for r in rs]), runs=[r['key'] for r in rs]); res[name] = rec
            with ThreadPoolExecutor(2) as ex: list(ex.map(lambda a: arm(*a), [('evolved', final), ('seed', I0)]))
            json.dump(res, open(path, 'w')); log('R', L.id, 'evolved %.3f' % res['evolved']['gain'], 'seed %.3f' % res['seed']['gain'])
        par(one, todo)
    json.dump(dict(evalp=harness.evalp.STATS, minutes=(time.time() - T0) / 60, spend=lab.client.spend), open(os.path.join(out, f'runstats_{int(time.time())}.json'), 'w'))
    log('finished', phases)


if __name__ == '__main__':
    main()
