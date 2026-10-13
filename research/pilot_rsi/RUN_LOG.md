# Pilot 3 run log

- 2026-10-09 13:30 EDT: final run launched (meta.py corpus results_rsi plan_final.json).
- 2026-10-09 about 13:44 EDT: the machine was restarted when the session went idle; the process was killed with 96 runs
  finished and no round completed. Lost: 14 rewrite calls and the candidate improvers of the rounds in progress
  (their finished runs stay in runs.jsonl but belong to no lineage).
- 2026-10-09 15:45 EDT: restarted with the same command, code and plan (hashes checked). Finished runs are reused from
  the cache; rounds in progress were started again.
- 2026-10-09 17:40 EDT: the two-model lineages had finished their three rounds while the small-model lineages were
  still running (the code starts the final tests only when all lineages are done). To use the idle processors, the final
  tests of the two-model lineages (E, L, trend, R) were started in a second process on a copy of the results so far
  (results_two; same code, plan_two.json = the two-model part of plan_final.json). Results are merged by run key
  afterwards. The first process is stopped when it reaches the tests and restarted for the small-model lineages only.
- 2026-10-09 about 18:27 EDT: the machine restarted again, this time while the session was active; both processes were
  killed. State then: two-model lineages finished, their tests E, L and trend finished, R just started; small-model
  lineages: 3 of 8 finished, the others in round 2 or 3.
- 2026-10-09 18:32 EDT: both restarted from their caches: results_two with phase R only (plan_two.json); results_rsi
  with the small-model lineages only, all phases (plan_small.json = the small-model part of plan_final.json).
  Rewrite calls of rounds in progress at the restart were made again.
- 2026-10-09 about 18:57 EDT: third restart of the machine. Because restarts now come about every half hour and a
  round or a test in progress was sampled again after each one, harness.py was changed (harness_frozen.py is the
  frozen version): a model reply already logged for the same scope and the same prompt is reused in logged order.
  No other code changed. Effect: interrupted rounds and runs resume with the replies they already received.
- 2026-10-09 20:03 EDT: both processes finished; results_two merged into results_rsi (merge.py).
- 2026-10-09 21:25 EDT: confirmation run (re)started (machine uptime 121 s).
- 2026-10-09 23:44 EDT: confirmation run finished without a machine restart.
- 2026-10-11 18:47 EDT: extension queue (re)started (machine uptime 560 s).
- 2026-10-11 22:07 EDT: extension queue (re)started (machine uptime 12518 s).
- 2026-10-12 01:50 EDT: extension queue (re)started (machine uptime 25 s).
