# 07 Results so far (calibration seeds 1-10 only; nothing here is a final result)

> **Superseded in part by `docs/11_results_round2.md` (control packets on the channel, queue information, replica timing, trigger misses, LT vs BR, no-route recovery, MAC sensitivity) and `docs/11_results_tables.md`. Sections below were written before those experiments.**

Status: exploratory. Design NOT frozen. No final seeds (1001-1030) used. Python only, no MATLAB migration.
All numbers below come from runs saved under `runs/` (CSV names given). 10 seeds, 120 s, 15 UAVs, collisions model [IMPL] unless stated.

## What was and was not done
- Colab: NOT executed. Colab showed "Sign in" in the built-in browser and credentials cannot be entered by me; my files cannot be uploaded to your Colab either. Everything ran in an equivalent Python 3.13 environment here. `FANET_Colab.ipynb` is rewritten but its `!python` loops are untested.
- Module 8: the latest implementation I could find is Module 7a (CSMA without collisions; Module 8 listed "todo" in CLAUDE.md). The collision / hidden-terminal model in `fanet/netsim.py` is NEW code written here, tagged [IMPL]. If you have a Module 8 with collisions, send it and I will compare against it.
- Seeds: calibration 1-10 only.

## Stress design finding (tie-break confound)
Replica copies were created at the same instant as their foreground message and the simulator ordered exact ties by job-creation order, so the foreground message sat behind all its own replicas. Added `cfg.tieBreak` = `bg_first` (legacy, default for T0), `fg_first`, `random` (fixed random key per message and copy type, identical for all strategies). Strategy suites use `random`. Legacy results are archived in `runs/legacy_tie_bg_first/`. T0 regression and 26 + 13 checks pass.

## Burstiness side experiment (primary-only foreground, 2 s deadline)
Files: `runs/burstiness_all_orderings_summary.csv`, `runs/burstiness_paired_uniform_minus_burst.csv`, `figures/burstiness_experiment.png`.
Spread-uniform minus burst, collision-free, paired over 10 seeds (95% CI):
| copies | fg behind copies | random key | fg first |
|---|---|---|---|
| 64 | +0.052 (0.019) | +0.028 (0.012) | 0.000 |
| 256 | +0.226 (0.031) | +0.125 (0.025) | +0.007 (0.008) |
| 512 | +0.761 (0.054) | +0.410 (0.060) | +0.049 (0.040) |
With collisions on and foreground first, spreading is worse than bursting at 256 copies (-0.061, CI 0.023, 0/10 seeds positive). Conclusion: the burst effect on the foreground depends mostly on its position among simultaneous copies; it is not a robust finding that burstiness itself causes the damage. What remains under every ordering is saturation at 512 copies.

## Six-strategy comparison (hello information, backlog delay model, 2 s deadline, `runs/strategy_main/`)
Timely delivery ratio, collisions on (collision-free is in `comparison_table.csv`):
| copies | primary_only | lifetime_rule | always_copy | better_single | no_shared_relays | spatial_sep |
|---|---|---|---|---|---|---|
| 0 (LIT-REF) | 0.925 | 0.925 | 0.926 | 0.926 | 0.926 | 0.926 |
| 16 | 0.877 | 0.882 | 0.907 | 0.882 | 0.880 | 0.879 |
| 64 | 0.859 | 0.874 | 0.905 | 0.874 | 0.874 | 0.874 |
| 256 | 0.787 | 0.846 | 0.872 | 0.846 | 0.838 | 0.839 |
Paired gain of the proposed rule over primary_only, collisions on: +0.015 (CI 0.009) at 64 copies and +0.059 (CI 0.019) at 256. always_copy gains more (+0.046, +0.085) but sends about 29 copies per run, 23-26 of them unnecessary; the proposed rule sends 1.1 and 4.7. At LIT-REF the six strategies are indistinguishable (risk trigger fires about 0.1 times per run).

## Deadline grid (`runs/strategy_deadline/`)
When the deadline is shorter than the queueing delay all six strategies are identical (nothing is feasible): at 256 copies identical up to 0.5 s; at 64 copies identical up to 0.1 s. Gains appear only in a window where the deadline is feasible but the primary is at risk (64 copies, 0.25 s: always_copy +0.105 vs proposed +0.008, i.e. the trigger misses most failures there).

## Information models (`runs/strategy_info/`), primary_only, 64 copies, 2 s
oracle 0.875, hello 0.859, rreq 0.831. rreq median delay 0.335 s vs 0.175 s oracle. Part of the rreq gap is a design artefact: replicas are injected at generation time while a rreq foreground message waits for route discovery and lands behind them. The 0.25 s rreq cell (TDR 0.008) is dominated by this and says nothing about the information model. OPEN: decide whether replicas should also wait for discovery.

## No-route policy (`runs/strategy_policy/comparison_table_full.csv`), primary_only, 2 s
Wait vs fail (both shortest primary): hello 0.925 to 0.946 (LIT-REF) and 0.859 to 0.880 (64 copies), no-route share 6.4% to 3.6%; rreq 0.951 to 0.977 and 0.831 to 0.857, 4.9% to 2.3%. feasible_first vs shortest: no visible difference.

## Delay model (`runs/strategy_delay/`)
With unloaded predicted hop delays the proposed rule is indistinguishable from primary_only (+0.002 at both 64 and 256 copies) because the risk trigger almost never fires; with the backlog model it gains +0.015 and +0.059. The rule's benefit therefore rests on queue-length knowledge at the source (idealised [IMPL]). The earlier hypothesis that missed failures come from backlog-snapshot underestimation is NOT confirmed by this experiment (it only shows the trigger needs backlog information).

## Equal budget (`runs/strategy_budget/`), 0.25 s deadline
Other strategies capped at the proposed rule's planned extra hops: at 64 copies proposed +0.008, no_shared_relays +0.008, spatial_sep +0.007, better_single +0.005, always_copy +0.002 (budget exhausted early). At 256 copies nothing is feasible at 0.25 s, all equal.

## theta_M grid (`runs/strategy_theta/`), 64 copies, 0.25 s
proposed rule +0.010 at theta 0 and 0.5, +0.008 at 1, +0.007 at 2, 0.000 at 5; always_copy +0.130, +0.115, +0.105, +0.082, +0.023 (copies 39.2, 32.4, 28.9, 21.7, 7.8).

## Honest overall reading
Replication helps mainly under congestion and mostly where the deadline is feasible. The proposed rule delivers a small, consistent gain at far lower cost than always-copy; always-copy delivers more timely messages at about 6x (256 copies) to 21x (64 copies) the extra data per message (extraData per message, collisions on: 1.51-1.53 vs 0.07 and 0.25). The six strategies are within a few points of each other everywhere. These are calibration-seed, exploratory results; seed-to-seed CIs on levels are wide (about +/-0.04), paired differences are much tighter.

## Open items
1. rreq discovery delay vs replica injection (design decision).
2. Idealised queue knowledge in the backlog delay model; hello/RREQ air time not injected.
3. Missed-failure recall of the risk trigger (0.06-0.52 depending on load) - cause unconfirmed.
4. Age-2 s discrepancy between Python per-hop rule and earlier MATLAB numbers (settle at MATLAB rung 3).
5. 802.11p slot and CW values not checked against the standard text; Predictive-Q-Dual read only through a fetch tool's account.
6. Freeze thresholds and grids, then 30 final seeds (1001-1030). MATLAB package only after validation and your go-ahead.
