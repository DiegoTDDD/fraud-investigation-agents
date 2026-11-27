# Spec 001: the Critic reads the summary

## Problem
Run 2 approved reports whose free-text summary misstated the evidence (c18: micro-charges E3
rules out, a 2,000 km trip E4 puts at 1,894 km). The Critic never read the summary.

## Requirements
- R1. Claims of a micro-charge burst, an extreme amount, a purchase away from home or a model
  flag need the matching evidence signal; negated mentions are not claims.
- R2. Numbers above 10 must be in the evidence or be a Critic threshold; [E#] ids must exist.
- R3. When only the wording fails, the rejection asks to keep the verdict and rewrite the
  summary.
- R4. The eval reports the share of faithful summaries for the single agent and the graph.
- R5. Run 3 measures the change against run 2; run 2 is archived in eval/history/run2.
