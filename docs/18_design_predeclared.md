# docs/18 — Pre-declared design (written BEFORE any TEST2 seed was run)

Scope (fixed by the supervisor/user message of 2026-12-14 11:04): keep **Deadline Feasibility**, **Mobility Diversity** and **one backup copy** unchanged; improve only LT's **risk trigger** with locally observable AODV routing state; examine the **theta_M = 1 s** mobility-advantage threshold; test the two separately; compare with original LT at comparable actual overhead on fresh seeds; paired significance; realistic (local) information; closest literature. No new research direction.

## 1. Seed pools
| Pool | Seeds | Use |
|---|---|---|
| FIT2 | 5031–5040 | look at feature values, calibrate trigger thresholds, calibrate the random-control probability |
| TEST2 | 5041–5070 (30 seeds) | evaluated once; no parameter is changed after the first TEST2 run |
Seeds 1–10, 9001+, 1001–1030 and 5001–5030 are not used (code refuses them).

## 2. Information model
All runs use `info=local` (docs/17): positions/velocities/queues of other UAVs come from flooded 2 s reports (3 m noise, report airtime counted). The new AODV features come from **the source UAV's own routing table and its own received control packets only**; no other node's table is read.

## 3. Features (source UAV, read at generation time; [IMPL] definitions)
* **D** discovery/no-route: own entry for the gateway is not UP (absent, DOWN or IN_SEARCH).
* **E** route-error evidence: an RERR naming the gateway was received within w s, or the own entry left UP within w s (polled every 0.25 s).
* **Y** young route: own entry (next hop, hop count or state) changed less than tau s ago.
* **O** stale route: remaining lifetime of the own entry < tau s.
Candidate grids [CAL]: E: w ∈ {1, 2, 4} s; Y: tau ∈ {0.5, 1, 2, 4} s; O: tau ∈ {0.5, 1, 2} s; D has no parameter.

## 4. Variants (all: original choose() with the same feasibility, hop-survival and largest-A_M mobility diversity; one copy)
| name | theta_M | trigger | purpose |
|---|---|---|---|
| `lifetime_rule` / `lt2:th1:none` | 1.0 | original risk flag | baseline (identity checked) |
| `lt2:th0.5:none` | 0.5 | original | dose point for the threshold |
| `lt2:th0:none` | 0 (A_M ≥ 0) | original | **threshold only** |
| `lt2:th1:T` | 1.0 | original OR calibrated AODV-state flags | **trigger only** |
| `lt2:th0:T` | 0 | original OR flags | **both** |
| `lt2:th1:D`, `:E`, `:Y`, `:O` | 1.0 | original OR one kept flag | which feature contributes |
| `lt2:th1:R1`, `lt2:th0:R2` | 1.0 / 0 | original OR random flag, probability matched on FIT2 to the extra copies of `th1:T` / `th0:T` | **same replication overhead, no information** |
| `primary_only`, `always_copy` | | | references |
Workloads: `mf24` (normal load), `mf96`, `mf144` (self-induced congestion), and `single` (the original one-stream setting, secondary). 30 seeds each, paired by seed (same mobility, traffic and MAC randomness stream).

## 5. Calibration rule (FIT2 only; applied before TEST2)
Data: `lt2:th1:all` and `lt2:th0:all` runs (every message with a feasible backup is copied), `primary_only` and `lifetime_rule` runs, workloads mf24/mf96/mf144 pooled.
For each feature and each grid value consider the messages that (i) have a feasible backup at the given theta, (ii) are **not** flagged by the original LT risk, (iii) are flagged by the feature. Marginal precision = share of these messages whose primary missed the deadline and whose copy arrived on time (a rescue). **Keep a feature at the value that maximises the number of rescues subject to marginal precision ≥ 0.5 and at least 100 flagged messages; drop the feature if no grid value qualifies.** The kept features together form `T`. The random-control probability p is set so that the expected extra copies per message equal those of the matching variant measured on FIT2.
If no feature is kept, `T` equals the original trigger and the trigger component is reported as "no usable information in these features".

## 6. Metrics and overhead
Per run: on-time delivery (2 s) of all messages; primary-path on-time; copies/message; copy hops/message; PHY transmissions including retransmissions and ACK/RTS/CTS; airtime per class (primary, AODV, ARP, MAC control, copy, reports) per message. Extra overhead of a variant versus LT = paired difference of these quantities. Efficiency = Δ on-time per Δ copy (descriptive).

