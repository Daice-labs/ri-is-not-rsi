"""Trusted wrapper, run as an unprivileged user inside the jail: python3 -I wrapper.py <program.py> <instance.cnf>
Reads the formula, calls transform(nvars, clauses) of the program, writes one JSON object to stdout."""
import sys, json, traceback
real = sys.stdout; sys.stdout = sys.stderr
res = {}
try:
    nv = 0; cl = []
    for line in open(sys.argv[2]):
        if line.startswith('p'): nv = int(line.split()[2])
        elif line[0] not in 'c\n':
            c = [int(x) for x in line.split()[:-1]]
            if c: cl.append(c)
    ns = {'__name__': 'program'}
    exec(compile(open(sys.argv[1]).read(), 'program.py', 'exec'), ns)
    out = ns['transform'](nv, cl)
    if not isinstance(out, dict): raise TypeError('transform must return a dict, got ' + type(out).__name__)
    lem = out.get('lemmas') or []
    res['lemmas'] = [[int(l) for l in c] for c in lem]
    res['options'] = {str(k): int(v) for k, v in (out.get('options') or {}).items()}
    res['log'] = str(out.get('log') or '')[:300]
except MemoryError:
    res = {'error': 'MemoryError'}
except BaseException:
    res = {'error': traceback.format_exc()[-700:]}
real.write(json.dumps(res, separators=(',', ':')))
real.flush()
