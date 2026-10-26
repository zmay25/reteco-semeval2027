# BM25 with time-aware queries

What: same BM25, but each query also gets its time anchors, temporal signals/events and (for 1a) the guidance summary from `guidance_*.jsonl`. Variant picked on train.
Run: `make pools` (this is stage 1 of the dense pipeline).
Result: small gain (+0.004 / +0.005 dev). Pool recall (dev 1a): R@100 0.40, R@300 0.51, R@1000 0.66.
