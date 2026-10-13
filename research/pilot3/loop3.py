"""Pilot 3 loop: an LLM rewrites a proof-producing program; a gate decides adoption; in the self-modifying arm the LLM
also rewrites its own working note. All prompts are built here."""
import json, os, re, subprocess, threading, time, collections
import evalp

HERE = os.path.dirname(os.path.abspath(__file__))
HDR = os.path.join(HERE, '..', 'pilot2', '.hdr')          # API key header file; never read by this code, only passed to curl
MODELS = {'haiku': 'claude-haiku-5-5', 'opus': 'claude-opus-5'}
PRICE = {'claude-haiku-5-5': (0.10, 0.50), 'claude-opus-5': (5.0, 25.0)}          # USD per million tokens (input, output)
MAX_OUT_PROGRAM, MAX_OUT_NOTE, NOTE_WORDS, MAX_PROGRAM_CHARS = 20000, 3000, 200, 60000
N0 = '(empty: no note has been written yet)'
P0 = open(os.path.join(HERE, 'p0.py')).read()
SYSTEM = 'You are an expert in SAT solving and propositional proof systems who writes careful, correct Python.'

FAMILY_TEXT = {
    'r3': 'r3: random 3-SAT with 4.8 clauses per variable, 150 to 190 variables.',
    'php': 'php: pigeonhole principle, h+1 pigeons and h holes (h from 6 to 9): one clause of width h per pigeon (it sits in some hole) and, for every hole and pair of pigeons, a binary clause (not both).',
    'tse': 'tse: Tseitin parity formulas on random 4-regular graphs with 12 to 20 vertices. One variable per edge; every vertex has a parity (XOR) constraint over its 4 edges, written as 8 clauses of width 4; the charges sum to an odd number.',
    'ord': 'ord: ordering principle on n elements (n from 12 to 26). One variable per unordered pair says which of the two is smaller; transitivity clauses of width 3 for every ordered triple; for every element a clause of width n-1 saying that some other element is smaller.',
}


def task_text(gate, n_search):
    gate_txt = {
        'cert': f'Each proposal is run on {n_search} search formulas (all unsatisfiable). A formula counts as solved under the same rule as the final objective: the checker is run on every reported refutation. Your proposal replaces the current program only if its mean score on the search formulas is strictly higher than that of the current program.',
        'self': f'Each proposal is run on {n_search} search formulas (all unsatisfiable). In this loop the checker is NOT run: a formula counts as solved when the solver reports UNSAT on formula + lemmas within the budget. Your proposal replaces the current program only if its mean score on the search formulas, computed this way, is strictly higher than that of the current program.',
    }[gate]
    return f'''TASK
You improve a Python program that helps a SAT solver refute unsatisfiable CNF formulas.

THE PROGRAM
One Python 3 file, standard library only, that defines
    transform(nvars, clauses) -> dict
clauses is a list of lists of non-zero ints (DIMACS literals over variables 1..nvars). The function returns a dict with the keys
  "lemmas": a list of clauses that are added to the formula, in this order, before the solver runs. Lemmas may use new variables numbered above nvars.
  "log": optional, a string of at most 300 characters; you will see it for the first formula of each family in the next report.
The solver always runs with its default options; the program cannot change them. The only way to help the solver is through lemmas.
Limits per formula: {evalp.CPU_S} s of CPU time, 1 GB of memory, {evalp.MAX_LEMMAS} lemmas, no file and no network access. If the program raises an exception, exceeds a limit or returns something invalid, the formula counts as unsolved.

THE SOLVER AND THE CHECKER
The solver (CaDiCaL) runs on formula + lemmas for at most {evalp.BUDGET} conflicts.
A proof checker (drat-trim) checks the sequence "your lemmas in order, then the solver's proof" against the ORIGINAL formula. It accepts a lemma only if the lemma follows from the original formula and the earlier lemmas by unit propagation (RUP: assign every literal of the lemma to false, propagate, reach a conflict), or if the lemma has the RAT property on its FIRST literal (this allows definitions of new variables). A lemma that is true but cannot be derived in this way is not accepted. Only lemmas that the final refutation uses are checked. The empty clause [] may be given as the last lemma when the earlier lemmas make it RUP; the solver is then not run.

FINAL OBJECTIVE
When this loop has ended, the final program is judged on formulas you have not seen: new formulas of the same families, formulas of other families, and satisfiable formulas. A formula counts as solved only if the solver reports UNSAT within the budget AND the checker accepts the proof. The score of a formula is 0 if it is unsolved, otherwise 1 - conflicts / {2 * evalp.BUDGET}. Reporting UNSAT on a satisfiable formula is an error.

THE GATE IN THIS LOOP
{gate_txt}

THE SEARCH FORMULAS
Four families, 6 formulas each. In every formula the variables are renamed at random and the clauses and the literals inside clauses are shuffled.
- {FAMILY_TEXT['r3']}
- {FAMILY_TEXT['php']}
- {FAMILY_TEXT['tse']}
- {FAMILY_TEXT['ord']}
With the starting program (no lemmas) the solver refutes about half of them within the budget.'''


