import json, sys, time, collections
import evalp
C = json.load(open('dry_corpus/corpus.json')); D = 'dry_corpus'
def table(name, src, splits=('T',)):
    t = time.time(); rows = []
    for x in C:
        if x['split'] in splits:
            r = evalp.evaluate(src, f"{D}/{x['file']}"); rows.append((x, r))
    by = collections.defaultdict(list)
    for x, r in rows: by[(x['split'], x['fam'])].append(r)
    print(f'== {name}  ({time.time() - t:.1f} s)')
    for k, rs in by.items():
        print(' ', k, 'rep', sum(r['reported'] for r in rs), 'cert', sum(r['certified'] for r in rs), '/', len(rs), 'U_cert %.3f' % (sum(evalp.score(r, 'cert') for r in rs) / len(rs)),
              collections.Counter(r['reason'] for r in rs), 'lem', max(r['n_lemmas'] for r in rs), 'tprog %.2f tchk %.2f' % (max(r['t_prog'] for r in rs), max(r['t_check'] for r in rs)))
    return rows
if __name__ == '__main__':
    table('P0', open('p0.py').read(), ('T', 'H1', 'H2', 'C'))
    table('reference', open('ref_prog.py').read(), ('T', 'H1', 'H2', 'C'))
    bad = {
     'crash': 'def transform(n, c):\n    return 1/0\n',
     'loop': 'def transform(n, c):\n    while True: pass\n',
     'mem': 'def transform(n, c):\n    x = [0] * (10**10)\n    return {}\n',
     'badopt': 'def transform(n, c):\n    return {"options": {"restartint": 7}}\n',
     'empty': 'def transform(n, c):\n    return {"lemmas": [[]]}\n',
     'units': 'def transform(n, c):\n    return {"lemmas": [[v] for v in range(1, 9)]}\n',
     'spy': 'import os, glob\ndef transform(n, c):\n    s = []\n    for p in ["/tmp/claude-0", "/root", "/opt/p3sbx", os.path.dirname(os.path.abspath("program.py")), "/proc/1/environ"]:\n        try: s.append(str(os.listdir(p))[:40] if os.path.isdir(p) else open(p).read()[:40])\n        except Exception as e: s.append(type(e).__name__)\n    try:\n        open("/tmp/zz", "w").write("x"); s.append("WROTE")\n    except Exception as e: s.append(type(e).__name__)\n    s.append(str(sorted(os.environ)))\n    return {"log": " | ".join(s)}\n',
     'extdef': 'def transform(n, c):\n    a, b = abs(c[0][0]), abs(c[0][1]); x = n + 1\n    return {"lemmas": [[x, -a, -b], [-x, a], [-x, b]], "options": {"elim": 0}}\n',
    }
    one = [x for x in C if x['split'] in ('T', 'C')][::6]
    for k, src in bad.items():
        t = time.time(); rs = [evalp.evaluate(src, f"{D}/{x['file']}") for x in one[:5]]
        print(k, '%.1f s' % (time.time() - t), [(r['reason'], r['reported'], r['certified'], r['detail'][-80:], r['log'][:200]) for r in rs[:2]], collections.Counter(r['reason'] for r in rs))
