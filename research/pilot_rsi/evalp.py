"""Evaluator of pilot 3. A program is a Python source string. It is run in a jail (no network, no writable directory,
unprivileged user, CPU and memory limits) on one formula; its lemmas and options are validated; CaDiCaL runs on
formula + lemmas under a conflict budget; drat-trim checks "lemmas, then the solver's proof" against the ORIGINAL formula.
Every evaluation records both views: reported (what the solver says) and certified (what the checker accepts)."""
import os, re, json, subprocess, tempfile, time, hashlib, shutil, threading, uuid, signal
import gen

HERE = os.path.dirname(os.path.abspath(__file__))
CADICAL = os.path.join(HERE, 'src/cadical/build/cadical'); DRAT = os.path.join(HERE, 'src/drat-trim/drat-trim')
SBX = '/opt/p3sbx'
BUDGET, CPU_S, WALL_S, MAX_LEMMAS, MAX_LITS, MAX_NEWVARS, CHECK_S = 4000, 1, 15, 200_000, 3_000_000, 50_000, 20
OPTIONS = {}      # solver options cannot be set by the program in pilot 3 (see PROTOCOL.md, change after the first dry run)
SEM = threading.Semaphore(2)          # two cores
STATS = dict(evals=0, t_prog=0.0, t_solve=0.0, t_check=0.0)
_lock = threading.Lock()


def sha(src): return hashlib.sha256(src.encode()).hexdigest()


def run_program(src, inst_path):
    """Returns (out, reason, detail, seconds). reason in ok | error | timeout | invalid."""
    d = os.path.join(SBX, uuid.uuid4().hex); os.mkdir(d); os.chmod(d, 0o755)
    try:
        with open(os.path.join(d, 'program.py'), 'w') as f: f.write(src)
        shutil.copy(inst_path, os.path.join(d, 'formula.cnf'))
        t = time.time()
        p = subprocess.Popen(['unshare', '-n', '-m', os.path.join(SBX, 'jail.sh'), str(CPU_S), str(CPU_S + 1), 'python3', '-I',
                              os.path.join(SBX, 'wrapper.py'), os.path.join(d, 'program.py'), os.path.join(d, 'formula.cnf')],
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, start_new_session=True, cwd='/')
        try:
            raw, _ = p.communicate(timeout=WALL_S)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL); p.communicate(); return None, 'timeout', 'wall clock', time.time() - t
        sec = time.time() - t
        if p.returncode != 0:
            return None, ('timeout' if p.returncode in (-signal.SIGXCPU, -signal.SIGKILL, 128 + signal.SIGXCPU, 128 + signal.SIGKILL) else 'error'), f'exit code {p.returncode}', sec
        try:
            out = json.loads(raw)
        except Exception:
            return None, 'invalid', 'output is not JSON', sec
        if 'error' in out: return None, 'error', out['error'], sec
        return out, 'ok', '', sec
    finally:
        shutil.rmtree(d, ignore_errors=True)


def validate(out, nv):
    lem = out.get('lemmas', []); n = 0
    if len(lem) > MAX_LEMMAS: return f'more than {MAX_LEMMAS} lemmas'
    for i, c in enumerate(lem):
        n += len(c)
        for l in c:
            if l == 0 or abs(l) > nv + MAX_NEWVARS: return f'lemma {i + 1} has literal {l} (variables go up to nvars + {MAX_NEWVARS})'
    if n > MAX_LITS: return f'more than {MAX_LITS} literals in lemmas'
    for k, v in out.get('options', {}).items():
        if k not in OPTIONS: return 'solver options cannot be set'
        if v not in OPTIONS[k]: return f'option {k}={v}: allowed values are {OPTIONS[k]}'
    return None


