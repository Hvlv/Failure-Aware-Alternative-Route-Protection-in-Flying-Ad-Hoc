# docs/23 independent validation (fit5b)

Seeds: 5171, 5172, 5173, 5174, 5175, 5176. Parameters from docs/23_cal23.json (FIT5). Unit = seed; paired sign-flip permutation (20,000), paired bootstrap CI (10,000), Holm within each declared family.

## 1. Scenario verification (does each scenario produce the intended behaviour?)

| scenario | msgs | timely | lost | pre-MAC wait > 50 ms (share of delivered) | AODV RREQ / run | AODV RERR / run | share msgs with TRUE max queue on route >= 3 | mean delay of delivered (ms) |
|---|---|---|---|---|---|---|---|---|
| mf24 base | 4320 | 0.650 | 0.348 | 0.028 | 161 | 128 | 0.010 | 36.6 |
| mf24 hm | 4320 | 0.685 | 0.299 | 0.059 | 282 | 201 | 0.014 | 142.7 |
| mf24 zone8 | 4320 | 0.470 | 0.518 | 0.098 | 406 | 244 | 0.240 | 221.9 |
| mf24 hl1 | 4320 | 0.688 | 0.300 | 0.053 | 419 | 317 | 0.020 | 96.5 |
| mf24 nohello | 4320 | 0.711 | 0.280 | 0.054 | 433 | 328 | 0.017 | 81.9 |
| mf96 base | 17280 | 0.536 | 0.457 | 0.035 | 376 | 448 | 0.060 | 105.9 |

## 2. MAC part (queue wait + service) accuracy; messages delivered on the predicted path with pre-MAC wait < 50 ms

(per-seed metric, mean over seeds; difference = predictor minus P0, negative MAE difference = better)

