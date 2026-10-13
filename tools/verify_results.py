#!/usr/bin/env python3
"""Check selected source-result relationships without executing experimental code."""
from __future__ import annotations
import argparse,hashlib,json,math,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def load(name):return json.loads((ROOT/'results'/name).read_text())
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--out',type=Path);ns=ap.parse_args();checks=[]
    def test(name,ok,detail):checks.append({'check':name,'status':'PASS' if ok else 'FAIL','detail':detail})
    p1=load('pilot1_summary.json');p2=load('pilot2_extension_summary.json');p3=load('pilot3_extension_summary.json');conf=load('pilot3_confirmation_summary.json');tot=load('source_v8_totals.json')
    test('Pilot 1 planted shortcut',p1['arms']['fixed-self']['uses_planted']==20 and p1['arms']['self-self']['uses_planted']==20 and p1['arms']['fixed-cert']['uses_planted']==0 and p1['arms']['self-cert']['uses_planted']==0,'40/40 self-reported vs 0/40 certified-gate lineages.')
    test('Pilot 1 held-out and capacity intervals',p1['arms']['fixed-cert']['gain_H'][1]<0<p1['arms']['fixed-cert']['gain_H'][2] and p1['capacity']['A_cert'][1]<0<p1['capacity']['A_cert'][2],'Inconclusive intervals retained, not coded as equivalence.')
    for group in ['first_run','extension']:
        c=p2[group]['cells']['cert-fixed'];test('Pilot 2 fixed loop '+group,round(c['H'][0],3)==.493,{'gain':c['H'],'final_utility':c['final_utility']})
    test('Pilot 2 extension expectation',p2['extension']['E1']['cert_gate_at_least_0_3']==[13,14],'13 of 14, not all 14, met the +0.3 expectation.')
    test('Pilot 3 selected lineage counts',p3['X1']['all20']['beat_seed']==7 and p3['X1']['confirmation14']['beat_seed']==5 and p3['X1']['strict_all20']==4,'7/20 and 5/14; stricter threshold gives 4/20.')
    a=p3['gated_certified_arm']['A'];test('Pilot 3 mean is inconclusive',a[1]<0<a[2],a)
    x=p3['X2_self_reported'];test('Pilot 3 self-reported extension',x['n']==10 and round(x['A'][0],3)==-.077 and x['A'][2]<0 and x['programs_with_rejected']==[66,160],{'A':x['A'],'programs_with_rejected':x['programs_with_rejected']})
    x=p3['X3_no_gate'];test('Pilot 3 no-gate comparison',x['n']==7 and x['C1']['beat_seed']==2 and x['A_gated_minus_this_arm'][1]<0<x['A_gated_minus_this_arm'][2],{'A':x['A'],'gated_minus_no_gate':x['A_gated_minus_this_arm']})
    test('Pilot 3 protected selection',round(conf['pooled']['C3']['selected_minus_seed'][0],3)==.075,conf['pooled']['C3']['selected_minus_seed'])
    t=tot['pilot3']['all'];test('Pilot 3 totals', (t['runs'],t['evaluations'],t['lineages'],t['rejected'])==(6215,393937,48,13442),t)
    test('Pilot 2 totals',sum(v['lineages'] for v in tot['pilot2'].values())==126 and sum(v['evaluations'] for v in tot['pilot2'].values())==91692,'126 lineages / 91,692 recorded evaluations.')
    body=(ROOT/'paper/manuscript_body.md').read_text();abstract=(ROOT/'paper/abstract.txt').read_text().strip()
    test('Abstract format',abstract.isascii() and len(abstract)<=1920,{'characters':len(abstract),'ascii':abstract.isascii()})
    test('Table, figure and reference structure', len(re.findall(r'^\*\*Table \d+:',body,re.M))==17 and len(re.findall(r'^\*\*Figure \d+:',body,re.M))==9 and len(re.findall(r'^\d+\. ',body.split('## References',1)[1],re.M))==101,'17 tables, 9 figures, 101 retained bibliography entries.')
    test('AI and availability disclosures','## H Disclosure: Use of Generative AI' in body and '### G.3 Code and Data Availability' in body,'Dedicated Appendix H and G.3.')
    report={'scope':'Stored-summary and manuscript consistency, not a new scientific replication.','checks':checks,'status':'PASS' if all(c['status']=='PASS' for c in checks) else 'FAIL'}
    if ns.out:ns.out.parent.mkdir(parents=True,exist_ok=True);ns.out.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2));return 0 if report['status']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())
