# fraud-investigation-agents

[![tests](https://github.com/DiegoTDDD/fraud-investigation-agents/actions/workflows/tests.yml/badge.svg)](https://github.com/DiegoTDDD/fraud-investigation-agents/actions/workflows/tests.yml)
[![eval](https://github.com/DiegoTDDD/fraud-investigation-agents/actions/workflows/eval.yml/badge.svg)](https://github.com/DiegoTDDD/fraud-investigation-agents/actions/workflows/eval.yml)

A LangGraph team that investigates card-fraud alerts: a **Planner** chooses what to check, a
**Researcher** runs the checks through two MCP servers, a **Reporter** writes a verdict that
cites the evidence, and a **Critic** checks it and sends work back when the evidence does not
support it. Measured on 150 alerts with known answers against the fraud model alone, plain
rules and a single LLM call, with 95% intervals and paired tests. Everything runs free: a local 3B model through Ollama on a CPU.

![Demo: the Critic rejects a report the evidence does not support and the graph corrects it](docs/demo.gif)

Two investigations recorded in evaluation run 2, not staged: in both, the Critic rejects the
first report with the rule it breaks and the second round reaches the right verdict
([`scripts/render_demo.py`](scripts/render_demo.py); [MP4](docs/demo.mp4)).

## Problem

A fraud model can flag a transaction, but an analyst still has to find out *what* happened
(card testing? an unusual amount? a purchase far from home?) and write it up with evidence.
Agents that do this are easy to demo and hard to trust: they can name a pattern the data does not
show, and nobody checks.

## Solution

The compiled graph (generated from the code into [`docs/graph.mmd`](docs/graph.mmd), and a test
keeps it in sync):

```mermaid
graph TD;
	__start__([start]) --> intake;
	intake --> planner;
	planner --> researcher;
	researcher --> reporter;
	reporter --> critic;
	critic -. approved or out of rounds .-> __end__([end]);
	critic -. problems in the report .-> reporter;
	critic -. evidence missing .-> researcher;
```

| Node | Kind | Does |
| --- | --- | --- |
| intake | code | fetches the alert (evidence E1) |
| planner | LLM | picks hypotheses and lookups (`Plan`, JSON schema) |
| researcher | code + MCP | runs the lookups and states each result as numbered evidence |
| reporter | LLM | verdict, pattern, confidence and cited evidence ids (`Report`, JSON schema) |
| critic | rules | checks the report against the evidence; sends it back with reasons or for more evidence |

Tools, all through MCP:

- **`card-activity`** (this repo): `get_alert`, `get_card_profile`, `get_recent_activity`,
  `get_last_location`. Each one only sees transactions before the alert.
- **`fraud-scoring`** (from [sec-mcp-agent](https://github.com/DiegoTDDD/sec-mcp-agent),
  installed as a pinned dependency): the XGBoost model from
  [realtime-fraud-detection-ml](https://github.com/DiegoTDDD/realtime-fraud-detection-ml) with
  per-feature reasons.

The 150 cases come from the fraud model's test period: 40 high amount, 40 card testing (10 of
them the first charge of a burst, before any pattern exists), 35 impossible travel and 35
legitimate (15 of them outside the home city). Cases c01 to c30 are the original 30, unchanged;
the rest are sampled from the same groups ([spec 006](specs/006-150-cases/spec.md)).

## Results

<!-- EVAL:START -->
Eval run [49709952024](https://github.com/DiegoTDDD/fraud-investigation-agents/actions/runs/49709952024)
(run 6, commit [fa48c2c](https://github.com/DiegoTDDD/fraud-investigation-agents/commit/fa48c2c)),
150 cases, qwen2.5:3b on a CPU-only GitHub runner, temperature 0. Full table and one transcript
per case in [`eval/results.md`](eval/results.md).

| System | Verdict right | Verdict and pattern right (95% interval) | Summary states only what the evidence shows | Median seconds per case |
| --- | --- | --- | --- | --- |
| Fraud model alone | **91%** | n/a (gives no pattern) | n/a | 0 |
| Rules alone (the Critic's signals) | 83% | **79%** (72% to 85%) | n/a | 0 |
| Single agent (all checks, one LLM call, no Critic) | 83% | 43% (35% to 51%) | 54% | 23 |
| **Graph** (Planner, Researcher, Reporter, Critic) | 83% | **79%** (72% to 85%) | **82%** | 52 |

Paired on the same cases (exact McNemar test, pattern right):

| Comparison | Only the graph right | Only the other right | p |
| --- | --- | --- | --- |
| Graph vs rules alone | 1 | 1 | 1.0 |
| Graph vs single agent | 66 | 11 | < 0.001 |

What this says:

- **The Critic loop is what makes the language model usable**: the same model with the same
  evidence goes from 43% to 79% of patterns right, and 82% of its summaries state only what the
  evidence shows against 54% for a single call. The difference is far outside chance.
- **The graph does not beat plain rules on the label.** It ties them case for case (one case
  each way). With 30 cases the earlier runs read 83% against 80% as a small win; 150 cases show
  there is none. The rules are the Critic's own signals, so the agents can at best reach them on
  the label; what they add is the investigation itself: a plan, numbered evidence and a written
  report that cites it, checked before it goes out. That costs about 52 seconds and three model
  calls per case on a CPU.
- **The fraud model is the better detector** (91% of verdicts). The agents explain and
  classify; they should not replace the model's decision.
- **27 reports were still rejected after 3 rounds** and come back with `approved: false`; a 3B model
  cannot always write what the evidence supports. One case (c91) failed with a transport error
  and is counted wrong; its real exception is now logged
  ([`describe`](fraud_agents/evalstats.py)).
- **Hard cases** stay hard: the first charge of a card-testing burst (2 of 10 for the rules and
  the graph; no pattern exists yet) and legitimate purchases away from home (graph 14 of 15,
  single agent 0 of 15).

By case type (pattern right):

| Case type | Cases | Rules | Single agent | Graph |
| --- | --- | --- | --- | --- |
| card testing | 30 | 30 | 0 | 29 |
| card testing, first charge of a burst (hard) | 10 | 2 | 0 | 2 |
| high amount | 40 | 34 | 40 | 34 |
| impossible travel | 35 | 21 | 4 | 21 |
| legitimate | 20 | 19 | 20 | 19 |
| legitimate outside the home city (hard) | 15 | 13 | 0 | 14 |

### Run 5 → run 6: 150 cases found what 30 could not

Run 5 ([`eval/history/run5`](eval/history/run5/results.md)) was the first on 150 cases, with the
code of the 30-case runs. The graph scored 71% against 79% for the rules, and the paired test
said the gap was real: 4 cases only the graph got right, 17 only the rules, p = 0.007.

The transcripts showed why. On 11 impossible-travel cases the Reporter answered high_amount
three rounds in a row (c19, c95): the evidence showed a flagged purchase hundreds of kilometres
from the previous one, and the Critic rejected high_amount each time ("needs at least 3x the
card's 95th percentile") without saying what the evidence did support. The 3B model kept the
pattern and lowered its confidence. The Critic now names the supported pattern when it rejects
another, as it already said when the evidence supported none
([fa48c2c](https://github.com/DiegoTDDD/fraud-investigation-agents/commit/fa48c2c),
[spec 007](specs/007-critic-names-the-supported-pattern/spec.md)).

| | Run 5 | Run 6 |
| --- | --- | --- |
| Graph, pattern right | 71% (63% to 77%) | **79%** (72% to 85%) |
| Impossible travel right (graph) | 11 of 35 | **21 of 35** |
| Graph vs rules, paired | 4 vs 17, p = 0.007 | 1 vs 1, p = 1.0 |
| Cases the rework turned from wrong to right | 39 | **58** |
| Median seconds per case | 31 | 52 |

The cost is more rounds: 81 reports were approved after the Critic sent them back (58 in run 5)
and the median time per case rose from 31 to 52 seconds.

The earlier runs below used the original 30 cases. The weekly live runs in
[llm-evals-observability](https://github.com/DiegoTDDD/llm-evals-observability#live-runs) still
pin the run-3 code on those 30 cases and score it 83% every week: stable, but a set that small
cannot show a gap of a few points to the rules, which is what the 150 cases did.

### Run 2 → run 3 (30 cases): the Critic reads the summary

Re-reading run 2's final reports with a summary check found 12 of 30 approved summaries that
misstated the evidence: c18 cited micro-charges that E3 rules out (0 of 5) and a 2,000 km trip
that E4 puts at 1,894 km, c13 called R$ 2.58 "several times above" the 95th percentile, c29
said the model flagged a purchase at probability 0.001. The Critic now checks the summary's
claims, numbers and evidence ids against the evidence, and when only the wording is wrong it
asks for a new summary and keeps the verdict
([d64fb86](https://github.com/DiegoTDDD/fraud-investigation-agents/commit/d64fb86),
[ADR 0006](docs/adr/0006-the-critic-reads-the-summary.md)).

| | Run 2 ([`eval/history/run2`](eval/history/run2/results.md)) | Run 3 |
| --- | --- | --- |
| Graph summaries that state only what the evidence shows (same check on both runs) | 18 of 30 | **27 of 30** |
| Graph, pattern right | 77% | 83% |
| Reports still rejected after 3 rounds | 1 | 3 |

The summary gain is the change's effect. The pattern gain is not clearly so: three cases moved
to right (c17, c22, c24) and one to wrong (c19), within the variance above. The three reports
still rejected are the cost: the Reporter kept a wrong claim in its summary for three rounds
(c18, c23), or changed a right pattern while rewriting it (c19), so the check also exposes
what a 3B model cannot fix.

### Run 1 → run 2 (30 cases): a regression found in the transcripts and fixed

Run 1 ([`eval/history/run1`](eval/history/run1/results.md)) scored 67% for the graph and only 2
of 7 legitimate cases. The transcripts showed three causes, fixed in
[4920573](https://github.com/DiegoTDDD/fraud-investigation-agents/commit/4920573):

| Cause seen in run 1 | Fix |
| --- | --- |
| The alert was worded "Flagged purchase"; the model called fraud even at model probability 0.000 | Neutral wording ("Purchase under review") and a base-rate reminder in the Reporter prompt |
| The Critic rejected an unsupported pattern without saying that none was supported, so the Reporter swapped one wrong pattern for another until rounds ran out (8 cases) | The Critic now says when the evidence supports no pattern |
| Impossible travel approved for a purchase merely outside the home city (c28), common for legitimate purchases here | Impossible travel needs the fraud model to flag the purchase; the model score is required for every verdict |

| | Run 1 | Run 2 |
| --- | --- | --- |
| Graph, pattern right | 67% | **77%** |
| Legitimate cases right (graph) | 2 of 7 | **6 of 7** |
| Reports still rejected after 3 rounds | 8 | **1** |
<!-- EVAL:END -->

## Run it

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
bash scripts/build_data.sh          # transactions + fraud model at a pinned commit; checks the cases
ollama pull qwen2.5:3b
python scripts/run_eval.py          # eval/results.md and one transcript per case
```

## Tests

`pytest -q -p anyio`: 52 tests. Card facts never look past the alert; every Critic rule
rejects with a specific reason; the graph runs end to end against both MCP servers with a
scripted model through approval, rejection back to the Reporter, missing evidence back to the
Researcher, the round cap, and invalid JSON; the diagram in `docs/graph.mmd` matches the code.

## Design decisions

- [ADR 0001](docs/adr/0001-models-decide-code-fetches.md): language models decide; code fetches and states the numbers.
- [ADR 0002](docs/adr/0002-rule-based-critic.md): the Critic is rules over the evidence, not another model.
- [ADR 0003](docs/adr/0003-reuse-and-pin.md): reuse the other projects, pinned, and rebuild the data in CI.
- [ADR 0004](docs/adr/0004-measure-against-baselines.md): measure the agents against the model and plain rules.
- [ADR 0005](docs/adr/0005-what-the-data-can-and-cannot-show.md): limits of the synthetic data.
- [ADR 0006](docs/adr/0006-the-critic-reads-the-summary.md): the Critic checks the summary's claims, numbers and ids against the evidence.

## Limits

- The data is synthetic and dense by design (200 cards at the live stream's 10 purchases per
  second, so 4.2 hours), so purchase counts and travel speed carry little information; the Critic
  does not use them (ADR 0005). Public real fraud data does not fit here: the real card set
  used by [realtime-fraud-detection-ml](https://github.com/DiegoTDDD/realtime-fraud-detection-ml#on-real-card-transactions)
  has anonymised features, no card identifier and no fraud type, so there would be no pattern to
  investigate and no answer to grade the verdicts against. On that set the recipe behind the fraud model the agents
  start from reaches a PR-AUC of 0.78, not the 0.99 of the synthetic data.
- Part of "impossible travel" cannot be told apart from legitimate travel with this data.
- The Critic checks the verdict, the fraud type, the cited evidence and the summary's claims and
  numbers against rules, not that the investigation was complete. The summary check is lexical:
  a claim worded outside the phrases it knows is not judged, and in run 3 three reports stayed
  rejected because the 3B Reporter could not write a summary it accepts.

## Stack

Python 3.11, LangGraph, MCP Python SDK 2.x, Pydantic, Ollama (qwen2.5:3b), XGBoost, pandas,
pytest, ruff, GitHub Actions.

## License

MIT