| scenario | predictor | n msgs | MAE ms | bias ms | under-est freq | dMAE vs P0 ms [95% CI] | p (perm) | p Holm (MAE family) | d under-est vs P0 | p Holm (under-est family) |
|---|---|---|---|---|---|---|---|---|---|---|
| mf24 base | P0 original | 2143 | 2.48 | -2.21 | 0.586 | - | - | - | - | - |
| mf24 base | P1 EED all-frames EWMA (beta 0.1) | 2143 | 3.87 | +0.89 | 0.329 | +1.39 [+0.68, +2.14] | 0.0314 | 0.5355 | -0.256 | 0.5499 |
| mf24 base | P2 EWMA of successful frames (beta 0.1) | 2143 | 4.08 | +0.86 | 0.386 | +1.60 [+0.88, +2.51] | 0.0308 | 0.5355 | -0.200 | 0.5499 |
| mf24 base | P3 P2 + smoothed queue (mix) | 2143 | 3.98 | +0.72 | 0.379 | +1.50 [+0.87, +2.23] | 0.0297 | 0.5355 | -0.207 | 0.5499 |
| mf24 hm | P0 original | 2439 | 2.76 | -2.60 | 0.570 | - | - | - | - | - |
| mf24 hm | P1 EED all-frames EWMA (beta 0.1) | 2439 | 3.88 | +0.50 | 0.247 | +1.12 [+0.54, +1.60] | 0.0618 | 0.7865 | -0.323 | 0.5499 |
| mf24 hm | P2 EWMA of successful frames (beta 0.1) | 2439 | 3.68 | +0.01 | 0.360 | +0.92 [+0.45, +1.29] | 0.0610 | 0.7865 | -0.210 | 0.5499 |
| mf24 hm | P3 P2 + smoothed queue (mix) | 2439 | 3.71 | +0.03 | 0.351 | +0.95 [+0.57, +1.27] | 0.0312 | 0.5355 | -0.219 | 0.5499 |
| mf24 zone8 | P0 original | 1657 | 25.40 | -23.62 | 0.748 | - | - | - | - | - |
| mf24 zone8 | P1 EED all-frames EWMA (beta 0.1) | 1657 | 30.79 | +9.78 | 0.357 | +5.39 [+0.21, +10.23] | 0.1208 | 0.8459 | -0.391 | 0.5499 |
| mf24 zone8 | P2 EWMA of successful frames (beta 0.1) | 1657 | 35.73 | +13.11 | 0.422 | +10.34 [+4.78, +17.27] | 0.0321 | 0.5355 | -0.326 | 0.5499 |
| mf24 zone8 | P3 P2 + smoothed queue (mix) | 1657 | 32.85 | +9.33 | 0.393 | +7.46 [+2.85, +12.71] | 0.0605 | 0.7865 | -0.355 | 0.5499 |
| mf24 hl1 | P0 original | 2192 | 4.10 | -3.88 | 0.595 | - | - | - | - | - |
| mf24 hl1 | P1 EED all-frames EWMA (beta 0.1) | 2192 | 4.83 | -0.05 | 0.320 | +0.73 [-0.88, +1.85] | 0.4123 | 0.9932 | -0.275 | 0.5499 |
| mf24 hl1 | P2 EWMA of successful frames (beta 0.1) | 2192 | 4.72 | -0.28 | 0.405 | +0.62 [-0.17, +1.21] | 0.1845 | 0.9225 | -0.190 | 0.5499 |
| mf24 hl1 | P3 P2 + smoothed queue (mix) | 2192 | 4.85 | -0.13 | 0.385 | +0.75 [-0.02, +1.36] | 0.1253 | 0.8459 | -0.210 | 0.5499 |
| mf24 nohello | P0 original | 2170 | 2.91 | -2.49 | 0.652 | - | - | - | - | - |
| mf24 nohello | P1 EED all-frames EWMA (beta 0.1) | 2170 | 4.31 | +0.98 | 0.314 | +1.40 [+0.54, +2.36] | 0.0614 | 0.7865 | -0.338 | 0.5499 |
| mf24 nohello | P2 EWMA of successful frames (beta 0.1) | 2170 | 4.27 | +0.41 | 0.424 | +1.36 [+0.49, +2.38] | 0.0690 | 0.7865 | -0.229 | 0.5499 |
| mf24 nohello | P3 P2 + smoothed queue (mix) | 2170 | 4.09 | +0.13 | 0.410 | +1.18 [+0.51, +1.93] | 0.0645 | 0.7865 | -0.243 | 0.5499 |
| mf96 base | P0 original | 8020 | 6.39 | -5.89 | 0.616 | - | - | - | - | - |
| mf96 base | P1 EED all-frames EWMA (beta 0.1) | 8020 | 6.85 | -0.40 | 0.288 | +0.47 [-0.68, +1.40] | 0.4445 | 0.9932 | -0.328 | 0.5499 |
| mf96 base | P2 EWMA of successful frames (beta 0.1) | 8020 | 6.98 | -0.51 | 0.351 | +0.59 [-0.28, +1.33] | 0.2502 | 0.9932 | -0.265 | 0.5499 |
| mf96 base | P3 P2 + smoothed queue (mix) | 8020 | 6.90 | -0.80 | 0.331 | +0.52 [-0.34, +1.13] | 0.2483 | 0.9932 | -0.285 | 0.5499 |

## 3. MAC-part error by congestion level (largest TRUE queue on the predicted route at generation), pooled over all scenarios, p = 2 s

| bin | n | P0 MAE | P0 bias | P0 under | P2 MAE | P2 bias | P2 under |
|---|---|---|---|---|---|---|---|
| q=0 | 16638 | 2.51 | -2.14 | 0.580 | 3.81 | +0.84 | 0.341 |
| q 1-2 | 1595 | 12.97 | -11.47 | 0.733 | 14.54 | -1.05 | 0.468 |
| q 3-6 | 231 | 45.25 | -44.34 | 0.957 | 44.26 | -2.59 | 0.636 |
| q>=7 | 157 | 183.37 | -183.25 | 0.981 | 245.92 | +93.63 | 0.561 |

## 4. Deadline-miss detection (miss = late OR lost); routed messages only (the source had a route estimate)

(AUC per seed; difference = logistic P(miss) minus P0-predicted-delay score; Holm over scenarios)

