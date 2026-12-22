# docs/29 E1 feature correlation (post-hoc, descriptive; nothing re-simulated, no re-training; E1 unchanged)

FIT5 routed primary-only messages (seeds 5171-5176, period 2 s): n = 35125 (stored n_routed = 35125); miss rate 0.348.

## Pearson correlation between the eight raw features

| | F1 | F2 | F3 | F4 | F5 | F6 | F7 | F8 |
|---|---|---|---|---|---|---|---|---|
| F1 hops | +1.00 | +0.14 | +0.14 | +0.19 | +0.38 | +0.19 | +0.71 | +0.23 |
| F2 sum_q | +0.14 | +1.00 | +0.98 | +0.17 | +0.18 | +0.16 | +0.13 | +0.39 |
| F3 max_q | +0.14 | +0.98 | +1.00 | +0.17 | +0.18 | +0.16 | +0.13 | +0.40 |
| F4 f_D (source no UP entry) | +0.19 | +0.17 | +0.17 | +1.00 | +0.26 | +0.93 | +0.18 | +0.12 |
| F5 f_RL (relay flag) | +0.38 | +0.18 | +0.18 | +0.26 | +1.00 | +0.24 | +0.27 | +0.07 |
| F6 Psrc_graph (graph fallback) | +0.19 | +0.16 | +0.16 | +0.93 | +0.24 | +1.00 | +0.18 | +0.12 |
| F7 mean_report_age | +0.71 | +0.13 | +0.13 | +0.18 | +0.27 | +0.18 | +1.00 | +0.25 |
| F8 max_cbr | +0.23 | +0.39 | +0.40 | +0.12 | +0.07 | +0.12 | +0.25 | +1.00 |

## Univariate association with a deadline miss

| feature | corr with miss | mean when miss | mean when timely | frozen coefficient (standardised) |
|---|---|---|---|---|
| F1 hops | +0.419 | 2.777 | 1.795 | +0.857 |
| F2 sum_q | +0.132 | 1.810 | 0.529 | -0.072 |
| F3 max_q | +0.134 | 1.606 | 0.485 | +0.238 |
| F4 f_D (source no UP entry) | +0.148 | 0.149 | 0.060 | -0.521 |
| F5 f_RL (relay flag) | +0.197 | 0.153 | 0.041 | +0.044 |
| F6 Psrc_graph (graph fallback) | +0.182 | 0.180 | 0.064 | +0.694 |
| F7 mean_report_age | +0.316 | 0.604 | 0.317 | +0.080 |
| F8 max_cbr | +0.125 | 0.329 | 0.279 | -0.009 |

## Source flag (f_D) against graph fallback

| f_D | graph fallback | n | miss rate |
|---|---|---|---|
| 0 | 0 | 31460 | 0.318 |
| 0 | 1 | 472 | 0.809 |
| 1 | 0 | 0 | nan |
| 1 | 1 | 3193 | 0.571 |
