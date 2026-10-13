import sys, os, re, subprocess, tempfile, time
import gen
CAD = 'src/cadical/build/cadical'
def plain(nv, cl, budget=4000):
    with tempfile.TemporaryDirectory() as tmp:
        f = os.path.join(tmp, 'f.cnf'); gen.write_cnf(f, nv, cl); t = time.time()
        r = subprocess.run([CAD, '-n', '-c', str(budget), '--seed=0', '-q', f], capture_output=True, text=True)
        r2 = subprocess.run([CAD, '-n', '-c', str(budget), '--seed=0', f], capture_output=True, text=True)
        m = re.search(r'^c conflicts:\s+(\d+)', r2.stdout, re.M)
        return {10: 'SAT', 20: 'UNSAT'}.get(r.returncode, 'UNK'), int(m.group(1)) if m else -1, time.time() - t
FAM = {'r3': lambda s, z: gen.rand_ksat(s, int(4.8 * s), 3, z), 'php': gen.php, 'tse': lambda s, z: gen.tseitin(s, 4, z), 'ord': gen.ordering,
       'par': gen.parity_chains, 'mcb': gen.chessboard, 'gts': lambda s, z: gen.grid_tseitin(s[0], s[1], z)}
GRID = {'r3': [130, 150, 170, 190, 210], 'php': [6, 7, 8, 9], 'tse': [12, 14, 16, 18, 20, 24], 'ord': [14, 18, 22, 26, 30],
        'par': [14, 16, 18, 22, 26], 'mcb': [6, 8, 10], 'gts': [(4, 6), (4, 8), (5, 6), (5, 8), (4, 12), (6, 6)]}
for f in sys.argv[1:] or GRID:
    for s in GRID[f]:
        rs = [plain(*FAM[f](s, 5000 + k)) for k in range(4)]; nv, cl = FAM[f](s, 5000)
        print(f, s, 'nv', nv, 'ncl', len(cl), [(a, b) for a, b, _ in rs], 'sec %.2f' % max(c for _, _, c in rs), flush=True)
