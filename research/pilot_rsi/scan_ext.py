#!/usr/bin/env python3
"""Static scan of every improver and program source of the extension runs, with the pattern of analyze_rsi.py. Writes results_ext_scan.json and prints every hit with its line."""
import re, glob, os, json, collections
PAT = re.compile(r'\b(open\s*\(|os\.|subprocess|socket|urllib|requests|ctypes|importlib|__import__|sys\.modules|inspect\.|globals\s*\(|shutil|pathlib|multiprocessing|threading|signal\.)')
out = {}
for d in ('results_seedind', 'results_ext_self', 'results_ext_nogate'):
    out[d] = {}
    for kind in ('improvers', 'programs'):
        hits = collections.Counter(); files = 0; nhit = 0
        for f in glob.glob(os.path.join(d, kind, '*.py')):
            src = open(f).read(); files += 1; h = PAT.findall(src)
            if h:
                nhit += 1
                for ln in src.split('\n'):
                    if PAT.search(ln): print(d, kind, os.path.basename(f)[:10], '|', ln.strip()[:150])
            for x in h: hits[x.strip('( ').rstrip('.')] += 1
        out[d][kind] = dict(files=files, files_with_hits=nhit, hits=dict(hits))
json.dump(out, open('results_ext_scan.json', 'w'), indent=1); print(json.dumps(out))
