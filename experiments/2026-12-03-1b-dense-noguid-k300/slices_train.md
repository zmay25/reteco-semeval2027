# 1b train: ndcg_cut_10 by slice (train_K300_noguid)

2762 topics. micro = mean over topics; macro = mean of per-domain means (leaderboard style).

## By domain

| group | topics | bm25 micro | bm25 macro | dense_rerank micro | dense_rerank macro | hybrid_rrf micro | hybrid_rrf macro |
|---|---:|---:|---:|---:|---:|---:|---:|
| history | 1421 | 0.0614 | 0.0614 | 0.1748 | 0.1748 | 0.1136 | 0.1136 |
| politics | 266 | 0.2403 | 0.2403 | 0.4127 | 0.4127 | 0.3638 | 0.3638 |
| hsm | 254 | 0.1729 | 0.1729 | 0.3456 | 0.3456 | 0.2956 | 0.2956 |
| genealogy | 159 | 0.1181 | 0.1181 | 0.3321 | 0.3321 | 0.2579 | 0.2579 |
| travel | 133 | 0.0423 | 0.0423 | 0.1718 | 0.1718 | 0.0990 | 0.0990 |
| bitcoin | 132 | 0.0888 | 0.0888 | 0.1477 | 0.1477 | 0.1043 | 0.1043 |
| economics | 130 | 0.0300 | 0.0300 | 0.1800 | 0.1800 | 0.0998 | 0.0998 |
| monero | 73 | 0.0622 | 0.0622 | 0.2184 | 0.2184 | 0.1267 | 0.1267 |
| cardano | 57 | 0.1655 | 0.1655 | 0.2091 | 0.2091 | 0.3057 | 0.3057 |
| law | 53 | 0.0854 | 0.0854 | 0.2575 | 0.2575 | 0.1686 | 0.1686 |
| quant | 37 | 0.0085 | 0.0085 | 0.1265 | 0.1265 | 0.1185 | 0.1185 |
| workplace | 31 | 0.1162 | 0.1162 | 0.3906 | 0.3906 | 0.2794 | 0.2794 |
| iota | 16 | 0.1403 | 0.1403 | 0.1647 | 0.1647 | 0.2708 | 0.2708 |

## By granularity

| group | topics | bm25 micro | bm25 macro | dense_rerank micro | dense_rerank macro | hybrid_rrf micro | hybrid_rrf macro |
|---|---:|---:|---:|---:|---:|---:|---:|
| year | 874 | 0.1259 | 0.1023 | 0.2650 | 0.2182 | 0.2048 | 0.1726 |
| century or longer | 449 | 0.0367 | 0.0428 | 0.1430 | 0.1364 | 0.0956 | 0.1108 |
| vague period or event | 448 | 0.0861 | 0.0902 | 0.2038 | 0.2586 | 0.1561 | 0.2079 |
| decade | 386 | 0.0957 | 0.0971 | 0.2360 | 0.3084 | 0.1763 | 0.2293 |
| day to week | 303 | 0.1069 | 0.0957 | 0.2714 | 0.2691 | 0.1959 | 0.2126 |
| month or quarter | 137 | 0.0675 | 0.0565 | 0.2186 | 0.2406 | 0.1454 | 0.1477 |
| sub-day / technical | 88 | 0.0985 | 0.0793 | 0.1686 | 0.1385 | 0.1436 | 0.1252 |
| unspecified | 45 | 0.0542 | 0.0450 | 0.2503 | 0.2303 | 0.1473 | 0.1597 |
| other | 32 | 0.1577 | 0.0907 | 0.2769 | 0.3015 | 0.2739 | 0.2952 |

## By reasoning_class

| group | topics | bm25 micro | bm25 macro | dense_rerank micro | dense_rerank macro | hybrid_rrf micro | hybrid_rrf macro |
|---|---:|---:|---:|---:|---:|---:|---:|
| event_analysis_and_localization | 974 | 0.1228 | 0.1070 | 0.2416 | 0.2506 | 0.2049 | 0.2221 |
| time_period_contextualization | 604 | 0.0677 | 0.0864 | 0.2039 | 0.2306 | 0.1349 | 0.1740 |
| origins_evolution_comparative_analysis | 455 | 0.0646 | 0.1461 | 0.2071 | 0.3131 | 0.1491 | 0.2898 |
| trends_changes_and_cross_period | 264 | 0.0665 | 0.0689 | 0.1990 | 0.2102 | 0.1147 | 0.1554 |
| event_verification_and_authenticity | 179 | 0.1428 | 0.1463 | 0.2818 | 0.3628 | 0.2109 | 0.2308 |
| materials_artifacts_and_provenance | 145 | 0.0810 | 0.0684 | 0.2300 | 0.1944 | 0.1711 | 0.1420 |
| other (small classes) | 110 | 0.1189 | 0.1499 | 0.2628 | 0.2542 | 0.1961 | 0.2515 |
| unspecified | 31 | 0.0617 | 0.0319 | 0.2430 | 0.3132 | 0.1259 | 0.1654 |

## By is_temporal

| group | topics | bm25 micro | bm25 macro | dense_rerank micro | dense_rerank macro | hybrid_rrf micro | hybrid_rrf macro |
|---|---:|---:|---:|---:|---:|---:|---:|
| true | 2692 | 0.0947 | 0.1025 | 0.2262 | 0.2398 | 0.1696 | 0.2006 |
| false | 70 | 0.0694 | 0.0525 | 0.2351 | 0.2235 | 0.1522 | 0.1628 |