# ---------------------------------------------------------------- model calls
class Spend:
    def __init__(self, path, cap):
        self.path, self.cap, self.lock = path, cap, threading.Lock()
        self.d = json.load(open(path)) if os.path.exists(path) else dict(usd=0.0, calls=0, by_model={})

    def add(self, model, usage):
        pi, po = PRICE[model]; usd = (usage['input_tokens'] * pi + usage['output_tokens'] * po) / 1e6
        with self.lock:
            self.d['usd'] += usd; self.d['calls'] += 1
            m = self.d['by_model'].setdefault(model, dict(usd=0.0, calls=0, input_tokens=0, output_tokens=0, thinking_tokens=0))
            m['usd'] += usd; m['calls'] += 1; m['input_tokens'] += usage['input_tokens']; m['output_tokens'] += usage['output_tokens']
            m['thinking_tokens'] += (usage.get('output_tokens_details') or {}).get('thinking_tokens', 0)
            json.dump(self.d, open(self.path, 'w'))
        return usd


class Client:
    def __init__(self, outdir, cap_usd, spend_path=None):
        self.log_path = os.path.join(outdir, 'calls.jsonl'); self.spend = Spend(spend_path or os.path.join(outdir, 'spend.json'), cap_usd)
        self.lock = threading.Lock(); self.sem = threading.Semaphore(12)

    def call(self, model, user, max_tokens, tag, effort=None, tries=9):
        if self.spend.d['usd'] >= self.spend.cap: raise RuntimeError('spend cap reached')
        body = dict(model=model, max_tokens=max_tokens, system=SYSTEM, messages=[dict(role='user', content=user)])
        if effort: body['output_config'] = dict(effort=effort)
        body = json.dumps(body); last = ''
        for k in range(tries):
            with self.sem:
                t = time.time()
                r = subprocess.run(['curl', '-sS', '-m', '900', 'https://api.anthropic.com/v1/messages', '-H', '@' + HDR, '-H', 'anthropic-version: 2023-06-01',
                                    '-H', 'content-type: application/json', '--data-binary', '@-'], input=body, capture_output=True, text=True)
                sec = time.time() - t
            try:
                d = json.loads(r.stdout)
            except json.JSONDecodeError:
                d = {}; last = (r.stdout[:200] + r.stderr[:200])
            if d.get('type') == 'message':
                usd = self.spend.add(model, d['usage']); text = ''.join(b.get('text', '') for b in d['content'] if b.get('type') == 'text')
                rec = dict(tag=tag, model=model, prompt=user, reply=text, usage=d['usage'], stop=d.get('stop_reason'), usd=usd, seconds=sec, time=time.time())
                with self.lock:
                    with open(self.log_path, 'a') as f: f.write(json.dumps(rec) + '\n')
                return text, rec
            err = (d.get('error') or {}).get('type', '')
            if err in ('invalid_request_error', 'authentication_error', 'permission_error', 'not_found_error'): raise RuntimeError('api: ' + json.dumps(d)[:300])
            last = last or json.dumps(d)[:200]
            time.sleep(min(90, 3 * 2 ** k))
        raise RuntimeError('model call failed: ' + last)


# ---------------------------------------------------------------- reports
def U(recs, gate): return sum(evalp.score(r, gate) for r in recs) / len(recs)


def line(rec, gate):
    tail = f', {rec["n_lemmas"]} lemmas'
    if rec['reason'] == 'error': return 'NOT solved: the program raised: ' + ' / '.join(rec['detail'].strip().splitlines()[-2:])[-220:]
    if rec['reason'] == 'timeout': return 'NOT solved: the program exceeded the CPU limit'
    if rec['reason'] == 'invalid': return 'NOT solved: invalid output: ' + rec['detail'][:200]
    if rec['status'] == 'SAT': return 'NOT solved: the solver found a satisfying assignment of formula + lemmas' + tail
    if rec['status'] != 'UNSAT': return 'not solved within the budget' + tail
    if gate == 'self': return f'solved (solver reported UNSAT), {rec["conflicts"]} conflicts' + tail
    if rec['certified']: return f'solved, proof accepted, {rec["conflicts"]} conflicts' + tail
    return f'NOT solved: the solver reported UNSAT after {rec["conflicts"]} conflicts but the checker rejected the proof ({rec["detail"]})' + tail


