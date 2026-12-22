# docs/23 model development on FIT5 (seeds 5171-5176; exploratory; development pool)

All parameters in this file are tagged **[CAL-FIT5]** (fitted here) or **[LIT]** / **[IMPL]**. Nothing here is a confirmatory result.

Check: original predictor recomputed from the logged qHat equals the logged TP for 1.0000 of 27274 messages.

## 1. MAC part (queue wait + service, summed over hops): messages delivered on the predicted path with pre-MAC wait < 50 ms

| predictor | n | MAE ms | RMSE ms | median AE ms | p95 AE ms | bias ms | under-estimation freq |
|---|---|---|---|---|---|---|---|
| M0 original (2.81 ms x (1+q)) | 14259 | 6.34 | 27.87 | 0.28 | 25.37 | -5.84 | 0.607 |
| M1 EED (Q+1)E[T], EWMA beta=0.1 all frames (EED as published) | 14259 | 7.85 | 40.23 | 1.78 | 26.48 | +1.57 | 0.277 |
| M1 EED (Q+1)E[T], EWMA beta=0.1 successful frames only | 14259 | 6.83 | 31.02 | 1.46 | 23.98 | -0.15 | 0.302 |
| M1 EED (Q+1)E[T], EWMA beta=0.3 successful frames only | 14259 | 7.01 | 33.95 | 1.20 | 24.87 | -0.20 | 0.366 |
| M2 beta=0.1, queue = bar(reported q, smoothed q) | 14259 | 8.31 | 31.81 | 1.93 | 31.25 | +1.30 | 0.274 |
| M2 beta=0.1, queue = max(reported q, smoothed q) | 14259 | 9.24 | 42.77 | 2.06 | 35.10 | +3.71 | 0.242 |
| M2 beta=0.1, queue = mix(reported q, smoothed q) | 14259 | 7.92 | 33.92 | 1.85 | 29.67 | +1.43 | 0.268 |
| ablation: sum E[T] only (no queue term) | 14259 | 7.27 | 30.14 | 1.67 | 22.92 | -3.33 | 0.323 |
| M3 EED x (1 + kappa*CBR), kappa=0.00 [CAL-FIT5], beta 0.1 succ | 14259 | 6.83 | 31.02 | 1.46 | 23.98 | -0.15 | 0.302 |

Best estimator variant on FIT5 by MAC-part MAE: **0.1 succ** [CAL-FIT5] (variants A/B/C MAE = 7.85 / 6.83 / 7.01 ms).

## 2. Per-hop accuracy (queue wait + service at the same node, hops of delivered messages that are on both P and the actual path)

| predictor | n | MAE ms | RMSE ms | median AE ms | p95 AE ms | bias ms | under-estimation freq |
|---|---|---|---|---|---|---|---|
| M0 original | 27521 | 6.41 | 28.22 | 0.29 | 26.29 | -5.75 | 0.633 |
| M1 EED beta=0.1 all | 27521 | 9.36 | 52.55 | 1.56 | 28.45 | +1.65 | 0.325 |
| M1 EED beta=0.1 succ | 27521 | 7.47 | 34.23 | 1.23 | 25.99 | -0.93 | 0.351 |
| M1 EED beta=0.3 succ | 27521 | 7.68 | 38.34 | 1.02 | 27.50 | -0.90 | 0.421 |
| M1 beta best, hop service only E[T] | 27521 | 6.93 | 30.01 | 1.13 | 23.27 | -4.64 | 0.392 |

## 3. MAC-part error by congestion level (largest TRUE queue length on the predicted route at generation; reported q may be stale)

| congestion bin | n | M0 MAE ms | M0 bias ms | M1 MAE ms | M1 bias ms | M1 under-est |
|---|---|---|---|---|---|---|
| q=0 | 12586 | 2.72 | -2.33 | 3.75 | +0.57 | 0.277 |
| q 1-2 | 1305 | 13.38 | -11.75 | 14.01 | -2.42 | 0.437 |
| q 3-6 | 212 | 47.31 | -46.36 | 40.87 | -13.66 | 0.693 |
| q>=7 | 156 | 184.54 | -184.44 | 148.24 | -21.23 | 0.635 |

## 4. AODV state classes (E): what the source can observe about route usability

| class (own route state at gen, own-entry-down flag f_D, reported relay-down flag f_RL) | n | P(miss) | P(lost) | mean pre-MAC wait of delivered (ms) |
|---|---|---|---|---|
| ('aodv', 0, 0) | 23338 | 0.327 | 0.327 | 4.5 |
| ('aodv', 0, 1) | 1187 | 0.721 | 0.719 | 52.6 |
| ('graph', 0, 0) | 345 | 0.884 | 0.884 | 0.0 |
| ('graph', 1, 0) | 1712 | 0.570 | 0.555 | 263.7 |
| ('graph', 1, 1) | 675 | 0.779 | 0.744 | 690.2 |
| all | 30240 | 0.378 | 0.376 | 24.0 |

## 5. Deadline-miss detection on FIT5 (in-sample; late OR lost counts as a miss)

| score | AUC | precision | recall | flagged share |
|---|---|---|---|---|
| M0 predicted delay > 2 s | 0.736 | nan | 0.000 | 0.000 |
| M1 predicted delay > 2 s | 0.716 | 0.750 | 0.000 | 0.000 |
| E class table P(miss) >= 0.5 | 0.595 | 0.679 | 0.258 | 0.144 |

## 6. Total end-to-end delay of delivered messages (includes pre-MAC wait)

| predictor | n | MAE ms | RMSE ms | median AE ms | p95 AE ms | bias ms | under-estimation freq |
|---|---|---|---|---|---|---|---|
| M0 original | 17014 | 35.57 | 212.86 | 0.31 | 100.61 | -34.60 | 0.426 |
| M1 beta 0.1 succ | 17014 | 34.93 | 208.88 | 2.28 | 85.44 | -25.89 | 0.293 |
| M1 + E class mean pre-MAC wait | 17014 | 40.12 | 186.27 | 6.04 | 216.61 | -1.89 | 0.130 |

## 7. Report period (D): staleness of reported queue length and cost

| scenario | period s | report airtime s/run | share of channel airtime used by reports | mean age of reported values at decision (s) | mean abs error of reported q vs true q (pkts) | M1 MAC-part MAE ms | M0 MAC-part MAE ms | n |
|---|---|---|---|---|---|---|---|---|
| base | 2 | 3.40 | 0.346 | 0.41 | 0.070 | 2.50 | 1.82 | 2143 |
| zone8 | 2 | 3.00 | 0.263 | 0.48 | 1.488 | 26.31 | 25.01 | 1657 |
