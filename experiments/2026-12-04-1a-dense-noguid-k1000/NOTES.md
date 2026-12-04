# 1a dense re-rank without guidance, top 1000 (current 1a best)

What: stage 1 is the official 1a BM25 query (the question only), nothing from `guidance_*.jsonl`. Stage 2 re-ranks the BM25 top 1000 by cosine similarity with nomic-embed-text (`0a109f422b47`, Ollama 0.40.13). K was chosen on train (300 vs 1000), then dev was run once.
Run: `make pools SPLIT="train dev" TRACKS=1a GUIDANCE=no`, then `make dense SPLIT=train TRACKS=1a GUIDANCE=no K=300` and `K=1000`, then `SPLIT=dev K=1000`. Most 1a candidates were already embedded by the 1b runs, so on an M4 MacBook (16 GB) this took about 30 minutes in total.

## Result (macro nDCG@10 over 13 domains)

| | train | dev |
|---|---:|---:|
| Official BM25 baseline (reproduced exactly) | 0.1075 | 0.1147 |
| Top 300 + dense, no guidance | 0.2253 | — |
| **Top 1000 + dense, no guidance** | **0.2416** | **0.2973** |
| Top 1000 + dense, with guidance (Zach, Oct 21) | — | 0.2943 |

- 1000 beats 300 on train in 8 of 13 domains (+0.016).
- Without guidance we are 0.003 above Zach's guidance run on dev, so 1a now has a result we can report.
- The RRF blend with BM25 is worse (0.2065 train, 0.2597 dev).
- All 26 1a run files pass `format_checker.py`; `scorer.py` gives the same numbers.

## Where it fails (train)

Slices: `slices_train.md` (`scripts/slice_results.py --track 1a`).

- 18% of questions have no gold document in the top 1000 (31% at top 300); 27% have one in the pool that the re-rank leaves out of the top 10 (macro over domains).
- "Century or longer" is the hardest granularity (0.128 macro), then sub-day/technical (0.153).
- Unlike 1b, the 61 non-temporal questions do worse (0.178 vs 0.247 macro).
- Weakest reasoning class: trends and changes across periods (0.184).
- Weakest domains: bitcoin 0.139, quant 0.159, monero 0.177, economics 0.181.

## Examples (train)

- Win, travel `192426_1117`: "Can a German citizen visit Shenzhen for 6 days and go to Hong Kong for a day without a visa? ... In Dec 2024". BM25 ranks general China visa-free pages and has no gold page in its top 100. Dense ranks first the page saying German citizens can enter visa-free "since November 30, 2024" (0 -> 0.64).
- Failure, hsm `13811_708`: "How accurate was the measurement of the period of Earth's orbit in the 19th Century?" BM25 has the gold page on 19th-century theories of the sun's energy at 1. Dense ranks a page on the modern cesium time standard first and drops gold to 17 (0.47 -> 0): right topic, wrong era.
