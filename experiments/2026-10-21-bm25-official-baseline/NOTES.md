# Official BM25 baseline

What: the organizers' `official_baseline.py` (Lucene BM25, k1=0.9 b=0.4), unchanged.
Run: `make baseline` (Oct 21 run: Mac Studio, about 12 minutes for dev).
Result: every per-domain number equals the starter kit's BASELINE_RESULTS.md to 4 decimals, so the setup is right.
Recall@100 is only about 0.40 (1a), which is why the next experiments widen the pool.
