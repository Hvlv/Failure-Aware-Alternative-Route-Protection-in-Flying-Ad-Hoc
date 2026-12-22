# docs/27 BS+E1 vs LT+E1: post-hoc message-level decomposition (descriptive)

Written after the pre-declared result was known; messages aligned by (scenario, seed, message id); category = what BS+E1 did. Contribution = share x (LT+E1 timely - BS+E1 timely), points of timely delivery; equal scenario weights.

| category (decided by BS+E1) | share of messages | timely LT+E1 | timely BS+E1 | contribution (points) |
|---|---|---|---|---|
| LT-flag replaced | 0.055 | 0.780 | 0.937 | -0.88 |
| E1-extra replaced | 0.082 | 0.725 | 0.897 | -1.46 |
| not replaced | 0.863 | 0.712 | 0.699 | +1.17 |
| total | 1.000 | | | -1.17 |

## Contribution by scenario (points)

| scenario | LT-flag replaced | E1-extra replaced | not replaced | total |
|---|---|---|---|---|
| mf24 base | -0.47 | -0.76 | +1.44 | +0.21 |
| mf24 zone8 | -1.10 | -2.14 | +1.36 | -1.88 |
| mf24 hm | -0.98 | -0.87 | +1.92 | +0.08 |
| mf24 hl1 | -0.22 | -0.61 | +0.28 | -0.55 |
| mf24 nohello | -0.85 | -1.04 | +0.40 | -1.49 |
| mf96 base | -1.00 | -1.97 | +1.12 | -1.86 |
| mf144 base | -1.57 | -2.82 | +1.71 | -2.68 |

## Same comparison with the category defined by what LT+E1 did (second view)

| category (decided by LT+E1) | share | timely LT+E1 | timely BS+E1 | contribution (points) |
|---|---|---|---|---|
| LT-flag copy | 0.046 | 0.908 | 0.788 | +0.56 |
| E1-extra copy | 0.082 | 0.894 | 0.752 | +1.15 |
| no copy | 0.872 | 0.690 | 0.724 | -2.88 |

Reading limit: after the first message the two strategies have different queues, routes and AODV state, so the same message id is not in the same situation in both runs, and a category defined by one strategy's action selects different messages in the other run. Each strategy looks better on the messages it acted on (selection by divergence). The decomposition therefore cannot attribute the pooled difference to a mechanism; it is kept only for completeness. What can be said from the pre-declared analysis is the pooled and per-scenario difference, and from the cost table that BS+E1 used less accounted airtime.
