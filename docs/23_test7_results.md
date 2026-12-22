# docs/23 independent validation (test7)

Seeds: 5181, 5182, 5183, 5184, 5185, 5186, 5187, 5188, 5189, 5190, 5191, 5192, 5193, 5194, 5195, 5196, 5197, 5198, 5199, 5200. Parameters from docs/23_cal23.json (FIT5). Unit = seed; paired sign-flip permutation (20,000), paired bootstrap CI (10,000), Holm within each declared family.

## 1. Scenario verification (does each scenario produce the intended behaviour?)

| scenario | msgs | timely | lost | pre-MAC wait > 50 ms (share of delivered) | AODV RREQ / run | AODV RERR / run | share msgs with TRUE max queue on route >= 3 | mean delay of delivered (ms) |
|---|---|---|---|---|---|---|---|---|
| mf24 base | 14400 | 0.770 | 0.221 | 0.038 | 165 | 101 | 0.010 | 72.1 |
| mf24 hm | 14400 | 0.741 | 0.246 | 0.043 | 176 | 128 | 0.008 | 104.4 |
| mf24 zone8 | 14400 | 0.545 | 0.438 | 0.096 | 330 | 221 | 0.200 | 223.9 |
| mf24 hl1 | 14400 | 0.778 | 0.209 | 0.042 | 257 | 173 | 0.014 | 102.3 |
| mf24 nohello | 14400 | 0.780 | 0.201 | 0.056 | 305 | 216 | 0.019 | 138.5 |
| mf96 base | 57600 | 0.687 | 0.306 | 0.030 | 257 | 254 | 0.049 | 65.7 |

## 2. MAC part (queue wait + service) accuracy; messages delivered on the predicted path with pre-MAC wait < 50 ms

(per-seed metric, mean over seeds; difference = predictor minus P0, negative MAE difference = better)

