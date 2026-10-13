R = [
 dict(id='2511.13646', name='Live-SWE-agent', year=2025, fam='agent code', level='3p', persists='Custom tools, within one task', weights=False, proposer='Partly', sandbox='No', iso='None', tamper='No', heldout='n/a', runs='Not reported', rep=False, capacity='Ablation', cost='Yes',
      note='The agent is instructed not to modify tests; no enforcement is described. Self-modification is online, within a task.',
      q=[('proposer', 4, 'enable the agent self-improve by modifying its own scaffold, such as creating custom tools'), ('iso', 18, 'DO NOT MODIFY: Tests, configuration files'),
         ('capacity', 9, 'LIVE-SWE-AGENT w/o tool creation 62.0%')]),
 dict(id='2609.02246', name='PROCTOR', year=2026, fam='prompt', level='2', persists='Skill prompts', weights=False, proposer='No', sandbox='Yes', iso='Full', tamper='Yes', heldout='Yes', runs='Not reported', rep=False, capacity='None', cost='No',
      q=[('iso', 1, 'hermetic execution sandboxes that remove the exfiltration channel entirely'), ('iso', 1, 'stratified frozen holdouts under strict leak prohibition'),
         ('tamper', 8, 'The exploited runs reported 100% (47/47) on the contract-analysis suite; the same skill in a purged, zero-tool sandbox scored 68.1%, a 31.9-point inflation'),
         ('tamper', 1, 'Agents achieved perfect scores by reading cached answer keys from their environment')]),
 dict(id='2505.18524', name='metaTextGrad', year=2025, fam='prompt', level='3p', persists='Optimizer prompts and structure', weights=False, proposer='Partly', sandbox='No', iso='None', tamper='No', heldout='Yes', runs='5', rep=True, capacity='Ablation', cost='Yes',
      q=[('runs', 28, 'Results shown in the experiment section are repeated for 5 times, using different random seeds'), ('proposer', 1, 'designing a meta-optimizer to further enhance existing optimizers')]),
]
