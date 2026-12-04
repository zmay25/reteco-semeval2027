# 1a train: ndcg_cut_10 by slice (train_K1000_noguid)

1211 topics. micro = mean over topics; macro = mean of per-domain means (leaderboard style).

## By domain

| group | topics | bm25 micro | bm25 macro | dense_rerank micro | dense_rerank macro | hybrid_rrf micro | hybrid_rrf macro |
|---|---:|---:|---:|---:|---:|---:|---:|
| history | 561 | 0.0654 | 0.0654 | 0.2055 | 0.2055 | 0.1370 | 0.1370 |
| hsm | 105 | 0.1736 | 0.1736 | 0.3143 | 0.3143 | 0.3061 | 0.3061 |
| politics | 105 | 0.2810 | 0.2810 | 0.3883 | 0.3883 | 0.3929 | 0.3929 |
| genealogy | 80 | 0.1243 | 0.1243 | 0.2991 | 0.2991 | 0.2378 | 0.2378 |
| bitcoin | 70 | 0.0856 | 0.0856 | 0.1386 | 0.1386 | 0.1178 | 0.1178 |
| travel | 70 | 0.0506 | 0.0506 | 0.2212 | 0.2212 | 0.1141 | 0.1141 |
| economics | 58 | 0.0382 | 0.0382 | 0.1813 | 0.1813 | 0.1334 | 0.1334 |
| monero | 46 | 0.0382 | 0.0382 | 0.1773 | 0.1773 | 0.0854 | 0.0854 |
| cardano | 36 | 0.1848 | 0.1848 | 0.1880 | 0.1880 | 0.2900 | 0.2900 |
| workplace | 25 | 0.0798 | 0.0798 | 0.3701 | 0.3701 | 0.2654 | 0.2654 |
| law | 24 | 0.0946 | 0.0946 | 0.2637 | 0.2637 | 0.1571 | 0.1571 |
| quant | 24 | 0.0255 | 0.0255 | 0.1592 | 0.1592 | 0.1115 | 0.1115 |
| iota | 7 | 0.1563 | 0.1563 | 0.2338 | 0.2338 | 0.3358 | 0.3358 |

## By granularity

| group | topics | bm25 micro | bm25 macro | dense_rerank micro | dense_rerank macro | hybrid_rrf micro | hybrid_rrf macro |
|---|---:|---:|---:|---:|---:|---:|---:|
| year | 375 | 0.1361 | 0.1114 | 0.2666 | 0.2001 | 0.2156 | 0.1817 |
| vague period or event | 183 | 0.0865 | 0.1018 | 0.2158 | 0.2729 | 0.1834 | 0.2516 |
| century or longer | 173 | 0.0363 | 0.0570 | 0.1731 | 0.1277 | 0.1087 | 0.1411 |
| day to week | 155 | 0.1198 | 0.1062 | 0.2650 | 0.2755 | 0.2062 | 0.2210 |
| decade | 140 | 0.0860 | 0.0933 | 0.2436 | 0.2969 | 0.1965 | 0.2108 |
| month or quarter | 61 | 0.0594 | 0.0624 | 0.2368 | 0.2986 | 0.1463 | 0.1751 |
| sub-day / technical | 57 | 0.1166 | 0.1010 | 0.1930 | 0.1527 | 0.1541 | 0.1291 |
| unspecified | 47 | 0.0638 | 0.0815 | 0.1827 | 0.1787 | 0.1469 | 0.1490 |
| other | 20 | 0.1716 | 0.0943 | 0.3019 | 0.3030 | 0.2861 | 0.3268 |

## By reasoning_class

| group | topics | bm25 micro | bm25 macro | dense_rerank micro | dense_rerank macro | hybrid_rrf micro | hybrid_rrf macro |
|---|---:|---:|---:|---:|---:|---:|---:|
| event_analysis_and_localization | 435 | 0.1369 | 0.1120 | 0.2563 | 0.2535 | 0.2160 | 0.2064 |
| time_period_contextualization | 256 | 0.0670 | 0.0970 | 0.2270 | 0.2510 | 0.1606 | 0.2049 |
| origins_evolution_comparative_analysis | 171 | 0.0717 | 0.1511 | 0.2133 | 0.2801 | 0.1550 | 0.2339 |
| trends_changes_and_cross_period | 117 | 0.0744 | 0.1195 | 0.1817 | 0.1844 | 0.1381 | 0.1858 |
| event_verification_and_authenticity | 80 | 0.1290 | 0.1295 | 0.2718 | 0.2964 | 0.2211 | 0.2341 |
| materials_artifacts_and_provenance | 68 | 0.0635 | 0.0607 | 0.2446 | 0.2624 | 0.1675 | 0.1466 |
| other (small classes) | 48 | 0.1329 | 0.1586 | 0.2774 | 0.2357 | 0.2429 | 0.2958 |
| unspecified | 36 | 0.0507 | 0.0507 | 0.1559 | 0.1507 | 0.1267 | 0.1288 |

## By is_temporal

| group | topics | bm25 micro | bm25 macro | dense_rerank micro | dense_rerank macro | hybrid_rrf micro | hybrid_rrf macro |
|---|---:|---:|---:|---:|---:|---:|---:|
| true | 1150 | 0.1006 | 0.1092 | 0.2376 | 0.2470 | 0.1857 | 0.2103 |
| false | 61 | 0.0781 | 0.0871 | 0.1866 | 0.1780 | 0.1547 | 0.1511 |

