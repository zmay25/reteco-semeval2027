# 1a time-aware LLM re-rank of the dense top 15 (current 1a best)

What: a third stage on top of [the 1a dense run](../2026-12-04-1a-dense-noguid-k1000/NOTES.md). A small local LLM, qwen3.5:4b (Ollama 0.40.13, thinking off, temperature 0), is asked two things per question:

1. What time should the answer be about? It replies with one short line, e.g. "19th century", "1933 to 1945", "present day" or "no specific time".
2. For each of the dense top 15 (first 1000 chars): a grade from 0 to 3 against the question and that time (3 = answers it for the right time, 1 = right topic but wrong time). The score is the expected grade under the model's probabilities for the four digits, so documents rarely tie.

Two runs come out. `llm_rerank` sorts the top 15 by the grade. `llm_rrf` fuses the dense rank and the grade rank with RRF (k=60). Ranks 16-1000 stay as they were. Nothing from `guidance_*.jsonl` is used.
Code: `src/reteco_team/llm_rerank.py`. Run: `make llm SPLIT=train TRACKS=1a DOMAINS=hsm` (pilot), then `make llm SPLIT=dev TRACKS=1a`. About 12 s per question on an M4 MacBook (16 GB), so dev 1a took about 1.7 h. Every answer is cached in `runs/llm/cache.sqlite`.

A full train run was too slow, so we piloted on train hsm (105 questions): dense 0.3143, `llm_rerank` 0.2902, `llm_rrf` 0.3094. Both lost to dense there. `llm_rrf` lost less, so it is the variant we report. Dev was then run once.

## Result (dev, macro nDCG@10 over 13 domains)

| | dev |
|---|---:|
| Dense top 1000 (stage 2) | 0.2972 |
| + LLM grade only (`llm_rerank`) | 0.3108 |
| **+ LLM, RRF with dense (`llm_rrf`)** | **0.3167** |

Dense is re-scored here from its run file. Tied scores in cardano give 0.2972 instead of 0.2973.

- `llm_rrf` is +0.020 over dense and up in 9 of 13 domains. Per question: 144 better, 77 worse, 298 the same. Paired randomization test on the macro difference (signs flipped per question, 10,000 times): p = 0.05.
- Questions with gold in the top 10: 54.7% -> 55.9%. This can only change through gold at dense ranks 11-15.
- `llm_rerank` alone is +0.014 with p = 0.39 (150 better, 110 worse). It swings more: quant +0.058, workplace -0.100.
- The model said "no specific time" for 41% of questions and "present day" for 13%.
- Dev domains are small (iota 3 questions, quant 10, law and workplace 11), so per-domain changes are noisy.

| Domain | n | dense | llm_rerank | llm_rrf |
|---|---:|---:|---:|---:|
| bitcoin | 30 | 0.1650 | 0.1759 | 0.1603 |
| cardano | 15 | 0.2097 | 0.2754 | 0.2592 |
| economics | 25 | 0.1844 | 0.2603 | 0.2206 |
| genealogy | 35 | 0.3633 | 0.3453 | 0.3859 |
| history | 240 | 0.2238 | 0.2321 | 0.2344 |
| hsm | 45 | 0.3968 | 0.3712 | 0.3878 |
| iota | 3 | 0.6576 | 0.5832 | 0.6989 |
| law | 11 | 0.3929 | 0.4570 | 0.4491 |
| monero | 19 | 0.1244 | 0.1890 | 0.1568 |
| politics | 45 | 0.4050 | 0.3883 | 0.4219 |
| quant | 10 | 0.0790 | 0.1366 | 0.0742 |
| travel | 30 | 0.2394 | 0.3025 | 0.2710 |
| workplace | 11 | 0.4226 | 0.3231 | 0.3968 |

## Examples (dev)

- Win, history `66521_459`: "Did everyone have to carry identity papers in Nazi Germany?" Time line: "1933 to 1945". The two gold documents move from ranks 2 and 13 to 1 and 8 (0.30 -> 0.62).
- Loss, hsm `18672_660`: "When and how did Stirling's formula become adulterated?" The model says "no specific time" and gold drops from 1 to 3 (1.00 -> 0.50). Same gap as in the failure analysis: for "when did..." questions the time is the answer, so it is not in the question.
