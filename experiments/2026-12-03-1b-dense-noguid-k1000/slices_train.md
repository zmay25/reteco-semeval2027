# 1b train: ndcg_cut_10 by slice (train_K1000_noguid)

2762 topics. micro = mean over topics; macro = mean of per-domain means (leaderboard style).

## By domain

| group | topics | bm25 micro | bm25 macro | dense_rerank micro | dense_rerank macro | hybrid_rrf micro | hybrid_rrf macro |
|---|---:|---:|---:|---:|---:|---:|---:|
| history | 1421 | 0.0614 | 0.0614 | 0.2060 | 0.2060 | 0.1262 | 0.1262 |
| politics | 266 | 0.2403 | 0.2403 | 0.4148 | 0.4148 | 0.3901 | 0.3901 |
| hsm | 254 | 0.1729 | 0.1729 | 0.3273 | 0.3273 | 0.3280 | 0.3280 |
| genealogy | 159 | 0.1181 | 0.1181 | 0.4067 | 0.4067 | 0.2786 | 0.2786 |
| travel | 133 | 0.0423 | 0.0423 | 0.2255 | 0.2255 | 0.1034 | 0.1034 |
| bitcoin | 132 | 0.0888 | 0.0888 | 0.1442 | 0.1442 | 0.1227 | 0.1227 |
| economics | 130 | 0.0300 | 0.0300 | 0.2030 | 0.2030 | 0.1428 | 0.1428 |
| monero | 73 | 0.0622 | 0.0622 | 0.2628 | 0.2628 | 0.1324 | 0.1324 |
| cardano | 57 | 0.1655 | 0.1655 | 0.1847 | 0.1847 | 0.3135 | 0.3135 |
| law | 53 | 0.0854 | 0.0854 | 0.2824 | 0.2824 | 0.1890 | 0.1890 |
| quant | 37 | 0.0085 | 0.0085 | 0.1533 | 0.1533 | 0.1300 | 0.1300 |
| workplace | 31 | 0.1162 | 0.1162 | 0.3913 | 0.3913 | 0.3209 | 0.3209 |
| iota | 16 | 0.1403 | 0.1403 | 0.1207 | 0.1207 | 0.2594 | 0.2594 |

## By granularity

| group | topics | bm25 micro | bm25 macro | dense_rerank micro | dense_rerank macro | hybrid_rrf micro | hybrid_rrf macro |
|---|---:|---:|---:|---:|---:|---:|---:|
| year | 874 | 0.1259 | 0.1023 | 0.2882 | 0.2303 | 0.2240 | 0.1911 |
| century or longer | 449 | 0.0367 | 0.0428 | 0.1763 | 0.1534 | 0.1093 | 0.1261 |
| vague period or event | 448 | 0.0861 | 0.0902 | 0.2136 | 0.2569 | 0.1730 | 0.2279 |
| decade | 386 | 0.0957 | 0.0971 | 0.2666 | 0.3228 | 0.1908 | 0.2434 |
| day to week | 303 | 0.1069 | 0.0957 | 0.2891 | 0.2663 | 0.2166 | 0.2412 |
| month or quarter | 137 | 0.0675 | 0.0565 | 0.2574 | 0.3058 | 0.1668 | 0.1719 |
| sub-day / technical | 88 | 0.0985 | 0.0793 | 0.1833 | 0.1625 | 0.1492 | 0.1274 |
| unspecified | 45 | 0.0542 | 0.0450 | 0.2927 | 0.2612 | 0.1968 | 0.2118 |
| other | 32 | 0.1577 | 0.0907 | 0.2780 | 0.2878 | 0.2895 | 0.3186 |

## By reasoning_class

| group | topics | bm25 micro | bm25 macro | dense_rerank micro | dense_rerank macro | hybrid_rrf micro | hybrid_rrf macro |
|---|---:|---:|---:|---:|---:|---:|---:|
| event_analysis_and_localization | 974 | 0.1228 | 0.1070 | 0.2620 | 0.2730 | 0.2189 | 0.2305 |
| time_period_contextualization | 604 | 0.0677 | 0.0864 | 0.2338 | 0.2499 | 0.1502 | 0.1917 |
| origins_evolution_comparative_analysis | 455 | 0.0646 | 0.1461 | 0.2225 | 0.3236 | 0.1691 | 0.3075 |
| trends_changes_and_cross_period | 264 | 0.0665 | 0.0689 | 0.2107 | 0.2065 | 0.1389 | 0.1686 |
| event_verification_and_authenticity | 179 | 0.1428 | 0.1463 | 0.3035 | 0.3601 | 0.2264 | 0.2788 |
| materials_artifacts_and_provenance | 145 | 0.0810 | 0.0684 | 0.2767 | 0.2662 | 0.1851 | 0.1531 |
| other (small classes) | 110 | 0.1189 | 0.1499 | 0.3121 | 0.2645 | 0.2280 | 0.2846 |
| unspecified | 31 | 0.0617 | 0.0319 | 0.2781 | 0.3418 | 0.1850 | 0.2789 |

## By is_temporal

| group | topics | bm25 micro | bm25 macro | dense_rerank micro | dense_rerank macro | hybrid_rrf micro | hybrid_rrf macro |
|---|---:|---:|---:|---:|---:|---:|---:|
| true | 2692 | 0.0947 | 0.1025 | 0.2497 | 0.2544 | 0.1868 | 0.2177 |
| false | 70 | 0.0694 | 0.0525 | 0.2637 | 0.2489 | 0.1843 | 0.2102 |