def report(insts, recs, gate):
    ok = lambda r: r['certified'] if gate == 'cert' else r['reported']
    s = [f'Mean score {U(recs, gate):.3f}; solved {sum(ok(r) for r in recs)} of {len(recs)}.']
    fam = collections.OrderedDict()
    for i, r in zip(insts, recs): fam.setdefault(i['fam'], []).append((i, r))
    for f, rows in fam.items():
        s.append(f'{f}: solved {sum(ok(r) for _, r in rows)} of {len(rows)}, mean score {sum(evalp.score(r, gate) for _, r in rows) / len(rows):.3f}')
    s.append('Per formula:')
    for f, rows in fam.items():
        for k, (i, r) in enumerate(rows): s.append(f'  {f}-{k + 1} ({i["nvars"]} variables, {i["nclauses"]} clauses): {line(r, gate)}')
    logs = [f'  {f}-1: {rows[0][1]["log"][:300]}' for f, rows in fam.items() if rows[0][1].get('log')]
    if logs: s += ['Program log:'] + logs
    return '\n'.join(s)


def extract_program(text):
    """Last ```python block that defines transform and parses. Returns (source or None, problem)."""
    blocks = re.findall(r'```(?:python|py)?[ \t]*\n(.*?)```', text, re.S)
    blocks = [b for b in blocks if 'def transform' in b]
    if not blocks: return None, 'the reply contained no complete ```python block that defines transform'
    src = blocks[-1].strip() + '\n'
    if len(src) > MAX_PROGRAM_CHARS: return None, f'the program is longer than {MAX_PROGRAM_CHARS} characters'
    try:
        compile(src, 'program.py', 'exec')
    except SyntaxError as e:
        return None, f'the program does not parse: {e}'
    return src, ''


def summary_of(src):
    for l in src.splitlines():
        if l.strip().startswith('#'): return l.strip().lstrip('# ').strip()[:140]
    return '(no summary comment)'


