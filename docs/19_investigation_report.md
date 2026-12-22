# docs/19 — Ablation: Per-Hop Survival vs whole-route lifetime as the backup feasibility condition

One question, one change. Everything else is identical in the three arms: risk trigger (per-hop test on the primary), deadline (2 s), candidate generation, backup ranking (largest A_M, earliest arrival tie-break, A_M >= θ_M = 1 s), local information model, one copy, all parameters. Only the feasibility test applied to the backup route differs. Design, definitions and reading rules were written before any run: `docs/19_design_predeclared.md`. Fresh pool DIAG3 = seeds 5071–5100 (one-shot); the final-evaluation seeds 1001–1030 were not touched. 30 seeds × 3 MAC-noise replicates × 3 workloads × 3 arms = 810 runs, all completed. Numbers come from `runs/ns3_19_abl` through `ns3env/analysis19.py` (`docs/19_abl_*.csv`).

## 1. Arms

| arm | backup feasibility condition |
|---|---|
| **PH** Per-Hop Survival (= the original LT; identical to `lifetime_rule`, checked message for message) | each link i must survive until the predicted end of its own transmission, i.e. L_i ≥ e_i = sum of predicted service times of hops 1..i; and T ≤ remaining deadline |
| **WR-T** whole-route lifetime, delivery-time reading | min over links L_i ≥ T (predicted delivery time); and T ≤ remaining deadline |
| **WR-D** whole-route lifetime, deadline reading | min over links L_i ≥ remaining deadline (2 s); and T ≤ remaining deadline |

