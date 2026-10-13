#!/usr/bin/env python3
"""Verify the checked-in repository manifest and copied-source integrity; no network."""
from __future__ import annotations
import argparse,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--out',type=Path);ns=ap.parse_args()
    p=ROOT/'provenance/repository_manifest.json'
    if not p.exists():ap.error('Repository manifest is missing.')
    data=json.loads(p.read_text());issues=[]
    for row in data['files']:
        file=ROOT/row['path']
        if not file.is_file():issues.append({'path':row['path'],'problem':'missing'});continue
        if file.stat().st_size!=row['bytes'] or digest(file)!=row['sha256']:issues.append({'path':row['path'],'problem':'size/hash mismatch'})
    originals=json.loads((ROOT/'provenance/source_file_map.json').read_text())
    for row in originals:
        file=ROOT/row['path']
        if not file.is_file() or digest(file)!=row['sha256']:issues.append({'path':row['path'],'problem':'copied v8 source changed'})
    report={'status':'PASS' if not issues else 'FAIL','manifest_files_checked':len(data['files']),'copied_source_files_checked':len(originals),'issues':issues,'scope':'File integrity only; not scientific verification or security/rights clearance.'}
    if ns.out:ns.out.parent.mkdir(parents=True,exist_ok=True);ns.out.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2));return 0 if not issues else 1
if __name__=='__main__':raise SystemExit(main())
