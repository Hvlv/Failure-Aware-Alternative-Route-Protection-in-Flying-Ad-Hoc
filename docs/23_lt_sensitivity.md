# docs/23 sensitivity of the LT decision to the predicted hop delays (development seeds 5171-5176, LT = lifetime_rule, info mode, mf workloads)

For every message the LT decision was recomputed on the SAME network state with other predicted hop delays: P2 = per-node EWMA service time reported in the 48-B state reports; kN = all hop delays multiplied by N (N = 10 ... 300, i.e. up to far larger than any queue-induced error observed). Counts are per decision.

| scenario | decisions | primary flagged at risk (not per-hop OK) | LT copies sent | Per-Hop vs Whole-Route-T disagree (k1) | copy flips: P2 | k10 | k50 | k100 | k300 | per-hop-OK flips: P2 | k10 | k50 | k100 | k300 | max T (s) at k1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mf24 base | 3925 | 0.060 | 0.048 | 0 | 3 | 43 | 189 | 328 | 334 | 4 | 59 | 282 | 521 | 1194 | 0.034 |
| mf24 zone8 | 3855 | 0.112 | 0.084 | 0 | 34 | 76 | 279 | 354 | 362 | 48 | 127 | 532 | 802 | 1450 | 0.287 |
| mf96 base | 15817 | 0.071 | 0.049 | 0 | 35 | 206 | 765 | 1296 | 1273 | 49 | 272 | 1298 | 2395 | 5088 | 0.183 |

Per-Hop vs Whole-Route-T disagreement under scaled delays (decisions where the two feasibility rules would choose differently):

| scenario | k1 | P2 | k10 | k50 | k100 | k300 |
|---|---|---|---|---|---|---|
| mf24 base | 0 | 0 | 0 | 0 | 8 | 11 |
| mf24 zone8 | 0 | 0 | 2 | 2 | 14 | 10 |
| mf96 base | 0 | 0 | 0 | 2 | 19 | 24 |
