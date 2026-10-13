import sys, os, re, subprocess, tempfile, time
import gen, fam
CAD = 'src/cadical/build/cadical'
def plain(nv, cl, budget=4000, lim=None):
    with tempfile.TemporaryDirectory() as tmp:
        f = os.path.join(tmp, 'f.cnf'); gen.write_cnf(f, nv, cl); t = time.time()
        r = subprocess.run([CAD, '-n', '--seed=0'] + (['-c', str(budget)] if budget else ['-t', str(lim or 20)]) + [f], capture_output=True, text=True)
        m = re.search(r'^c conflicts:\s+(\d+)', r.stdout, re.M)
        return {10: 'S', 20: 'U'}.get(r.returncode, '?'), int(m.group(1)) if m else -1, time.time() - t
GRID = {
 'gop': [(18, 8), (20, 8), (22, 8), (24, 8), (20, 10), (24, 10), (26, 8)],
 'sphp': [(20, 4), (24, 4), (30, 4), (12, 5), (16, 5), (20, 5)],
 'php2': [(3, 1), (3, 2), (4, 1), (4, 2), (5, 1), (5, 2)],
 'pm': [(9, 0), (9, 4), (11, 0), (11, 5), (11, 10), (13, 0), (13, 8), (15, 0)],
 'mcb': [(6, 8), (8, 8), (6, 10), (8, 10), (6, 12), (10, 10)],
 'card': [(14, 6), (16, 7), (18, 8), (16, 5), (18, 6), (20, 7), (22, 10)],
}
for f in sys.argv[1:] or GRID:
    for s in GRID[f]:
        rs = [plain(*fam.GEN[f](s, 7000 + k)) for k in range(3)]; nv, cl = fam.GEN[f](s, 7000)
        st = [plain(*fam.GEN[f](s, 7100 + k, sat=True), budget=0, lim=10) for k in range(2)]
        un = plain(nv, cl, budget=0, lim=10)
        print(f'{f:5s} {str(s):9s} nv {nv:4d} ncl {len(cl):6d} | 4000-conflict: {[(a, b) for a, b, _ in rs]} | unlimited(10s): {un[0]} {un[1]} | sat twin: {[a for a, _, _ in st]}', flush=True)