## 7. Pre-declared tests (per workload; unit = seed; 30 paired differences)
* Primary contrasts on on-time: **C1** trigger-only vs LT, **C2** threshold-only (th0) vs LT, **C3** both vs LT. Three workloads (mf24, mf96, mf144) → 9 tests, **Holm-adjusted** two-sided p over this family; `single` and the th0.5 point are secondary and unadjusted (labelled).
* Information-content contrasts: **C4** `th1:T` vs `th1:R1`, **C5** `th0:T` vs `th0:R2` (same overhead, with vs without information), Holm over 6 tests.
* Interaction: (both − LT) − (trigger − LT) − (threshold − LT), per seed.
* Test statistic: mean of the 30 per-seed paired differences; p from a two-sided paired sign-flip permutation test (20 000 random sign patterns, seeded); 95% CI from the paired bootstrap of the 30 differences (10 000 resamples); paired t-test and Wilcoxon signed-rank reported as robustness checks. Overlap of marginal confidence intervals is not used.
* Effect is called "supported" only if Holm-adjusted p < 0.05 **and** the paired difference in on-time is positive **and** the control contrast (C4/C5) is also positive at unadjusted p < 0.05; otherwise reported as not supported.
* Cost reported with every contrast: paired Δ copies/message, Δ transmissions/message, Δ airtime/message, Δ primary on-time.

## 8. What would count as failure
No kept feature, or a trigger that does not beat its matched-random control, or a threshold change whose gain disappears when the copy count is matched. All three outcomes are reported as found.

## 5b. Amendment A1 (made after the FIT2 calibration, BEFORE any TEST2 seed was run)
Result of the calibration rule as first declared (marginal precision ≥ 0.5): **no feature qualifies** (best: D with 0.412). The base rescue rate of a randomly added copy among LT-unflagged candidate messages is 0.295, so 0.5 was an arbitrary bar that no added copy could meet at this load. Amendment: a feature is kept if its marginal rescue rate is **≥ 1.25 × the base rate of a random added copy** (n ≥ 100), i.e. it must carry information beyond "copy more messages". Result on FIT2 (docs/18_fit2_calibration.csv): **D is kept (lift 1.40)**; E (lift 1.02–1.06), Y (1.11 at most) and O (fires on 0.03% of messages) are not. Consequences, fixed now:
* `T` = D (no-usable-route flag). `th1:D` is therefore identical to `th1:T` and is not run separately.
* E and Y are still run as single-feature information tests (`lt2:th1:E` with w = 1 s, `lt2:th1:Y` with tau = 0.5 s, the highest-precision grid values on FIT2) so that "route errors" and "route age" are investigated rather than assumed useless. O is not run (it fires on 7 of 29 535 candidate messages at tau = 1 s on FIT2; remaining lifetime is refreshed by AODV on every use).
* Random-control probabilities (share of LT-unflagged candidate messages the added flag fires on) are taken from FIT2 per workload: th1:T → mf24 0.0832, mf96 0.1742, mf144 0.2639, single 0.4982; th0:T → 0.1251, 0.2698, 0.2712, 0.5395 (`models18/lt2_cal.json`).
* Test statistics, family of tests and Holm correction in section 7 are unchanged. This amendment is the only change to the calibration; nothing in sections 4 and 7 was altered after seeing any TEST2 result.

## 5c. Amendments A2 and A3 (made while the TEST2 main run was in progress; both are applied to every workload regardless of outcome)
* **A3 (control over-matched, found from copy counts, not outcomes).** The first random controls (`R1`, `R2`) used probabilities estimated from the all-copy runs on FIT2. Under the all-copy load the no-route flag D fires much more often than under the LT-level load, so on TEST2 `R1` made 0.114 copies/msg at mf96 against 0.067 for `th1:T` (about 2.4x too many extra copies). Corrected controls `R1b`, `R2b`: probability = (extra copies per message of the T variant measured in its OWN FIT2 runs, `lt2:th1:T` and `lt2:th0:T` on seeds 5031-5040) / (rate of LT-unflagged candidate messages from the FIT2 all-copy run, a topological quantity that depends little on load). The v1 controls stay in the results and are reported as over-matched.
* **A2 (more replicates for power).** Per-seed paired differences are noisy (standard error about 0.02 at mf96), so the main contrasts are repeated on MAC-noise replicates 1 and 2 of the same seeds (`primary_only`, `lifetime_rule`, `lt2:th0:none`, `lt2:th1:T`, `lt2:th0:T` and, from A3, `R1b`, `R2b`) for mf24, mf96, mf144. The test unit stays the seed (mean over its replicates), so n = 30 paired differences; replicates only reduce within-seed noise. They are analysed in the same way as the main run; nothing else is changed.
