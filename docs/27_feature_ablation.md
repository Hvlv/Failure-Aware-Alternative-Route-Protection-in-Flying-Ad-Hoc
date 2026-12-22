# docs/27 Offline feature-subset comparison (post-hoc, descriptive; nothing re-simulated; E1 unchanged)

Training: FIT5 primary_only runs, 35125 routed messages (stored cal23 n_routed = 35125), seeds [np.int64(5171), np.int64(5172), np.int64(5173), np.int64(5174), np.int64(5175), np.int64(5176)]. Evaluation: TEST7 primary_only runs, 122873 routed messages, 20 seeds (5181-5200), miss rate 0.259.
Check: refitting all 8 features on this training table reproduces the frozen E1 coefficients (max |difference| = 0.00e+00).

Feature groups (pred23.FEAT_NAMES indices): hop = hops; routing = f_D (no UP AODV entry at source), f_RL (reported relay AODV flag), Psrc_graph; queue = sum_q_reported, max_q_reported; channel+age = mean_report_age, max_cbr.

## Pooled TEST7 (all conditions)

| model | features | AUC | Brier skill | precision @0.5 | recall @0.5 | share flagged @0.5 | AUC full - model, seed-paired [95% bootstrap CI] |
|---|---|---|---|---|---|---|---|
| Hop only | 1 | 0.728 | 0.140 | 0.516 | 0.564 | 0.283 | +0.037 [+0.028, +0.046] |
| Routing only | 3 | 0.612 | 0.046 | 0.608 | 0.199 | 0.085 | +0.146 [+0.125, +0.168] |
| Queue only | 2 | 0.548 | -0.019 | 0.580 | 0.050 | 0.022 | +0.209 [+0.184, +0.234] |
| Hop + routing | 4 | 0.750 | 0.175 | 0.643 | 0.364 | 0.147 | +0.014 [+0.008, +0.019] |
| Hop + routing + queue | 6 | 0.753 | 0.179 | 0.632 | 0.387 | 0.159 | +0.009 [+0.004, +0.013] |
| Full E1 (8 features) | 8 | 0.762 | 0.179 | 0.631 | 0.388 | 0.160 | +0.000 [+0.000, +0.000] |

## AUC by condition (TEST7)

| condition | n | miss rate | Hop only | Routing only | Queue only | Hop + routing | Hop + routing + queue | Full E1 (8 features) |
|---|---|---|---|---|---|---|---|---|
| mf24:base | 13660 | 0.198 | 0.666 | 0.583 | 0.501 | 0.682 | 0.682 | 0.696 |
| mf24:hl1 | 13650 | 0.184 | 0.678 | 0.620 | 0.517 | 0.699 | 0.700 | 0.708 |
| mf24:hm | 13787 | 0.233 | 0.723 | 0.589 | 0.517 | 0.735 | 0.737 | 0.751 |
| mf24:nohello | 13677 | 0.188 | 0.618 | 0.596 | 0.526 | 0.645 | 0.647 | 0.659 |
| mf24:zone8 | 13619 | 0.426 | 0.757 | 0.667 | 0.605 | 0.784 | 0.785 | 0.793 |
| mf96:base | 54480 | 0.277 | 0.771 | 0.603 | 0.524 | 0.792 | 0.788 | 0.806 |

Reading: AUC ranks messages by risk; it does not show that a model selects the same messages inside the closed loop, where a trigger changes load, queues and routing. No alternative model was run in the network, and E1 is not replaced by any of these results.
