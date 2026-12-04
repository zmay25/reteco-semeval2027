# 1b dense re-rank without guidance, top 1000 (current 1b best)

What: same as [the top-300 run](../2026-12-03-1b-dense-noguid-k300/NOTES.md), but the re-rank sees the BM25 top 1000. K was chosen on train, then dev was run once.
Run: `make dense SPLIT=train TRACKS=1b GUIDANCE=no K=1000`, then `SPLIT=dev`. Reuses the top-300 embeddings; on an M4 MacBook (16 GB) the extra embedding took 65 min for train and 18 min for dev.

## Result (macro nDCG@10 over 13 domains)

| | train | dev |
|---|---:|---:|
| Official BM25 baseline | 0.1024 | 0.1177 |
| Top 300 + dense, no guidance | 0.2409 | 0.2902 |
| **Top 1000 + dense, no guidance** | **0.2556** | **0.3153** |
| Top 1000 + dense, with guidance (Zach, Oct 21) | — | 0.3160 |

- 1000 beats 300 in 9 of 13 domains on train and on dev, so the gain is not tuned to dev.
- Without guidance we lose 0.0007 on dev against Zach's guidance run, so guidance is not needed for 1b.
- Recall@100 after re-ranking: 0.51 -> 0.66 (train), 0.56 -> 0.69 (dev).
- The RRF blend with BM25 is still worse (0.2182 train, 0.2399 dev).
- All 26 run files pass `format_checker.py`.

## Where it fails now (train)

- Steps with no gold document in the pool drop from 42% (top 300) to 25% (top 1000, macro over domains). But steps whose gold is in the pool and not in the top 10 rise from 16% to 30%: more candidates means more near misses for the re-ranker. A stronger re-ranker is now the bigger lever.
- "Century or longer" is still the hardest granularity (0.153 macro), followed by sub-day/technical (0.163). Slices: `slices_train.md`.