| scenario | predictor | n msgs | MAE ms | bias ms | under-est freq | dMAE vs P0 ms [95% CI] | p (perm) | p Holm (MAE family) | d under-est vs P0 | p Holm (under-est family) |
|---|---|---|---|---|---|---|---|---|---|---|
| mf24 base | P0 original | 9277 | 1.87 | -1.68 | 0.582 | - | - | - | - | - |
| mf24 base | P1 EED all-frames EWMA (beta 0.1) | 9277 | 2.88 | +0.59 | 0.294 | +1.02 [+0.67, +1.51] | 0.0000 | 0.0009 | -0.289 | 0.0009 |
| mf24 base | P2 EWMA of successful frames (beta 0.1) | 9277 | 2.32 | -0.23 | 0.336 | +0.46 [+0.32, +0.61] | 0.0000 | 0.0009 | -0.247 | 0.0009 |
| mf24 base | P3 P2 + smoothed queue (mix) | 9277 | 2.35 | -0.20 | 0.318 | +0.48 [+0.35, +0.61] | 0.0000 | 0.0009 | -0.265 | 0.0009 |
| mf24 hm | P0 original | 8911 | 1.73 | -1.59 | 0.554 | - | - | - | - | - |
| mf24 hm | P1 EED all-frames EWMA (beta 0.1) | 8911 | 2.93 | +0.91 | 0.279 | +1.20 [+0.98, +1.44] | 0.0000 | 0.0009 | -0.275 | 0.0009 |
| mf24 hm | P2 EWMA of successful frames (beta 0.1) | 8911 | 2.23 | -0.16 | 0.326 | +0.50 [+0.37, +0.64] | 0.0000 | 0.0009 | -0.228 | 0.0009 |
| mf24 hm | P3 P2 + smoothed queue (mix) | 8911 | 2.28 | -0.13 | 0.310 | +0.54 [+0.42, +0.68] | 0.0000 | 0.0009 | -0.245 | 0.0009 |
| mf24 zone8 | P0 original | 6437 | 23.76 | -22.69 | 0.768 | - | - | - | - | - |
| mf24 zone8 | P1 EED all-frames EWMA (beta 0.1) | 6437 | 29.91 | +6.95 | 0.356 | +6.15 [+1.41, +12.70] | 0.0120 | 0.0723 | -0.412 | 0.0009 |
| mf24 zone8 | P2 EWMA of successful frames (beta 0.1) | 6437 | 26.26 | -0.44 | 0.391 | +2.50 [-1.77, +8.70] | 0.5037 | 1.0000 | -0.378 | 0.0009 |
| mf24 zone8 | P3 P2 + smoothed queue (mix) | 6437 | 28.49 | +0.79 | 0.359 | +4.74 [+0.20, +11.27] | 0.0790 | 0.3952 | -0.409 | 0.0009 |
| mf24 hl1 | P0 original | 9316 | 1.97 | -1.77 | 0.595 | - | - | - | - | - |
| mf24 hl1 | P1 EED all-frames EWMA (beta 0.1) | 9316 | 3.09 | +0.74 | 0.281 | +1.13 [+0.72, +1.75] | 0.0000 | 0.0009 | -0.313 | 0.0009 |
| mf24 hl1 | P2 EWMA of successful frames (beta 0.1) | 9316 | 2.61 | +0.01 | 0.307 | +0.64 [+0.42, +0.97] | 0.0000 | 0.0009 | -0.287 | 0.0009 |
| mf24 hl1 | P3 P2 + smoothed queue (mix) | 9316 | 2.69 | +0.08 | 0.292 | +0.73 [+0.50, +1.03] | 0.0000 | 0.0009 | -0.303 | 0.0009 |
| mf24 nohello | P0 original | 8692 | 2.48 | -1.81 | 0.626 | - | - | - | - | - |
| mf24 nohello | P1 EED all-frames EWMA (beta 0.1) | 8692 | 4.54 | +1.73 | 0.290 | +2.06 [+1.45, +2.93] | 0.0000 | 0.0009 | -0.336 | 0.0009 |
| mf24 nohello | P2 EWMA of successful frames (beta 0.1) | 8692 | 3.56 | +0.42 | 0.328 | +1.08 [+0.61, +1.73] | 0.0000 | 0.0009 | -0.298 | 0.0009 |
| mf24 nohello | P3 P2 + smoothed queue (mix) | 8692 | 3.60 | +0.38 | 0.308 | +1.12 [+0.70, +1.68] | 0.0000 | 0.0009 | -0.318 | 0.0009 |
| mf96 base | P0 original | 33872 | 6.29 | -5.91 | 0.596 | - | - | - | - | - |
| mf96 base | P1 EED all-frames EWMA (beta 0.1) | 33872 | 6.76 | +0.32 | 0.277 | +0.47 [-0.89, +1.56] | 0.4981 | 1.0000 | -0.319 | 0.0009 |
| mf96 base | P2 EWMA of successful frames (beta 0.1) | 33872 | 6.28 | -0.67 | 0.290 | -0.01 [-1.37, +1.01] | 0.9893 | 1.0000 | -0.305 | 0.0009 |
| mf96 base | P3 P2 + smoothed queue (mix) | 33872 | 6.52 | -0.54 | 0.272 | +0.23 [-0.84, +0.99] | 0.7472 | 1.0000 | -0.324 | 0.0009 |

## 3. MAC-part error by congestion level (largest TRUE queue on the predicted route at generation), pooled over all scenarios, p = 2 s

| bin | n | P0 MAE | P0 bias | P0 under | P2 MAE | P2 bias | P2 under |
|---|---|---|---|---|---|---|---|
| q=0 | 69714 | 2.57 | -2.23 | 0.590 | 3.63 | +0.59 | 0.294 |
| q 1-2 | 5162 | 14.93 | -13.90 | 0.834 | 14.84 | -3.46 | 0.498 |
| q 3-6 | 939 | 54.83 | -53.76 | 0.950 | 50.05 | -21.63 | 0.678 |
| q>=7 | 690 | 185.75 | -184.88 | 0.986 | 147.74 | -35.09 | 0.616 |

## 4. Deadline-miss detection (miss = late OR lost); routed messages only (the source had a route estimate)

(AUC per seed; difference = logistic P(miss) minus P0-predicted-delay score; Holm over scenarios)

