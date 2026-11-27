# ADR 0006: the Critic reads the summary

**Status:** Accepted

## Context
The Critic (ADR 0002) checked the verdict, the fraud type and the cited evidence ids, not the
free-text summary. Re-reading run 2's 30 final reports with the new check below found 12
approved reports whose summary misstated the evidence: c18 cited "several micro-charges" that
E3 rules out (0 of 5) and a 2,000 km trip that E4 puts at 1,894 km; c13 called R$ 2.58 "several
times above" a R$ 1,990 95th percentile; c29 said the model flagged a purchase at probability
0.001. A reader trusts the summary first.

## Decision
The Critic also checks the summary, with rules on the evidence data, like its other checks:

- **Claims.** A summary that asserts a micro-charge burst, an extreme amount, a purchase away
  from home or a model flag must have the matching signal in the evidence. Negated mentions ("no
  evidence of a micro-charge burst, an extreme amount, or a flagged purchase away from home")
  are not claims.
- **Numbers.** Every number above 10 must be in the evidence (rounded or truncated to the digits
  shown) or be one of the Critic's own thresholds, which it tells the Reporter about.
- **Ids.** Every [E#] in the summary must exist.

When only the wording is wrong, the rejection says the verdict and fraud type are supported and
asks for a new summary, so the rework fixes the text instead of the decision. The eval reports
the share of summaries that state only what the evidence shows, for the single agent and the
graph.

## Consequences
- Run 3: 27 of 30 graph summaries state only what the evidence shows (18 of 30 in run 2 under
  the same check; 50% for the single agent). Three reports stayed rejected after three rounds
  (one in run 2): the Reporter kept a wrong claim or, in c19, changed a right pattern while
  rewriting.
- More reports go back to the Reporter, so a case may use more of its three rounds.
- The checks are lexical: a claim worded outside the listed phrases is not judged, and a number
  derived by arithmetic (3 x the 95th percentile) counts as unsupported until it is in the
  evidence.
