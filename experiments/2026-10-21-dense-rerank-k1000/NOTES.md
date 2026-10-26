# Dense re-rank, top 1000 (current best)

What: as K=300, but re-ranks 1,000 documents per query.
Run: `make dense` (default K=1000). The first run embeds many documents; later runs reuse `runs/emb_cache.sqlite`.
Result: dev 1a 0.2943, 1b 0.3160 (about 2.5x baseline). Blend (RRF) on the same pool: 0.2653 / 0.2446.
Open: the train run failed on Oct 21 (Ollama HTTP 400 during embedding), so the K=1000 gain is not yet confirmed on train.