| scenario | n routed | miss rate | AUC P0 delay | AUC P2 delay | AUC logistic | dAUC (logit - P0) [95% CI] | p Holm | unrouted msgs: share / miss rate |
|---|---|---|---|---|---|---|---|---|
| mf24 base | 13660 | 0.198 | 0.703 | 0.676 | 0.733 | +0.030 [+0.018, +0.044] | 0.0003 | 0.051 / 0.830 |
| mf24 hm | 13787 | 0.233 | 0.742 | 0.721 | 0.766 | +0.025 [+0.017, +0.033] | 0.0003 | 0.043 / 0.847 |
| mf24 zone8 | 13619 | 0.426 | 0.720 | 0.699 | 0.796 | +0.077 [+0.062, +0.090] | 0.0003 | 0.054 / 0.960 |
| mf24 hl1 | 13650 | 0.184 | 0.702 | 0.708 | 0.744 | +0.042 [+0.025, +0.061] | 0.0003 | 0.052 / 0.909 |
| mf24 nohello | 13677 | 0.188 | 0.629 | 0.658 | 0.668 | +0.038 [+0.020, +0.055] | 0.0006 | 0.050 / 0.835 |
| mf96 base | 54480 | 0.277 | 0.759 | 0.747 | 0.806 | +0.047 [+0.034, +0.061] | 0.0003 | 0.054 / 0.940 |

## 5. Operating points (pooled over all scenarios, routed messages)

| rule | flagged share | precision | recall |
|---|---|---|---|
| P0 predicted delay > 2 s (deadline rule) | 0.000 | nan | 0.000 |
| P2 predicted delay > 2 s (deadline rule) | 0.000 | 0.680 | 0.001 |
| logistic P(miss) >= 0.5 | 0.160 | 0.631 | 0.388 |
| top 20% by P0 delay | 0.338 | 0.473 | 0.616 |
| top 20% by P2 delay | 0.200 | 0.484 | 0.373 |
| top 20% by logistic | 0.200 | 0.583 | 0.450 |

## 6. Lost messages (dropped packets are not ignored)

| scenario | lost share | lost and P0 predicted feasible (< 2 s) among lost | lost: never left the source (no MAC frame) | lost after >= 1 acknowledged hop | lost by MAC retry-limit/expiry |
|---|---|---|---|---|---|
| mf24 base | 0.221 | 1.000 | 0.356 | 0.555 | 0.153 |
| mf24 hm | 0.246 | 1.000 | 0.288 | 0.570 | 0.219 |
| mf24 zone8 | 0.438 | 1.000 | 0.362 | 0.527 | 0.191 |
| mf24 hl1 | 0.209 | 1.000 | 0.367 | 0.539 | 0.160 |
| mf24 nohello | 0.201 | 1.000 | 0.286 | 0.356 | 0.451 |
| mf96 base | 0.306 | 1.000 | 0.373 | 0.568 | 0.085 |

## 7. Total delay of delivered messages (descriptive; includes pre-MAC wait)

| predictor | n | MAE ms | RMSE ms | median AE ms | p95 AE ms | bias ms | under-estimation freq |
|---|---|---|---|---|---|---|---|
| P0 original | 91554 | 47.05 | 364.85 | 0.30 | 67.40 | -46.19 | 0.413 |
| P2 | 91554 | 47.40 | 362.98 | 1.98 | 65.00 | -38.77 | 0.294 |

## 8. Report period (D): accuracy and cost, mf24, primary_only

| scenario | period s | report share of channel airtime | primary timely share | mean report age (s) | P2 MAC-part MAE ms | P0 MAC-part MAE ms | dMAE P2(period) - P2(2 s) ms [95% CI] | p Holm |
|---|---|---|---|---|---|---|---|---|
| base | 2 | 0.374 | 0.770 | 0.38 | 2.32 | 1.87 | - | - |
| base | 1 | 0.529 | 0.723 | 0.20 | 3.12 | 2.42 | +0.80 [+0.24, +1.36] | 0.0299 |
| base | 0.5 | 0.682 | 0.743 | 0.11 | 4.06 | 3.53 | +1.74 [+1.17, +2.40] | 0.0002 |
| zone8 | 2 | 0.277 | 0.545 | 0.44 | 26.26 | 23.76 | - | - |
| zone8 | 1 | 0.410 | 0.524 | 0.25 | 32.43 | 33.42 | +6.17 [-1.77, +12.70] | 0.1201 |
| zone8 | 0.5 | 0.601 | 0.466 | 0.15 | 42.08 | 43.61 | +15.82 [+8.47, +23.51] | 0.0021 |
