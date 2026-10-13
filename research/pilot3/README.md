# Pilot 3 materials

- PROTOCOL.md (frozen before the final run), PROTOCOL_DRAFT.md (approved draft), FROZEN.sha256
- Code: gen.py, build_corpus.py, evalp.py (evaluator), jail.sh and wrapper.py (sandbox), loop3.py (loop and all prompts),
  run3.py (runner), analyze3.py (pre-specified analysis), posthoc3.py (descriptions added after the run), p0.py
  (starting program), ref_prog.py and feas.py (hand-written reference used to test the evaluator; never shown to a model)
- cfg_final.json, corpus/ (108 formulas, base seed 3000), run3.log
- results3/lineages/*.json (every generation: proposal, verdict, report, note), results3/programs/*.py (540 programs),
  results3/evals.jsonl (58,320 evaluations, both views), results3/calls.jsonl.gz (every prompt and reply),
  results3/summary3.json, results3/posthoc3.json
- pilot3_results.md: results and deviations
The API key is not in this archive. Program files were written by the models; run them only in a sandbox.
To rerun the analysis: python3 analyze3.py corpus results3 (needs evalp.py and gen.py on the path).
