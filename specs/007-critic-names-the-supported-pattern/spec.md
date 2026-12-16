# 007: The critic names the pattern the evidence supports

## Problem

Run 5, the first on 150 cases, showed that the agent team is worse than the rules alone on the
pattern: 71% against 79% (exact McNemar, 4 cases only the graph got right against 17 only the
rules got right, p = 0.007). The 30-case runs (83% against 80%) could not see it.

The gap is impossible travel: 11 of 35 cases where the rules answered impossible_travel and the
graph answered high_amount. In every one of them the evidence showed a purchase outside the home
city that the fraud model flags, and the critic rejected high_amount three times ("needs at least 3x
the 95th percentile") without saying what the evidence did support. The 3B reporter kept the same
pattern and lowered its confidence each round (c19, c95).

## Change

When a fraud report names a pattern the evidence does not support, and the evidence supports
another, the critic says which one and why, the way it already says when the evidence supports
none. The critic stays rule-based; the reporter still writes the report.

## Tasks

- [x] T1 Critic rejection names the supported pattern; two unit tests (c19's evidence, and no
      redirect when the claimed pattern is supported).
- [x] T2 Run 5 archived in eval/history/run5.
- [x] T3 Eval run 6 (49709952024, archived in eval/history/run6): graph 79% = rules 79%, paired 1
      vs 1, p = 1.0; impossible travel 11 → 21 of 35. README, ADR 0004, site and profile report
      runs 5 and 6.
- [x] T4 Eval errors name the real exception, not "unhandled errors in a TaskGroup" (c91 in run 6);
      unit test.