| scenario | n routed | miss rate | AUC P0 delay | AUC P2 delay | AUC logistic | dAUC (logit - P0) [95% CI] | p Holm | unrouted msgs: share / miss rate |
|---|---|---|---|---|---|---|---|---|
| mf24 base | 3927 | 0.290 | 0.656 | 0.621 | 0.679 | +0.023 [-0.003, +0.048] | 0.2404 | 0.091 / 0.949 |
| mf24 hm | 3938 | 0.258 | 0.768 | 0.737 | 0.808 | +0.039 [+0.012, +0.075] | 0.2404 | 0.088 / 0.903 |
| mf24 zone8 | 3887 | 0.479 | 0.730 | 0.741 | 0.798 | +0.069 [+0.039, +0.100] | 0.1749 | 0.100 / 0.993 |
| mf24 hl1 | 3917 | 0.254 | 0.719 | 0.705 | 0.736 | +0.016 [+0.005, +0.027] | 0.2404 | 0.093 / 0.871 |
| mf24 nohello | 3934 | 0.232 | 0.647 | 0.761 | 0.675 | +0.028 [+0.009, +0.044] | 0.2404 | 0.089 / 0.868 |
| mf96 base | 15522 | 0.406 | 0.750 | 0.730 | 0.813 | +0.063 [+0.036, +0.092] | 0.1749 | 0.102 / 0.979 |

## 5. Operating points (pooled over all scenarios, routed messages)

| rule | flagged share | precision | recall |
|---|---|---|---|
| P0 predicted delay > 2 s (deadline rule) | 0.000 | nan | 0.000 |
| P2 predicted delay > 2 s (deadline rule) | 0.002 | 0.702 | 0.003 |
| logistic P(miss) >= 0.5 | 0.210 | 0.680 | 0.411 |
| top 20% by P0 delay | 0.218 | 0.613 | 0.385 |
| top 20% by P2 delay | 0.200 | 0.605 | 0.348 |
| top 20% by logistic | 0.200 | 0.687 | 0.395 |

## 6. Lost messages (dropped packets are not ignored)

| scenario | lost share | lost and P0 predicted feasible (< 2 s) among lost | lost: never left the source (no MAC frame) | lost after >= 1 acknowledged hop | lost by MAC retry-limit/expiry |
|---|---|---|---|---|---|
| mf24 base | 0.348 | 1.000 | 0.298 | 0.629 | 0.130 |
| mf24 hm | 0.299 | 1.000 | 0.281 | 0.603 | 0.210 |
| mf24 zone8 | 0.518 | 1.000 | 0.400 | 0.506 | 0.161 |
| mf24 hl1 | 0.300 | 1.000 | 0.275 | 0.625 | 0.200 |
| mf24 nohello | 0.280 | 1.000 | 0.181 | 0.620 | 0.311 |
| mf96 base | 0.457 | 1.000 | 0.363 | 0.599 | 0.064 |

## 7. Total delay of delivered messages (descriptive; includes pre-MAC wait)

| predictor | n | MAE ms | RMSE ms | median AE ms | p95 AE ms | bias ms | under-estimation freq |
|---|---|---|---|---|---|---|---|
| P0 original | 22992 | 39.07 | 246.25 | 0.31 | 87.30 | -38.15 | 0.415 |
| P2 | 22992 | 41.60 | 254.55 | 2.15 | 89.11 | -24.51 | 0.318 |

## 8. Report period (D): accuracy and cost, mf24, primary_only

| scenario | period s | report share of channel airtime | primary timely share | mean report age (s) | P2 MAC-part MAE ms | P0 MAC-part MAE ms | dMAE P2(period) - P2(2 s) ms [95% CI] | p Holm |
|---|---|---|---|---|---|---|---|---|
| base | 2 | 0.346 | 0.650 | 0.41 | 4.08 | 2.48 | - | - |
| base | 1 | 0.495 | 0.544 | 0.21 | 4.98 | 4.55 | +0.90 [-1.16, +3.00] | 0.9377 |
| base | 0.5 | 0.682 | 0.578 | 0.11 | 5.66 | 4.50 | +1.58 [+0.27, +3.02] | 0.3688 |
| zone8 | 2 | 0.263 | 0.470 | 0.48 | 35.73 | 25.40 | - | - |
| zone8 | 1 | 0.419 | 0.410 | 0.27 | 36.44 | 28.45 | +0.71 [-6.18, +8.78] | 0.9377 |
| zone8 | 0.5 | 0.588 | 0.375 | 0.15 | 53.49 | 32.25 | +17.75 [+0.36, +36.75] | 0.5625 |