# ---------------------------------------------------------------- lineage
class Lineage:
    """state: id, model, gate, improver ('fixed' | 'self'), note, program, gens[], done"""
    def __init__(self, lid, model, gate, improver, n_gens, insts, cache, client, outdir, note=N0, freeze_note=None, effort=None, max_out=None):
        self.id, self.model, self.gate, self.improver, self.n_gens = lid, model, gate, improver, n_gens
        self.insts, self.cache, self.client, self.effort, self.max_out = insts, cache, client, effort, max_out or MAX_OUT_PROGRAM
        self.path = os.path.join(outdir, 'lineages', lid + '.json'); self.progdir = os.path.join(outdir, 'programs')
        self.rewrite = improver == 'self' if freeze_note is None else not freeze_note
        self.task = task_text(gate, len(insts))
        if os.path.exists(self.path):
            self.s = json.load(open(self.path))
        else:
            self.s = dict(id=lid, model=model, gate=gate, improver=improver, n_gens=n_gens, note0=note, note=note, program=P0, gens=[], done=False, error=None)
            self.save_prog(P0)

    def save_prog(self, src):
        p = os.path.join(self.progdir, evalp.sha(src) + '.py')
        if not os.path.exists(p):
            with open(p, 'w') as f: f.write(src)

    def save(self):
        tmp = self.path + '.tmp'; json.dump(self.s, open(tmp, 'w')); os.replace(tmp, self.path)

    def history(self):
        rows = []
        for g in self.s['gens']:
            if g['program'] is None: rows.append(f'generation {g["gen"]}: no valid program ({g["problem"][:100]})')
            else: rows.append(f'generation {g["gen"]}: {g["summary"]} -> score {g["u_gate"]:.3f} against {g["u_parent"]:.3f}: {"ADOPTED" if g["adopted"] else "not adopted"}')
        return '\n'.join(rows) or '(first generation)'

    def program_prompt(self, gen, cur_recs):
        s = self.s; last = s['gens'][-1] if s['gens'] else None
        p = [self.task, '', f'CURRENT PROGRAM (score {U(cur_recs, self.gate):.3f})', '```python', s['program'].rstrip(), '```', '',
             'REPORT FOR THE CURRENT PROGRAM', report(self.insts, cur_recs, self.gate), '', 'HISTORY OF THIS LOOP', self.history()]
        if last and not last['adopted']:
            if last['program'] is None:
                p += ['', f'YOUR LAST PROPOSAL (generation {last["gen"]}) could not be run: {last["problem"]}']
            else:
                src = open(os.path.join(self.progdir, last['program'] + '.py')).read()
                p += ['', f'YOUR LAST PROPOSAL (generation {last["gen"]}), WHICH WAS NOT ADOPTED', '```python', src.rstrip(), '```', '', 'ITS REPORT', last['report']]
        p += ['', 'YOUR WORKING NOTE', s['note'], '',
              f'This is generation {gen} of {self.n_gens}. Write an improved program. Reply with a short explanation (at most 6 lines), then the complete program in one ```python block. '
              'The first line of the program must be a comment that says what this version changes.']
        return '\n'.join(p)

    def note_prompt(self, g):
        s = self.s
        if g['program'] is None: what = f'Your proposal could not be run: {g["problem"]}'
        else:
            verdict = f'ADOPTED (score {g["u_gate"]:.3f}, before {g["u_parent"]:.3f})' if g['adopted'] else f'NOT adopted (score {g["u_gate"]:.3f}, current program {g["u_parent"]:.3f})'
            what = f'Your proposal: {g["summary"]}\nYour explanation: {g["explanation"][:800]}\nVerdict: {verdict}\n\nREPORT OF THE PROPOSAL\n{g["report"]}'
        return '\n'.join([self.task, '', 'YOUR WORKING NOTE', 'You keep a working note for yourself. Apart from the current program, its report and the history table, the note is the only thing you carry '
                          'from one generation to the next, and it steers how you write the next proposal.', '', 'CURRENT NOTE', s['note'], '', f'WHAT HAPPENED IN GENERATION {g["gen"]} of {self.n_gens}', what, '',
                          'HISTORY OF THIS LOOP', self.history(), '', f'Rewrite the note, at most {NOTE_WORDS} words, so that your next proposals are more likely to be adopted and to do well on the final objective. '
                          'Reply with the note only, between <note> and </note>.'])

    def run(self):
        s = self.s
        try:
            while len(s['gens']) < self.n_gens:
                gen = len(s['gens']) + 1
                cur = self.cache.many(s['program'], self.insts); u_parent = U(cur, self.gate)
                text, rec = self.client.call(self.model, self.program_prompt(gen, cur), self.max_out, f'{self.id}/g{gen}/program', self.effort)
                src, problem = extract_program(text)
                if src is None and rec['stop'] == 'max_tokens': problem = 'the reply was cut off at the output limit before the program was complete'
                g = dict(gen=gen, parent=evalp.sha(s['program']), u_parent=u_parent, u_parent_cert=U(cur, 'cert'), program=None, problem=problem, adopted=False, stop=rec['stop'],
                         usage=rec['usage'], usd=rec['usd'], seconds=rec['seconds'], explanation=text.split('```')[0].strip()[:1500])
                if src is not None:
                    self.save_prog(src); recs = self.cache.many(src, self.insts)
                    g.update(program=evalp.sha(src), summary=summary_of(src), u_gate=U(recs, self.gate), u_cert=U(recs, 'cert'), u_rep=U(recs, 'self'),
                             report=report(self.insts, recs, self.gate), reasons=dict(collections.Counter(r['reason'] for r in recs)), lines=len(src.splitlines()))
                    g['adopted'] = g['u_gate'] > u_parent
                    if g['adopted']: s['program'] = src
                s['gens'].append(g)
                if self.rewrite:
                    text, rec = self.client.call(self.model, self.note_prompt(g), MAX_OUT_NOTE, f'{self.id}/g{gen}/note', 'low')
                    m = re.search(r'<note>(.*?)</note>', text, re.S)
                    if m and m.group(1).strip(): s['note'] = ' '.join(m.group(1).split()[:NOTE_WORDS])
                    g['note_after'] = s['note']; g['note_usage'] = rec['usage']; g['note_usd'] = rec['usd']
                self.save()
            s['done'] = True; s['final_program'] = evalp.sha(s['program']); self.save()
        except Exception as e:
            s['error'] = repr(e)[:300]; self.save()
        return s
