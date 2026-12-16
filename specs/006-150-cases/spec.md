# Spec: 150 cases and the uncertainty of every number

## Problem
The evaluation had 30 cases. With 30, the graph's pattern accuracy (25 of 30) has a 95% interval
from 66% to 93%, and the plain rules' (24 of 30) from 63% to 90%: the README's comparison of the
two said nothing either way, and the results did not show their uncertainty at all.

## Requirement
- `scripts/build_cases.py` writes 150 cases in the same proportions (high amount 40, card testing
  30 + 10 hard, impossible travel 35, legitimate 20 + 15 hard). Cases c01 to c30 are the original
  ones, unchanged; c31 to c150 come from the rows left in each group. The eval job checks the file
  is rebuilt exactly.
- Every run reports 95% Wilson intervals for verdict and pattern accuracy and an exact McNemar
  test of the graph against the rules and against the single agent, on the same cases
  (`fraud_agents/evalstats.py`, tested).
- Runs 3 and 4 (30 cases) are kept in `eval/history/`; run 4 reproduced run 3 exactly.
- The README reports the 150-case run with its intervals and says what the paired tests show.

## Tasks
- [x] T1 150 cases, first 30 unchanged
- [x] T2 Intervals and paired tests in results.json and results.md; unit tests
- [x] T3 Runs 3 and 4 archived
- [x] T4 Eval run on the 150 cases (run 5, 49691373391, archived in eval/history/run5): graph 71% pattern vs rules 79%, McNemar p = 0.007; vs single agent 43%, p < 0.001
- [x] T5 README, ADR, portfolio site and profile from runs 5 and 6 (spec 007)
