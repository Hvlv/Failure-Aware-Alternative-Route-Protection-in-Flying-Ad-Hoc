CAVEAT: All numbers are measured inside always_copy runs (every available copy is sent), so channel load is that of always_copy; a selective policy loads the channel less. Offline replay, feasibility screen only. 

### PoC1. Failure correlation between the primary and the copy (messages that had a candidate backup; on time = <=2 s)

| load | msgs with copy | P(primary late) | P(copy late) | P(both late) | independence P(both late) | joint/indep | P(copy ok &#124; primary late) | P(copy ok &#124; primary ok) | gap [95% CI] | rescued share of msgs |
|---|---|---|---|---|---|---|---|---|---|---|
| r=0 | 1491 (0.49 of all) | 0.299 | 0.000 | 0.000 | 0.000 | nan | 1.000 | 1.000 | +0.000 [+0.000,+0.000] | 0.146 |
| r=16 | 598 (0.49 of all) | 0.247 | 0.002 | 0.000 | 0.000 | 0.00 | 1.000 | 0.998 | +0.002 [+0.000,+0.007] | 0.121 |
| r=64 | 598 (0.49 of all) | 0.294 | 0.211 | 0.099 | 0.062 | 1.59 | 0.665 | 0.841 | -0.176 [-0.240,-0.103] | 0.096 |
| r=128 | 589 (0.48 of all) | 0.645 | 0.718 | 0.448 | 0.463 | 0.97 | 0.305 | 0.239 | +0.066 [-0.019,+0.161] | 0.095 |
| r=256 | 579 (0.47 of all) | 0.411 | 0.098 | 0.076 | 0.040 | 1.88 | 0.815 | 0.962 | -0.147 [-0.204,-0.095] | 0.159 |

### PoC1c. Externality: does sending copies hurt the PRIMARY packets (on time <=2 s, primary path only), paired by (seed, rep), seeds 1-10

| load | primary_only primary on time | always_copy primary on time | change [95% CI] | lifetime_rule primary on time | change [95% CI] | always_copy copies/run | MAC queue-expiry drops/run (raw copies, always_copy) |
|---|---|---|---|---|---|---|---|
| r=0 | 0.685 | 0.689 | +0.004 [-0.016,+0.023] | 0.682 | -0.003 [-0.013,+0.007] | 29.8 | 0 |
| r=16 | 0.732 | 0.713 | -0.019 [-0.057,+0.018] | 0.722 | -0.010 [-0.036,+0.025] | 29.9 | 1 |
| r=64 | 0.652 | 0.647 | -0.005 [-0.034,+0.025] | 0.657 | +0.005 [-0.020,+0.030] | 29.9 | 478 |
| r=128 | 0.393 | 0.380 | -0.014 [-0.037,+0.007] | 0.391 | -0.002 [-0.021,+0.017] | 29.4 | 3481 |
| r=256 | 0.555 | 0.548 | -0.007 [-0.034,+0.019] | 0.530 | -0.025 [-0.047,-0.007] | 28.9 | 2609 |

### PoC1b. Does the copy rescue depend on route state of the primary? (P(copy ok | primary late) by primary route source)

| load | AODV route: n, P(copy ok given late) | graph-only: n, P | 
|---|---|---|
| r=0 | 225, 1.000 | 221, 1.000 |
| r=16 | 84, 1.000 | 64, 1.000 |
| r=64 | 101, 0.673 | 75, 0.653 |
| r=128 | 291, 0.347 | 89, 0.169 |
| r=256 | 66, 0.879 | 172, 0.791 |

### PoC2. Offline admission frontier at matched copy budget (2-fold across seeds: fit on seeds 1-5, test on 6-10, and reverse)

Budget = number of copies LT's own trigger flag would admit among the same candidate messages (so all policies spend the same copies).
| load | cand msgs | LT flag: copies/run, rescued/run | random | p_f only | p_f*q_b | direct P(rescued) | oracle | AUC p_f | AUC q_b (late msgs) | AUC rescued |
|---|---|---|---|---|---|---|---|---|---|---|
| r=0 | 1491 | 3.7, 3.64 | 1.10 | 2.70 [2.32,3.16] | 2.70 [2.26,3.18] | 3.06 [2.63,3.62] | 3.68 | 0.80 | nan | 0.81 |
| r=16 | 598 | 3.5, 3.50 | 0.87 | 2.75 [2.12,3.30] | 2.75 [2.17,3.38] | 2.85 [2.20,3.53] | 3.50 | 0.81 | nan | 0.79 |
| r=64 | 598 | 4.2, 2.10 | 0.81 | 1.60 [0.95,2.05] | 1.15 [0.65,1.60] | 1.65 [1.10,2.25] | 4.15 | 0.75 | 0.63 | 0.60 |
| r=128 | 589 | 5.2, 0.80 | 1.03 | 1.05 [0.72,1.45] | 1.50 [0.75,2.15] | 1.25 [0.87,2.23] | 5.25 | 0.81 | 0.64 | 0.72 |
| r=256 | 579 | 1.9, 1.80 | 0.64 | 1.15 [0.82,1.53] | 1.00 [0.45,1.45] | 1.25 [0.82,1.68] | 1.90 | 0.79 | 0.67 | 0.73 |

### PoC2b. Extend LT instead of replacing it: LT flag first, then fill the remaining budget by score (offline, rescued messages per run)

| load | budget copies/run | random | score only (direct) | LT flag + random fill | LT flag + score fill | oracle |
|---|---|---|---|---|---|---|
| r=0 | 6 | 1.79 | 4.48 | 4.14 | 4.70 | 6.00 |
| r=0 | 9 | 2.69 | 5.70 | 4.70 | 5.70 | 8.92 |
| r=0 | 15 | 4.49 | 7.08 | 5.98 | 7.08 | 8.92 |
| r=16 | 6 | 1.48 | 4.25 | 3.90 | 4.25 | 6.00 |
| r=16 | 9 | 2.23 | 4.95 | 4.35 | 4.95 | 7.40 |
| r=16 | 15 | 3.71 | 5.80 | 4.90 | 5.80 | 7.40 |
| r=64 | 6 | 1.17 | 2.20 | 2.35 | 2.35 | 5.85 |
| r=64 | 9 | 1.76 | 2.65 | 2.75 | 2.65 | 5.85 |
| r=64 | 15 | 2.93 | 3.70 | 4.10 | 3.80 | 5.85 |
| r=128 | 6 | 1.18 | 1.60 | 0.90 | 1.00 | 5.80 |
| r=128 | 9 | 1.77 | 2.95 | 1.70 | 1.60 | 5.80 |
| r=128 | 15 | 2.95 | 5.00 | 2.70 | 4.35 | 5.80 |
| r=256 | 6 | 2.01 | 3.40 | 3.00 | 3.95 | 6.00 |
| r=256 | 9 | 3.02 | 4.70 | 3.80 | 5.20 | 9.00 |
| r=256 | 15 | 5.03 | 7.65 | 5.35 | 7.70 | 9.70 |

(rescued/run = messages per run whose primary was late but whose copy arrived on time; 61 msgs/run.)

CAVEAT: All numbers are measured inside always_copy runs (every available copy is sent), so channel load is that of always_copy; a selective policy loads the channel less. Offline replay, feasibility screen only.