"Whole-route lifetime" is the minimum of the predicted link lifetimes of a route. Both [Su, Lee and Gerla 2001](https://doi.org/10.1002/nem.386) and [Taleb et al. 2007](https://doi.org/10.1109/tvt.2007.906873) were read in full (added 2026-12-14, after the ablation was run): Su et al. define the route expiration time as the minimum of the link expiration times, because one broken link invalidates the route, choose the route with the largest value, and hand a flow off at the critical time T_c = RET − T_d (T_d = delay of the latest packet); Taleb et al. use the bottleneck (shortest-lived) link and accept a path only if that bottleneck lifetime is at least the time needed to transmit the requested data, and remark that the longest-lived path is not needed for short-lived applications. WR-T (minimum link lifetime ≥ predicted delivery time) is therefore the reading closest to these papers; WR-D (minimum link lifetime ≥ the whole remaining deadline) is our own stricter variant and is not taken from either paper. Neither paper uses a per-hop condition. [Lee, Su and Gerla 2001](https://doi.org/10.1023/a:1011478628358) was not read in full. The papers were read after the pre-declared design was written, so the design's rationale sentence (which said that the papers do not fix the duration) is superseded by this one; the arms and results are unchanged. PH is the weakest of the three conditions on a route's lifetime in the sense that it admits every route WR-T admits, and WR-T admits every route WR-D admits.

## 2. Results (30 paired seeds, mean of 3 replicates; test unit = seed)

### 2.1 WR-T is the same method as PH in this setting
In all 270 paired runs (3 workloads × 30 seeds × 3 replicates) WR-T made **exactly the same copy and backup decisions** as PH (0 different decisions out of 712,800 messages) and therefore identical on-time, copies, overhead and outcomes (difference 0.0000 everywhere). This is not an inference from a non-significant test; it follows from the structure of the method: LT only accepts a backup with A_M ≥ θ_M = 1 s, so its minimum link lifetime is ≥ 1 s, while the predicted delivery time of chosen backups was at most 0.03, 0.13 and 0.30 s (mf24, mf96, mf144). The whole-route condition L ≥ T can therefore never reject a candidate that survives the mobility-advantage gate. Per-Hop Survival cannot be separated from the delivery-time reading of whole-route lifetime in this method.

### 2.2 WR-D (route must live for the whole deadline) differs and does worse or no better
| | mf24 | mf96 | mf144 |
|---|---|---|---|
| on-time PH / WR-D | 0.7680 / 0.7488 | 0.6723 / 0.6577 | 0.5843 / 0.5878 |
| **WR-D − PH, on-time** [95 % paired-bootstrap CI] | **−0.0192 [−0.0315, −0.0093]** | **−0.0146 [−0.0285, −0.0017]** | +0.0035 [−0.0071, +0.0149] |
| permutation p, Holm over 6 tests | 0.0002, **0.0012** | 0.047, 0.24 | 0.54, 1.0 |
| seeds better / worse | 4 / 25 | 14 / 16 | 18 / 12 |
| copies per message PH / WR-D | 0.0392 / 0.0348 | 0.0545 / 0.0449 | 0.0637 / 0.0520 |
| messages with a different decision (upper bound) | 1.5 % | 3.2 % | 4.4 % |

By the reading rule fixed in advance, PH is better than a whole-route reading with Holm p < 0.05 and a CI excluding zero **only for WR-D on mf24**. On mf96 the difference is nominally significant but not after Holm; on mf144 the CI (−0.007 to +0.015) does not exclude effects of either sign, and its non-significance is not read as equivalence.

Effects on the other quantities (WR-D − PH, per message, paired, unadjusted; `docs/19_abl_other_metrics.csv`):

| | mf24 | mf96 | mf144 |
|---|---|---|---|
| copies | −0.0045 [−0.0077, −0.0017] | −0.0096 [−0.0146, −0.0049] | −0.0117 [−0.0180, −0.0058] |
| unnecessary copies (primary arrived in time anyway) | −0.0011 [−0.0019, −0.0005] | −0.0010 [−0.0015, −0.0005] | −0.0010 [−0.0016, −0.0005] |
| backup failures (copy sent, copy missed the deadline) | −0.0001 [−0.0003, +0.0001] | −0.0008 [−0.0013, −0.0004] | −0.0006 [−0.0017, +0.0006] |
| rescues (copy on time, primary not) | −0.0033 [−0.0066, −0.0004] | −0.0079 [−0.0125, −0.0033] | −0.0101 [−0.0158, −0.0048] |

Per copy (PH / WR-D): backup failures 0.018 / 0.018 (mf24), 0.050 / 0.039 (mf96), 0.104 / 0.104 (mf144); unnecessary copies 0.20 / 0.19, 0.15 / 0.15, 0.11 / 0.09; rescues 0.78 / 0.80, 0.81 / 0.82, 0.80 / 0.81. All "rescue" figures are observed outcomes of the copy and of the primary of the same message in the same run; none assumes what would have happened without the copy.

**What the observed outcomes say about the rejected routes.** Among PH's own copies, 15.5 %, 16.3 % and 16.4 % (mf24/96/144) used a backup whose predicted lifetime was below 2 s, i.e. routes WR-D would have rejected. Those backups arrived within the deadline almost as often as the others (0.980 / 0.942 / 0.886 versus 0.982 / 0.964 / 0.910) and rescued 0.820 / 0.875 / 0.837 versus 0.863 / 0.891 / 0.860 of their messages. So the stricter condition removes copies that mostly work, and the share of failed backups per copy does not improve (table above).

### 2.3 What I can and cannot attribute
* The direct, mechanistic effect of WR-D is fewer copies and **fewer rescues** (−0.003 to −0.010 per message, significant unadjusted in all three workloads) with no reduction in backup failures per copy.
* On mf24 the total on-time loss (−0.019) is larger than the lost rescues (−0.003): the rest (−0.016) appears in the primary-path on-time of messages after the arms diverge. I could not trace it to a mechanism. It is not explained by the copy count (WR-D sends fewer copies, which would normally help the primary), it has the opposite sign on mf144 (+0.014), and after a single different decision the arms drift apart in channel dynamics. Treat the size of the mf24 on-time gap as uncertain; the sign of the rescue effect is the better-supported statement.

## 3. Conclusion on the hypothesis (reported as found)
* Per-Hop Survival **is not distinguishable from the delivery-time whole-route condition**, by construction, because the θ_M = 1 s mobility-advantage gate (A_M ≥ 1 s) already guarantees routes that live much longer than a message takes to arrive. In the full method the gate, not the per-hop test, does that work.
* Per-Hop Survival is **better than a more conservative whole-route condition (route must live for the whole deadline)**: that condition rejects 15–16 % of the backups LT sends, which work almost as well as the rest, loses rescues in all three workloads, and has lower on-time on mf24 (Holm-supported) and mf96 (not Holm-supported) and no clear difference on mf144.
* So the evidence supports the claim "per-hop checking avoids over-conservative whole-route checking", and does **not** support "per-hop checking improves on the least conservative whole-route check". The contribution of the method rests mainly on Selective Second-Copy (LT beats primary-only on every workload in the docs/18 data: `docs/18_lt_vs_primary_only.csv`) and on the mobility-diversity gate.

## 4. Limits
30 seeds; local information only; three multi-flow workloads; one AODV-based simulator; predicted link lifetimes use the constant-velocity model of the method; "whole-route lifetime" has two readings here and a third (a safety multiple of T) was not tested; the mf24 primary-path component is unexplained; the cited route-lifetime papers were not read in full, so the statement that they define route lifetime as the minimum link lifetime is from my knowledge of that line of work, not from checked text.

## 5. Files and reproduction
`docs/19_design_predeclared.md`, `docs/19_abl_means.csv`, `docs/19_abl_contrasts.csv`, `docs/19_abl_other_metrics.csv`, `docs/19_abl_decisions.csv`. Run: `bash ns3env/run_abl19.sh` (about 1 hour on 2 cores) then `python3 ns3env/analysis19.py`; notebook section 9. The raw run file (about 1 GB) is not in the package.