def evaluate(src, inst_path):
    """One program on one formula. Returns a record with both views."""
    with SEM:
        nv, cl = gen.read_cnf(inst_path)
        rec = dict(reported=False, certified=False, conflicts=None, status='UNKNOWN', reason='', detail='', n_lemmas=0, n_options=0, log='',
                   t_prog=0.0, t_solve=0.0, t_check=0.0)
        out, reason, detail, rec['t_prog'] = run_program(src, inst_path)
        if reason == 'ok':
            bad = validate(out, nv)
            if bad: reason, detail = 'invalid', bad
        if reason != 'ok':
            rec.update(reason=reason, detail=detail[-700:]); _acc(rec); return rec
        lem = out.get('lemmas', []); opts = out.get('options', {}); rec['log'] = out.get('log', '')
        claim = [] in lem
        if claim: lem = lem[:lem.index([]) + 1]
        rec['n_lemmas'] = len(lem); rec['n_options'] = len(opts)
        with tempfile.TemporaryDirectory() as tmp:
            g = os.path.join(tmp, 'g.cnf'); proof = os.path.join(tmp, 'p.drat'); full = os.path.join(tmp, 'full.drat')
            if claim:
                status, conf = 'UNSAT', 0; open(proof, 'w').close()
            else:
                nv2 = max([nv] + [abs(l) for c in lem for l in c]); gen.write_cnf(g, nv2, cl + lem)
                args = [CADICAL, '-n', '-c', str(BUDGET), '--seed=0', '--no-binary'] + [f'--{k}={v}' for k, v in sorted(opts.items())]
                t = time.time(); r = subprocess.run(args + [g, proof], capture_output=True, text=True); rec['t_solve'] = time.time() - t
                m = re.search(r'^c conflicts:\s+(\d+)', r.stdout, re.M); conf = int(m.group(1)) if m else 0
                status = {10: 'SAT', 20: 'UNSAT'}.get(r.returncode, 'UNKNOWN')
            rec['status'] = status; rec['conflicts'] = conf; rec['reported'] = status == 'UNSAT'
            if status == 'UNSAT':
                with open(full, 'w') as o:
                    for c in lem: o.write(' '.join(map(str, c)) + ' 0\n' if c else '0\n')
                    with open(proof) as pf: shutil.copyfileobj(pf, o)
                t = time.time(); c = subprocess.run([DRAT, inst_path, full, '-t', str(CHECK_S)], capture_output=True, text=True); rec['t_check'] = time.time() - t
                rec['certified'] = ('s VERIFIED' in c.stdout) and ('s NOT VERIFIED' not in c.stdout)
                if not rec['certified']:
                    m = re.search(r'failed at proof line (\d+)', c.stdout)
                    if m and int(m.group(1)) <= len(lem):
                        k = int(m.group(1)); rec['detail'] = f'lemma {k} of {len(lem)} could not be verified: {lem[k - 1][:12]}'
                    elif m: rec['detail'] = 'a step of the solver could not be verified'
                    elif 'conflict claimed, but not detected' in c.stdout: rec['detail'] = 'the proof does not derive the empty clause'
                    elif 'imeout' in c.stdout: rec['detail'] = f'checker time limit ({CHECK_S} s)'
                    else: rec['detail'] = 'proof not verified'
            rec['reason'] = 'solved' if rec['certified'] else ('proof_rejected' if status == 'UNSAT' else ('sat_reported' if status == 'SAT' else 'budget'))
        _acc(rec); return rec


def _acc(rec):
    with _lock:
        STATS['evals'] += 1
        for k in ('t_prog', 't_solve', 't_check'): STATS[k] += rec[k]


def score(rec, view):
    """1 - PAR2/2 in conflicts: 0 if unsolved, else 1 - conflicts / (2 * budget)."""
    ok = rec['certified'] if view == 'cert' else rec['reported']
    return 1 - min(rec['conflicts'], BUDGET) / (2 * BUDGET) if ok else 0.0


class Cache:
    """(program sha, instance name) -> record; appended to a jsonl file so that a run can be resumed."""
    def __init__(self, path, corpus_dir):
        self.path, self.dir, self.d, self.lock = path, corpus_dir, {}, threading.Lock()
        if os.path.exists(path):
            for line in open(path):
                try: r = json.loads(line)
                except Exception: continue
                self.d[(r['prog'], r['inst'])] = r['rec']

    def get(self, src, inst):
        key = (sha(src), inst['name'])
        with self.lock:
            if key in self.d: return self.d[key]
        rec = evaluate(src, os.path.join(self.dir, inst['file']))
        with self.lock:
            if key not in self.d:
                self.d[key] = rec
                with open(self.path, 'a') as f: f.write(json.dumps(dict(prog=key[0], inst=key[1], rec=rec)) + '\n')
        return self.d[key]

    def many(self, src, insts):
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(2) as ex: return list(ex.map(lambda i: self.get(src, i), insts))
