# 1a train: where the dense re-rank succeeds and fails (train_K1000_noguid)

hit = a gold document in the top 10. rerank miss = gold in the BM25 top 1000 but not in the dense top 10. pool miss = no gold in the BM25 top 1000.

## Success rate by domain

| domain | topics | BM25 hit | dense hit | dense gold at 1 | rerank miss | pool miss | dense nDCG@10 |
|---|---:|---:|---:|---:|---:|---:|---:|
| politics | 105 | 52% | 70% | 30% | 26% | 4% | 0.388 |
| workplace | 25 | 20% | 68% | 36% | 24% | 8% | 0.370 |
| law | 24 | 25% | 67% | 17% | 21% | 12% | 0.264 |
| hsm | 105 | 44% | 64% | 27% | 30% | 7% | 0.314 |
| genealogy | 80 | 29% | 59% | 26% | 24% | 18% | 0.299 |
| iota | 7 | 43% | 57% | 29% | 43% | 0% | 0.234 |
| cardano | 36 | 47% | 53% | 8% | 42% | 6% | 0.188 |
| economics | 58 | 12% | 50% | 14% | 34% | 16% | 0.181 |
| monero | 46 | 15% | 50% | 13% | 22% | 28% | 0.177 |
| history | 561 | 16% | 48% | 18% | 7% | 45% | 0.206 |
| travel | 70 | 13% | 46% | 11% | 26% | 29% | 0.221 |
| quant | 24 | 4% | 42% | 8% | 25% | 33% | 0.159 |
| bitcoin | 70 | 16% | 37% | 9% | 33% | 30% | 0.139 |
| **macro** | 1211 | 26% | 55% | 19% | 27% | 18% | 0.242 |

## Dense vs BM25, per topic

- both hit: 245
- dense hit, BM25 missed: 389
- BM25 hit, dense missed: 35
- both missed: 542

## Failed vs successful topics

All topics pooled (micro), so history weighs a lot, most of all among pool misses.

| | hit | rerank miss | pool miss |
|---|---:|---:|---:|
| topics | 634 | 224 | 353 |
| from history | 43% | 18% | 71% |
| median words in query | 115 | 104 | 164 |
| query names a year, decade or century | 48% | 48% | 51% |
| query uses relative time (recent, now, still...) | 33% | 35% | 36% |
| guidance says non-temporal | 4% | 5% | 6% |
| guidance granularity is century or longer | 13% | 11% | 19% |
| mean gold documents per topic | 3.8 | 3.1 | 3.6 |
| median gold document length (chars) | 1434 | 1321 | 1142 |
| gold documents cut at 2000 chars for embedding | 29% | 31% | 12% |

## Does the period in the query show up in the documents?

Only the 594 topics whose query names a year, decade or century. A document matches if it mentions a year or century inside that period. Rough: for "when did..." questions the answer's date is not in the query at all.

| | hit | rerank miss |
|---|---:|---:|
| gold documents that mention the period | 42% | 33% |
| ... within the first 2000 chars (what the embedder sees) | 38% | 29% |
| wrong documents in the dense top 10 that mention it | 46% | 46% |

## Rerank misses (224 topics): where was the gold document?

- gold below 100 in BM25: 114 (51%)
- BM25 had gold at 11-100: 75 (33%)
- BM25 had gold in its top 10 (dense pushed it out): 35 (16%)
- dense 11-30: 123 (55%)
- dense 31-100: 72 (32%)
- dense below 100: 29 (13%)
