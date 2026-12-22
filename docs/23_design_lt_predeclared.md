# docs/23 — pre-declared design: integration of the validated predictor component into LT (TEST8; written BEFORE any TEST8 run)

Eligibility (rule declared in docs/23_design_predeclared.md §4): a component is integrated only if "supported" in ≥ 3 of 6 scenarios and not significantly worse in any. Result of TEST7 (docs/23_test7_results.md):
* EWMA service time / smoothed queue / channel term (P1, P2, P3): **not supported** (MAE significantly worse in 4 of 6 scenarios; only the bias/under-estimation endpoints improved) → NOT integrated. Report period 1 s / 0.5 s: not supported → not integrated.
* E1 (logistic miss-probability from observable AODV state, route length, queues, report age): AUC higher than the original delay score in **6 of 6** scenarios (Holm p ≤ 0.0006) → eligible.

Note on code: `strat23.py` was extended after TEST7 by a flag-gated branch for the new strategies `lt23:*` (default paths unchanged; TEST7 hashes in docs/23_freeze_manifest.json remain those of the TEST7 run; the TEST8 manifest is docs/23_freeze_manifest_lt.json).

## Strategies (all keep the LT machinery: Per-Hop Survival feasibility, deadline feasibility, mobility diversity θ_M = 1.0 s, largest A_M, ONE extra copy)
| id | rule |
|---|---|
| PO | primary_only |
| LT | `lifetime_rule` (frozen original) |
| LT+E1 | LT, plus: also send the (feasible, A_M ≥ θ_M) backup when E1 P(miss) ≥ τ = 0.5 although the primary is not flagged by the lifetime risk test. τ = 0.5 [CAL-FIT5]: lowest τ in {0.4,0.5,0.6,0.7} with ≤ 0.12 extra copies per message on FIT5 (docs/22 budget rule). |
| RND | copy-budget-matched random control: same machinery, extra backup sent with probability p instead of E1; p = extra E1 copies / eligible messages on FIT5: base 0.2122, zone8 0.2580 (docs/23_cal23.json) [CAL-FIT5] |
| AC | always_copy |
| BS | better_single |
Why only a trigger: LT's per-hop survival test compares link lifetimes (seconds) with cumulative hop delays (milliseconds); the sensitivity analysis on development seeds (docs/23_lt_sensitivity.md) shows that replacing the hop delays with the EWMA service-time version changes 0.1–0.9% of LT copy decisions and that Per-Hop Survival and Whole-Route-T never disagree at the measured delays. The improved MAC-delay predictor is therefore not integrated into the feasibility test.

## Experiment
TEST8 seeds 5211–5230 (never used), 30-s mf24 workload, info mode (period 2 s), scenarios `mf24 base` (normal) and `mf24 zone8` (localized congestion). General congestion (mf96) is NOT part of TEST8 (time).
Primary family (Holm over 2 scenarios × 2 contrasts): (a) timely-share(LT+E1) − timely-share(LT); (b) timely-share(LT+E1) − timely-share(RND). Secondary family (Holm): LT+E1 − PO, LT − PO, LT+E1 − AC, LT+E1 − BS. Cost reported: copies per message and copy airtime. Unit = seed, sign-flip permutation (20,000), bootstrap CI (10,000). "Supported" = Holm p < 0.05, CI excludes 0, direction better. Results are reported exactly as obtained whichever strategy wins; nothing is retuned after TEST8.
