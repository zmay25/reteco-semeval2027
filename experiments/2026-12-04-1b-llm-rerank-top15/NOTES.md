# 1b time-aware LLM re-rank of the dense top 15 (current 1b best)

What: the same third stage as [1a](../2026-12-04-1a-llm-rerank-top15/NOTES.md), on top of [the 1b dense run](../2026-12-03-1b-dense-noguid-k1000/NOTES.md). qwen3.5:4b (Ollama 0.40.13, thinking off, temperature 0) first says what time the answer should be about, then grades each of the dense top 15 (first 1000 chars) from 0 to 3 against the question and that time. The score is the expected grade under the model's probabilities for the four digits. The model sees the question (first 1500 chars) plus "Current step: <step instruction>".

`llm_rerank` sorts the top 15 by the grade. `llm_rrf` fuses the dense rank and the grade rank with RRF (k=60). Ranks 16-1000 stay as they were. Nothing from `guidance_*.jsonl` is used.
Code: `src/reteco_team/llm_rerank.py`. Run: `make llm SPLIT=dev TRACKS=1b`. About 12 s per step on an M4 MacBook (16 GB), so dev 1b took about 4 h.

There was no 1b pilot. We report `llm_rrf` because it was the better of the two on the 1a train pilot (hsm: dense 0.3143, `llm_rerank` 0.2902, `llm_rrf` 0.3094). Dev was run once.

## Result (dev, macro nDCG@10 over 13 domains)

| | dev |
|---|---:|
| Dense top 1000 (stage 2) | 0.3150 |
| + LLM grade only (`llm_rerank`) | 0.3215 |
| **+ LLM, RRF with dense (`llm_rrf`)** | **0.3296** |

Dense is re-scored here from its run file. Tied scores in cardano give 0.3150 instead of 0.3153.

- `llm_rrf` is +0.015 over dense and up in 11 of 13 domains. Per step: 275 better, 117 worse, 822 the same. Paired randomization test on the macro difference (signs flipped per step, 10,000 times): p = 0.09.
- Steps with gold in the top 10: 47.0% -> 49.8%.
- `llm_rerank` alone is +0.007 with p = 0.67 (272 better, 209 worse). It swings more: travel +0.126, iota -0.257, workplace -0.102.
- Iota has only 8 steps from 3 questions. 4 of them got worse, which costs 0.012 of macro on its own.
- The model said "no specific time" for 29% of steps and "present day" for 14%.

| Domain | n | dense | llm_rerank | llm_rrf |
|---|---:|---:|---:|---:|
| bitcoin | 56 | 0.1825 | 0.2256 | 0.2123 |
| cardano | 33 | 0.2279 | 0.2531 | 0.2556 |
| economics | 51 | 0.2321 | 0.2729 | 0.2788 |
| genealogy | 68 | 0.3793 | 0.3957 | 0.3961 |
| history | 636 | 0.2392 | 0.2584 | 0.2543 |
| hsm | 105 | 0.3626 | 0.3987 | 0.4083 |
| iota | 8 | 0.5168 | 0.2595 | 0.3661 |
| law | 23 | 0.3642 | 0.4099 | 0.4351 |
| monero | 28 | 0.1733 | 0.2225 | 0.1947 |
| politics | 119 | 0.4053 | 0.3976 | 0.4098 |
| quant | 15 | 0.1870 | 0.2369 | 0.2029 |
| travel | 52 | 0.2707 | 0.3962 | 0.3381 |
| workplace | 20 | 0.5543 | 0.4528 | 0.5323 |

## Examples (dev)

- Win, history `55786_792_step1`: "Could a German insult Hitler without being arrested?" Time line: "1935 to 1944". Gold moves from 5 to 1 (0.39 -> 1.00).
- Loss, history `77151_58_step4`: "Were the tallboy bombs launched at the Tirpitz re-fuzed as impact weapons?" The model's time line is "1942 to 1943", but the Tallboy attacks on Tirpitz were in 1944. Gold drops from 1 to 5 (1.00 -> 0.39).
