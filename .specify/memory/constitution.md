# Constitution: fraud-investigation-agents

1. **Models decide, code fetches and checks.** Facts come from tools; the Critic is rules.
2. **Measured against baselines.** Every change is judged against the fraud model alone, the
   rules alone and a single agent on the same 30 cases.
3. **Nothing hidden.** Every case has a transcript; regressions are explained from them.
4. **Free and local**: Ollama on a CPU runner.
5. **Every change is tested** (pytest, ruff) before it is pushed.
