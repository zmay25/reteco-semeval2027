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

## Success rate and failure patterns (train)

`failures_train.md` (`scripts/failure_patterns.py --track 1b`). Success = a gold document in the top 10.

- 45% macro (BM25 alone 20%). Best: politics 69%, genealogy 63%, workplace 58%, hsm 56%. Worst: bitcoin 27%, quant 32%, history 37% (iota is 19% but has only 16 steps).
- Two kinds of failure. BM25 never retrieves gold for 56% of history steps, and for 37-38% in travel, monero and bitcoin. In cardano (49%), quant, hsm, law and economics the gold is in the pool more often but ranked too low.
- Pool misses have longer questions (median 174 words vs 134 for hits) and more century-scale ones (22% vs 13%).
- Re-rank misses are near misses: gold is at dense rank 11-30 in 57% of them. Only 13% are cases where BM25 had gold in its top 10 and dense pushed it out.
- Dense follows the dates in the question. For steps whose question names a year, decade or century, gold the re-rank finds mentions that period more often (57%) than gold it misses (40%), and about half of the wrong documents in its top 10 mention it. Examples are in the 1a notes.
- Not related to failure: explicit dates in the question, words like "recent" or "still", the non-temporal flag, documents cut at 2000 chars for embedding.
