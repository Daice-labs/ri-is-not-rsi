#!/usr/bin/env python3
"""Re-run selected supplied analyses on retained records, without model calls or candidate execution.

The source analysis programs are copied to a temporary workspace. Their outputs are
compared recursively with the supplied summaries; no source records are overwritten.
This is analysis reconstruction, not re-execution or independent proof checking.
"""
from __future__ import annotations
import argparse, hashlib, json, math, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JOBS = {
    '1': ('pilot', 'analyze.py', ['results.json', 'summary_reconstructed.json'],
          'summary_reconstructed.json', 'pilot/summary.json'),
    '2': ('pilot3', 'analyze3_ext.py', [], 'results3_ext/summary_ext.json',
          'pilot3/results3_ext/summary_ext.json'),
    '3': ('pilot_rsi', 'analyze_ext.py', [], 'results_ext_summary.json',
          'pilot_rsi/results_ext_summary.json'),
}
# Defense in depth for the inspected, author-supplied analysis entry points. This is
# not a sandbox for arbitrary code; never substitute generated programs here.
GUARD = r'''
import builtins, os, pathlib, runpy, socket, subprocess, sys
root=pathlib.Path(sys.argv[1]).resolve(); script=sys.argv[2]; args=sys.argv[3:]
def blocked(*a, **k): raise RuntimeError("Network and child-process operations disabled in record reconstruction")
subprocess.Popen=blocked; os.system=blocked; os.popen=blocked
socket.socket=blocked; socket.create_connection=blocked
real_open=builtins.open
def restricted_open(file, mode='r', *a, **k):
    if isinstance(file, (str,bytes,os.PathLike)) and any(c in mode for c in 'wax+'):
        p=pathlib.Path(file).resolve()
        if not p.is_relative_to(root): raise RuntimeError('Write outside temporary workspace: '+str(p))
    return real_open(file,mode,*a,**k)
builtins.open=restricted_open
os.chdir(root); sys.path.insert(0,str(root)); sys.argv=[script]+args
runpy.run_path(str(root/script),run_name='__main__')
'''

def compare(a, b, path='$'):
    """Allow rounding below 1e-10; preserve every key, list item and classification."""
    diffs=[]
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a)!=set(b): diffs.append({'path':path,'problem':'keys differ','expected_only':sorted(set(a)-set(b)),'actual_only':sorted(set(b)-set(a))})
        for k in sorted(set(a)&set(b)): diffs.extend(compare(a[k],b[k],path+'.'+k))
    elif isinstance(a,list) and isinstance(b,list):
        if len(a)!=len(b): diffs.append({'path':path,'problem':'list length differs','expected':len(a),'actual':len(b)})
        for i,(x,y) in enumerate(zip(a,b)): diffs.extend(compare(x,y,f'{path}[{i}]'))
    elif isinstance(a,(int,float)) and not isinstance(a,bool) and isinstance(b,(int,float)) and not isinstance(b,bool):
        if not ((math.isnan(a) and math.isnan(b)) or math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-12)):
            diffs.append({'path':path,'expected':a,'actual':b})
    elif a!=b: diffs.append({'path':path,'expected':a,'actual':b})
    return diffs

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--archive-root',type=Path,help='Extracted full v8 archive; needed for Pilot 2 evaluation logs.')
    ap.add_argument('--pilots',nargs='+',choices=list(JOBS),default=list(JOBS))
    ap.add_argument('--out',type=Path,default=ROOT/'_work/reconstruction')
    ns=ap.parse_args(); ns.out.mkdir(parents=True,exist_ok=True)
    report={'scope':'Selected original analyses, recorded data only; no new model calls, solver runs or proof checks.',
            'python':sys.version,'jobs':{}}
    for pilot in ns.pilots:
        directory,script,args,output,reference=JOBS[pilot]
        expected=ROOT/'research'/reference
        with tempfile.TemporaryDirectory(prefix='ri-rsi-records-') as tmp:
            work=Path(tmp)/directory
            shutil.copytree(ROOT/'research'/directory,work)
            if pilot=='2':
                for run in ('results3','results3_ext'):
                    source=(ns.archive_root/'pilot3'/run/'evals.jsonl') if ns.archive_root else None
                    if source is None or not source.is_file():
                        ap.error('Pilot 2 requires --archive-root with pilot3/results3{,_ext}/evals.jsonl; extract the verified release archive first.')
                    shutil.copyfile(source,work/run/'evals.jsonl')
            destination=ns.out/f'pilot{pilot}';destination.mkdir(exist_ok=True)
            start=time.monotonic()
            with (destination/'analysis.log').open('w') as log:
                result=subprocess.run([sys.executable,'-I','-c',GUARD,str(work),script,*args],stdout=log,stderr=subprocess.STDOUT,check=False)
            elapsed=time.monotonic()-start
            item={'script':f'research/{directory}/{script}', 'script_sha256':hashlib.sha256((work/script).read_bytes()).hexdigest(),
                  'elapsed_seconds':elapsed,'returncode':result.returncode,'reference':f'research/{reference}'}
            if result.returncode or not (work/output).is_file():
                item['status']='FAILED';item['differences']=['Analysis did not produce its expected output; see analysis.log.']
            else:
                shutil.copyfile(work/output,destination/'reconstructed.json')
                diffs=compare(json.loads(expected.read_text()),json.loads((work/output).read_text()))
                item.update(status='MATCH' if not diffs else 'DIFFERENCES', differences=diffs)
            report['jobs'][pilot]=item
            (ns.out/'report.json').write_text(json.dumps(report,indent=2,allow_nan=True)+'\n')
            print(f'Pilot {pilot}: {item["status"]} ({elapsed:.1f}s)',flush=True)
    return 0 if all(x['status']=='MATCH' for x in report['jobs'].values()) else 1
if __name__=='__main__': raise SystemExit(main())
