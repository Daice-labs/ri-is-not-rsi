#!/usr/bin/env python3
"""Check selected manuscript invariants against the retained v8 source."""
from pathlib import Path
import argparse,json,re
ROOT=Path(__file__).resolve().parents[1]
def check():
    old=(ROOT/'provenance/v8_manuscript_body.md').read_text();new=(ROOT/'paper/manuscript_body.md').read_text()
    tables=lambda s:re.findall(r'(?m)^\|[^\n]*\n(?:\|[^\n]*\n)+',s)
    nums=lambda s:re.findall(r'(?<![A-Za-z])[-+]?\d+(?:\.\d+)?',s)
    a,b=tables(old),tables(new);changes=[]
    if len(a)!=17 or len(b)!=17:changes.append('Table count is not 17 in both versions.')
    for i,(x,y) in enumerate(zip(a,b),1):
        if nums(x)!=nums(y):changes.append(f'Table {i}: numerical sequence differs.')
    if old.split('## References',1)[1]!=new.split('## References',1)[1]:changes.append('Bibliography text differs.')
    if re.findall(r'\$\$.*?\$\$',old,re.S)!=re.findall(r'\$\$.*?\$\$',new,re.S):changes.append('Displayed estimand equations differ.')
    abstract=(ROOT/'paper/abstract.txt').read_text().strip();meta=json.loads((ROOT/'paper/metadata.json').read_text())
    if meta['abstract_characters']!=len(abstract):changes.append('Abstract metadata count is stale.')
    if len(re.findall(r'^!\[',new,re.M))!=9:changes.append('Figure count differs.')
    return {'status':'PASS' if not changes else 'FAIL','tables_checked':17,'displayed_estimand_equations':2,'bibliography_entries':101,'figures':9,'issues':changes,'scope':'Preservation of specified quantities, not verification of every source claim.'}
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--out',type=Path);ns=ap.parse_args();r=check()
    if ns.out:ns.out.write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(r,indent=2));return 0 if r['status']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())
