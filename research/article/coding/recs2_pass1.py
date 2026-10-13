# First pass, second coding round (six added analyses). Frozen before the second-pass files were opened.
# order: gate, formal, stat_gate, meta_change, n_iter, n_acc, traj, rate, cap_cmp, (same_start, budget, fresh, runs, uncert, result), fail, rollback, code, runs_rel, tamper_check
NR='Not reported'; MIX='Mixed: Program+LLM-judge'; NA=('n/a',)*6
P1={
'2310.02304':('Program','No','No','Yes','4',NR,'Yes','Neither','Yes',('Yes','Unclear','Yes','5','Yes','Better-untested'),'Yes','No','Yes','No','Systematic'),
'2410.04444':('Program','No','No','No','30',NR,'Yes','Neither','No',NA,'Yes','Yes','Yes','No','None'),
'2504.15228':('Program','No','No','Yes',NR,NR,'Yes','Plateau','No',NA,'Yes','Yes','Yes','No','None'),
'2505.22954':('Program','No','No','Yes','80',NR,'Yes','Neither','Yes',('Yes','Yes','No',NR,'No','Better-untested'),'Yes','Yes','Yes','Yes','Systematic'),
'2510.21614':('Program','No','Yes','Yes',NR,NR,'Yes','Neither','No',NA,'No','No','Yes','No','None'),
'2511.13646':('No gate','No','No','No',NR,NR,'No','Neither','Yes',('Yes','Unclear','Unclear',NR,'No','Better-untested'),'No','No','Yes','No','None'),
'2606.26294':(MIX,'No','Yes','Yes',NR,NR,'Yes','Neither','No',NA,'Yes','Yes','No','No','Systematic'),
'2606.09498':('Program','No','No','No',NR,NR,'Yes','Neither','No',NA,'Yes','Yes','No','No','None'),
'2608.07645':('Program','No','Yes','No',NR,NR,'No','Neither','No',NA,'No','No','Yes','No','None'),
'2609.14857':(MIX,'No','No','No','3',NR,'No','Neither','No',NA,'No','Yes','Yes','No','None'),
'2609.19526':(MIX,'No','No','Yes','30',NR,'Yes','Neither','No',NA,'No','Yes','No','No','Systematic'),
'2609.26457':('Program','No','No','Yes','99','7','Yes','Neither','Yes',('Yes','Yes','No','3','Yes','No difference'),'Yes','Yes','No','No','Systematic'),
'2602.04837':('Program','No','No','No','30',NR,'Yes','Neither','No',NA,'No','No','No','No','None'),
'2603.19461':('Program','No','No','Yes','100',NR,'Yes','Acceleration','Yes',('Yes','Yes','Yes','5','Yes','Better-significant'),'Yes','Yes','Yes','Yes','None'),
'2603.23129':('Program','No','No','No','30',NR,'Yes','Plateau','No',NA,'Yes','Yes','No','No','None'),
'2604.23472':('Program','No','No','Yes',NR,NR,'Yes','Neither','Yes',('Yes','Yes','Unclear','3','Yes','Mixed'),'No','No','Yes','No','None'),
'2606.04465':('Program','No','No','Yes','5',NR,'No','Plateau','Yes',('Yes','Yes','Yes','5','No','Better-untested'),'No','Yes','Yes','No','None'),
'2607.00871':(MIX,'No','Yes','No',NR,'0 (harness-edit gate)','No','Neither','No',NA,'Yes','Yes','No','No','None'),
'2607.17352':('Proof-checker','Yes','No','No','15',NR,'Yes','Neither','No',NA,'Yes','Yes','No','No','Systematic'),
'2608.08311':(MIX,'No','No','Yes',NR,NR,'No','Neither','No',NA,'No','Yes','Yes','Yes','Systematic'),
'2609.06396':('Program','No','No','No',NR,NR,'Yes','Plateau','Yes',('Yes','Yes','Unclear','5','No','Better-untested'),'Yes','Yes','No','No','Systematic'),
'2609.24130':(MIX,'No','No','No',NR,'1,244 of 2,306','No','Neither','No',NA,'Yes','Yes','No','No','None'),
'2609.35328':('Program','No','No','Yes','100',NR,'Yes','Neither','No',NA,'No','No','Yes','Yes','None'),
'2609.37968':('No gate','No','No','Yes',NR,NR,'No','Neither','Yes',('Yes','Unclear','Yes','1','No','Better-untested'),'No','No','No','No','None'),
'2609.38372':('No gate','No','No','No','7',NR,'Yes','Neither','No',NA,'Yes','No','No','No','Systematic'),
'2610.08995':('Program','No','No','Yes',NR,NR,'No','Neither','No',NA,'No','Yes','No','No','None'),
'2607.03935':('Program','No','No','Yes','3',NR,'Yes','Neither','Yes',('Yes','Unclear','Unclear',NR,'No','Better-untested'),'No','Yes','No','No','Systematic'),
'2607.05297':('Program','No','No','No','5',NR,'No','Neither','Yes',('Yes','Yes','Unclear',NR,'No','Better-untested'),'Yes','No','No','No','None'),
}
assert len(P1)==28
