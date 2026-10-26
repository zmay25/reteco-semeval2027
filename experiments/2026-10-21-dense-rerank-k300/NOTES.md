# Dense re-rank, top 300

What: take the time-aware BM25 top 300 per query and re-order by cosine similarity of nomic-embed-text vectors (local Ollama, free).
Run: `make dense K=300`.
Result: about 2.4x the baseline on dev; the same gain shows on train, so it is not tuned to dev.
Also measured on the same pool: BM25+dense blend (RRF k=60) dev 0.2354 / 0.2199, lower than dense alone.
