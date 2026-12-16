# ADR 0004: Measure the agents against the model and against plain rules

**Status:** accepted

## Context
A multi-agent system is only worth its cost if it beats simpler options on the same cases. Before
any LLM ran, the baselines showed the fraud model alone gets 29 of 30 verdicts right on these
cases, and the Critic's rules alone name the right pattern in 24 of 30.

## Decision
Every case is scored for four systems: `model_only`, `rules_only`, `single_agent` (all checks,
one LLM call, no Critic) and `graph`. Two scores: the verdict, and the verdict plus the pattern.
Results are broken down by case type, including deliberately hard cases.

## Consequences
- The question the eval answers is not "can agents detect fraud" (the model already does) but
  whether they name the pattern and justify it from evidence better than rules or a single call.
- If they do not, the results say so; that is a finding, not a failure of the project.

## Outcome (2026-12-16)
- On the first 30 cases the graph read 83% against 80% for the rules: no gap a set that small can
  show. Spec 006 grew the set to 150 and added 95% intervals and an exact McNemar test on the
  same cases to every run.
- Run 5 (150 cases) found the graph worse than the rules (71% against 79%, p = 0.007), traced to
  the Critic rejecting a wrong pattern without naming the supported one (spec 007).
- Run 6, after that fix: the graph ties the rules case for case (79% each, 1 case each way,
  p = 1.0) and beats a single LLM call by 36 points (p < 0.001). Since the rules are the Critic's
  own signals, the agents reach them on the label; what they add is the evidence-cited report
  (82% of summaries state only what the evidence shows, 54% for a single call). This is the
  finding the decision above asked for.
