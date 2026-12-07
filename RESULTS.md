# Results

Macro nDCG@10 over the 13 Track 1 domains. Built by `make results` from `experiments/*/scores.json`.
Tune on **train**; **dev** is the held-out check. Best dev 1a first.

| Experiment | Who | dev 1a | dev 1b | train 1a | train 1b | Notes |
|---|---|---:|---:|---:|---:|---|
| [2026-12-04-1a-llm-rerank-top15](experiments/2026-12-04-1a-llm-rerank-top15/NOTES.md) | Augustine | 0.3167 | — | — | — | 1a best: dense top 15 re-ranked by qwen3.5:4b with the time in mind, RRF with dense; variant chosen on a train pilot (hsm) |
| [2026-12-04-1a-dense-noguid-k1000](experiments/2026-12-04-1a-dense-noguid-k1000/NOTES.md) | Augustine | 0.2973 | — | 0.2416 | — | 1a: BM25 top-1000 re-ranked by meaning, no guidance fields; K chosen on train |
| [2026-10-21-dense-rerank-k1000](experiments/2026-10-21-dense-rerank-k1000/NOTES.md) | Zach | 0.2943 | 0.3160 | — | — | Re-rank BM25 top-1000 by meaning, with guidance fields |
| [2026-10-21-dense-rerank-k300](experiments/2026-10-21-dense-rerank-k300/NOTES.md) | Zach | 0.2872 | 0.2954 | 0.2290 | 0.2426 | Re-rank BM25 top-300 by meaning (nomic-embed-text via Ollama) |
| [2026-10-21-bm25-temporal-queries](experiments/2026-10-21-bm25-temporal-queries/NOTES.md) | Zach | 0.1190 | 0.1230 | 0.1136 | 0.1069 | Adds time anchors, signals and the guidance summary to each query |
| [2026-10-21-bm25-official-baseline](experiments/2026-10-21-bm25-official-baseline/NOTES.md) | Zach | 0.1147 | 0.1177 | — | — | Official BM25 starter kit; matches the published numbers exactly |
| [2026-12-03-1b-dense-noguid-k1000](experiments/2026-12-03-1b-dense-noguid-k1000/NOTES.md) | Augustine | — | 0.3153 | — | 0.2556 | 1b: BM25 top-1000 re-ranked by meaning, no guidance fields; K chosen on train |
| [2026-12-03-1b-dense-noguid-k300](experiments/2026-12-03-1b-dense-noguid-k300/NOTES.md) | Augustine | — | 0.2902 | — | 0.2409 | 1b only: BM25 top-300 re-ranked by meaning, no guidance fields anywhere |
| [2026-12-04-1b-llm-rerank-top15](experiments/2026-12-04-1b-llm-rerank-top15/NOTES.md) | Augustine | — | 0.3296 | — | — | 1b best: dense top 15 re-ranked by qwen3.5:4b with the time in mind, RRF with dense; variant chosen on the 1a train pilot (hsm) |
