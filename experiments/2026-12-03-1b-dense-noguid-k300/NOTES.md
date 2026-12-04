# 1b dense re-rank without guidance, top 300

What: stage 1 is the official 1b BM25 query (question + "Step: " + step instruction), nothing from `guidance_*.jsonl`. Stage 2 re-ranks the top 300 by cosine similarity with nomic-embed-text (`0a109f422b47`, Ollama 0.40.13), query = step instruction + question.
Run: `make dense SPLIT="train dev" TRACKS=1b GUIDANCE=no K=300` (M4 MacBook, 16 GB: about 1.5 hours, almost all of it embedding ~97k documents).

## Result (macro nDCG@10 over 13 domains)

| | train | dev |
|---|---:|---:|
| Official BM25 baseline (reproduced exactly) | 0.1024 | 0.1177 |
| BM25 + RRF blend with dense | 0.2003 | 0.2131 |
| **BM25 top 300 + dense re-rank** | **0.2409** | **0.2902** |
| Same with guidance in stage 1 (Zach, Oct 21) | 0.2426 | 0.2954 |

- Guidance adds almost nothing for 1b (+0.002 train, +0.005 dev, same code and K), so this guidance-free run can be reported.
- Dense beats BM25 in all 13 domains on both splits. The RRF blend is worse overall but better on cardano (0.31 vs 0.21) and iota.
- Run files pass `format_checker.py`; `scorer.py` gives the same numbers.

## Where it fails (train)

Per-step slices are in `slices_train.md` (`scripts/slice_results.py`).

- Most misses happen before re-ranking: for 42% of steps (macro; 65% in history) no gold document is in the BM25 top 300 at all. Only 16% have a gold document in the pool that the re-rank fails to put in the top 10.
- BM25 pool recall: 0.52 at 300, 0.70 at 1000 (train). So a bigger pool or a better first stage should help more than a better re-ranker.
- History is half of train (1,421 of 2,762 steps) and scores 0.175, so micro averages hide the other domains. Weakest: quant 0.127, bitcoin 0.148, iota 0.165, travel 0.172.
- By expected granularity, "century or longer" is the hardest bucket (0.136 macro); day-to-week and decade do best.
- Non-temporal steps (70) score about the same as temporal ones.

## Examples (train)

- Win, workplace `179871_1213_step1`: "Should I apply to developer jobs now with Thanksgiving and Christmas on the horizon", step "hiring trends ... during November, December, and January". BM25 ranks a generic job-search post and an ASP.NET services page first (word overlap); the gold page on holiday-season hiring is at 61. Dense puts it at 1 (nDCG@10 0 -> 0.64).
- Failure, politics `77154_1036_step3`: "Is Nagorno-Karabakh recognized as Azerbaijani territory ... after the war [of 2020]?", step "documents ... after the 2020 war". BM25 had the gold page (the September 2023 offensive and dissolution of Artsakh) at 3; dense ranks pages about the 2020 war itself first and drops gold to 13 (0.50 -> 0). It matches the event named in the query, not the period after it.
