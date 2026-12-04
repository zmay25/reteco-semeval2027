# 1b train: where the dense re-rank succeeds and fails (train_K1000_noguid)

hit = a gold document in the top 10. rerank miss = gold in the BM25 top 1000 but not in the dense top 10. pool miss = no gold in the BM25 top 1000.

## Success rate by domain

| domain | topics | BM25 hit | dense hit | dense gold at 1 | rerank miss | pool miss | dense nDCG@10 |
|---|---:|---:|---:|---:|---:|---:|---:|
| politics | 266 | 42% | 69% | 23% | 24% | 8% | 0.415 |
| genealogy | 159 | 23% | 63% | 28% | 23% | 14% | 0.407 |
| workplace | 31 | 19% | 58% | 19% | 10% | 32% | 0.391 |
| hsm | 254 | 35% | 56% | 17% | 31% | 12% | 0.327 |
| law | 53 | 21% | 51% | 17% | 30% | 19% | 0.282 |
| monero | 73 | 14% | 47% | 15% | 16% | 37% | 0.263 |
| cardano | 57 | 37% | 46% | 5% | 49% | 5% | 0.185 |
| travel | 133 | 9% | 40% | 10% | 22% | 38% | 0.226 |
| economics | 130 | 7% | 39% | 12% | 33% | 28% | 0.203 |
| history | 1421 | 12% | 37% | 12% | 7% | 56% | 0.206 |
| quant | 37 | 3% | 32% | 5% | 35% | 32% | 0.153 |
| bitcoin | 132 | 14% | 27% | 8% | 35% | 39% | 0.144 |
| iota | 16 | 19% | 19% | 6% | 75% | 6% | 0.121 |
| **macro** | 2762 | 20% | 45% | 14% | 30% | 25% | 0.256 |

## Dense vs BM25, per topic

- both hit: 437
- dense hit, BM25 missed: 771
- BM25 hit, dense missed: 61
- both missed: 1493

## Failed vs successful topics

All topics pooled (micro), so history weighs a lot, most of all among pool misses.

| | hit | rerank miss | pool miss |
|---|---:|---:|---:|
| topics | 1208 | 483 | 1071 |
| from history | 43% | 21% | 74% |
| median words in query | 134 | 120 | 174 |
| query names a year, decade or century | 53% | 49% | 49% |
| query uses relative time (recent, now, still...) | 34% | 35% | 34% |
| guidance says non-temporal | 3% | 3% | 2% |
| guidance granularity is century or longer | 13% | 12% | 22% |
| mean gold documents per topic | 1.6 | 1.5 | 1.5 |
| median gold document length (chars) | 1606 | 1552 | 1085 |
| gold documents cut at 2000 chars for embedding | 36% | 40% | 12% |

## Does the period in the query show up in the documents?

Only the 1395 topics whose query names a year, decade or century. A document matches if it mentions a year or century inside that period. Rough: for "when did..." questions the answer's date is not in the query at all.

| | hit | rerank miss |
|---|---:|---:|
| gold documents that mention the period | 57% | 40% |
| ... within the first 2000 chars (what the embedder sees) | 52% | 34% |
| wrong documents in the dense top 10 that mention it | 50% | 51% |

## Rerank misses (483 topics): where was the gold document?

- gold below 100 in BM25: 267 (55%)
- BM25 had gold at 11-100: 155 (32%)
- BM25 had gold in its top 10 (dense pushed it out): 61 (13%)
- dense 11-30: 275 (57%)
- dense 31-100: 160 (33%)
- dense below 100: 48 (10%)
