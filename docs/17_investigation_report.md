# docs/17 — Investigation phase: why LT does not outperform, and what the eight items showed

Status: **diagnostic. No research contribution is finalised.** LT (`lifetime_rule`) stays the baseline. Python only; no MATLAB.
Every number below comes from a run in `runs/ns3_17_*` or from a labelled hand calculation. CSVs are in `docs/17_*.csv`.

## 0. Seed pools and ground rules
| Pool | Seeds | Use in this phase |
|---|---|---|
| calibration | 1–10 | untouched |
| regression | 9001+ | untouched |
| final evaluation | 1001–1030 | untouched (code refuses them) |
| **DIAG-FIT** | 5001–5010 | fitting the admission models, failure-cause diagnosis, path comparison, offline replays |
| **DIAG-TEST** | 5011–5030 | one-shot evaluation of B1 (paced fix), B2 (matched budgets, local info, calibration), B3 (report period) |

Regression after all C++/Python changes: `selftest.py` ALL PASS; `tests/` 13/9/26 checks, 0 failed; `lifetime_rule` and `primary_only` on seed 7 rep 2 are message-for-message identical to the stored `ns3_normal` runs. The `fanet/` decision code is unchanged.

---
## A. Why LT does not outperform (the question of this turn)
**Research question.** Compare the paths LT chooses with the paths the other strategies choose, and find why each succeeds or fails.
**Setup.** DIAG-FIT seeds, all six strategies on `single`, `mf24`, `mf96` (oracle information, per-hop tracing), plus `primary_only`/`always_copy` on `mf144`. Failure causes from `ns3env/causes.py`. Scripts: `analysis_lt.py`, `analysis_paths.py`, `analysis_lt_margin.py`. CSVs: `17_lt_l1..l5`, `17_paths_p1..p5`, `17_lt_margin_replay`.
**Parameters.** All strategies use the same `fanet` decision code and the same risk trigger (`risk = not P_eval.ok`, no guard margin, [IMPL]); theta_M = 1 s [CAL, pilot, swept, not frozen]; 2 s deadline; 15 UAVs, 802.11b 2 Mbps, TX power 39 dBm [CAL].

### A1. Path choice is not the problem (verified)
* On messages that LT and another strategy both copied, outcomes are nearly the same (P4): `mf96` LT-only on time 62 vs no_shared_relays-only 50; 40 vs 44 for spatial_sep; `mf24` 0 vs 0 and 1 vs 0. In 70–86% of the common messages the two strategies even chose backups with the same hop count and sharing.
* Backup quality: the copies LT sends arrive on time in 99.5% (mf24) and 94.6% (mf96) of cases (P2). Failed copies are caused by interference/queue expiry of the copy itself, not by shared relays or mobility (P3).
* Sharing relays with the primary costs LT little: copy on time 0.997 vs 0.985 (mf24), 0.953 vs 0.915 (mf96) for 0 vs ≥1 shared relay (P5; ≈20% of LT copies share ≥1 relay; no CI computed, descriptive).
* Gain over `primary_only` (seed-paired, 10 seeds, P1): LT +0.039 / +0.112 / +0.085 (single / mf24 / mf96); no_shared_relays +0.053 / +0.142 / +0.080; spatial_sep +0.054 / +0.135 / +0.088; better_single +0.056 / +0.162 / +0.088; always_copy +0.113 / +0.168 / +0.073. **All confidence intervals overlap**; with 10 seeds no strategy is separable from LT on these workloads. Copies per message: LT 0.056 / 0.137 / 0.080, always_copy 0.45 / 0.51 / 0.50.

### A2. The real gap: LT flags too few of the failing messages (verified)
* LT's flag is extremely precise (P(primary fails | flagged) = 0.986–1.000) but has low recall: it flags **27% (single), 54% (mf24), 33% (mf96), 33% (mf144)** of the primary failures (L1).
* By cause of the primary failure (L2, recall of the flag): mobility 0.78–0.84 (mf24–mf144); no route 0.31–0.45; **AODV routing failure at a relay 0.01–0.04**; congestion 0.17–0.19 (mf96/mf144); interference 0.00–0.05. LT sees what its kinematic lifetime model can see (link breaks) and nothing of AODV route state.
* Share of the oracle rescue gain that LT's flag captures (L5, from the always_copy runs): 47% single, 69% mf24, 52% mf96, 38% mf144. The rest of the rescues come from primaries that fail for routing/no-route/congestion reasons (L3: routing + no-route + congestion are 37% (single), 41% (mf24), 56% (mf96) and 68% (mf144) of rescued messages).
* A second, smaller gap: of LT-flagged messages, 14% (mf24) / 15% (mf96) are not copied because the best backup has A_M < theta_M (1 s), and 5% have no feasible backup. `better_single` (needs only A_M > 0) acts on 92–95% of flagged messages, which is why its flagged messages are on time more often (0.92–0.96 vs 0.76–0.82). This is the theta_M gate, a calibration parameter; it was **not** tuned here.

### A3. Widening the trigger with the lifetime margin does not fix it (verified as offline replay, not a tuned rule)
Replay on the always_copy runs: flag if `risk OR LP < tau`. The extra copies bring rescue rates equal to or below the base rate of an always-copied message: marginal P(rescue | extra copy), hand arithmetic from `17_lt_margin_replay.csv` (tau = 1 s versus the plain flag) = 0.26 (single, base 0.28), 0.20 (mf24, base 0.34), 0.47 (mf96, base 0.46), 0.45 (mf144, base 0.37). So the lifetime margin carries no further information about the remaining failures: they are driven by AODV state, not by link-lifetime. Gross rescue counts ignore the externality of copying.

### A4. Why LT looks good per copy
Because its copies are spent almost only where the primary is certain to fail (precision ≈ 0.99), at a cost of 0.06–0.14 copies per message. See C below: at equal or lower copy budgets none of the scoring rules reaches the same gain.

### A5. Unverified
* Why `better_single` flags more messages at mf24 (1998 vs 1209) than LT: probably because replaced messages bypass AODV and let routes age, but this was not tested.
* Whether AODV-state features visible at the source (route age, recent RERR, pending discovery) predict the unflagged failures. **No run tests this yet; it is the one concrete lead.**

**Limitations.** 10 seeds; backups chosen with oracle network view; one topology scale; always_copy rows used for the replays carry copy load; cause labels rely on 0.5 s position samples.

---
## B. Item 3 — paced admission rule at r=128 (verified)
**Cause (verified by replay).** Replaying the stored `adm_score` streams of `ns3_poc3_*` through the rule reproduces the logged copies per run exactly (r=64: 5.3, r=128: 0.0, r=256: 4.7). The 10 prior pseudo-scores (two above 0.47) keep the threshold above anything a loaded run produces; in-run scores shift down under load (mean max 0.31; final in-run threshold 0.257). Without the priors the rule would admit 6.2 copies/run at r=128. About 48% of messages have no candidate at all.
**Fix (pre-declared before the test seeds ran).** `fixpace`: first N0=10 candidates use the fitted threshold, then the in-run (1−f) quantile with no pseudo-samples; CAP_A=8 / CAP_B=18 kept; model fitted on calibration seeds 1–5 (no leakage).
**Result (DIAG-TEST, 20 seeds, on-time gain over primary_only, `17_exp3_paced_fix.csv`).**
| workload | old pace A | fixpace A | old pace B | fixpace B | LT |
|---|---|---|---|---|---|
| single | +0.052 (5.0 copies) | +0.060 (5.3) | +0.071 (10.4) | +0.065 (9.8) | +0.065 (3.8) |
| bg64 | +0.051 (5.0) | +0.056 (5.2) | +0.083 (10.7) | +0.083 (10.2) | +0.047 (4.5) |
| bg128 | −0.004 (0.4) | +0.011 (3.1) | +0.020 (3.9) | **+0.041 (7.0)** | +0.011 (5.7) |
fixpace@B at bg128 beats LT by +0.030 [+0.011, +0.054]; elsewhere it is indistinguishable from LT. Versus a matched-random admission it is +0.013…+0.036 (CIs often include 0). **Conclusion:** the failure was the prior threshold; the fix restores admission under load, giving a modest gain at r=128 only.

## C. Items 1, 6 — RAPID-style baseline and matched budgets
**Setup.** Multi-flow workloads mf24/mf96/mf144 (8 or 12 periodic flows to the gateway, 30 s); budgets b1/b3 = 1× / 3× LT's copies per message measured on DIAG-FIT; policies `rapid` (U = p_f·q_marg per hop), `cond` (U = p_f·q_cond), `pf`, `rand`, plus LT and always_copy. Airtime counted for primary, AODV, ARP, MAC control, copies, reports (tx counts include retries). Files: `17_exp6_matched_budget.csv`, `17_exp6_pairwise.csv`.
**Results (oracle info, DIAG-TEST, 20 seeds).**
* LT: gain +0.102 at 0.081 copies/msg (mf24), +0.121 at 0.123 (mf96). always_copy: +0.117 at 0.529 (mf24), +0.105 at 0.553 (mf96; primary on-time −0.114 [−0.164, −0.064]).
* At b1, cond−LT on time: mf96 −0.048 [−0.093, −0.002] (cond used 0.025 fewer copies/msg), mf144 −0.047 [−0.071, −0.022]; rapid−LT −0.071 and −0.046; rand−LT −0.093.
* At b3 (2.2–2.3× LT's copies) pf reaches +0.129 and rapid/cond +0.107 at mf96 versus LT +0.121 at 0.123 copies/msg: equal gain at less than half the copies.
* rapid vs cond: |Δ| ≤ 0.002 at b1 and b3 under oracle information (mf144), see item 7.
**Verified explanation.** LT's flag is a high-precision trigger; the probabilistic scores spread copies over messages whose primary would have succeeded. **Caveat:** the budgets are scaled from FIT-seed LT counts, so on TEST seeds the copy counts differ by up to ±0.06/msg (reported in the CSVs); the b1 comparison at mf24 gives the other policies *more* copies than LT and they still lose.
**Limitations.** RAPID is a re-implementation of the marginal-utility idea (delivery-probability gain per unit cost) on our feature set, not RAPID's protocol; synthetic hop-count cost.

## D. Item 7 — correlated vs independence-based estimation (verified: no measurable benefit)
`17_exp7_calibration.csv`, late-primary random copies on TEST seeds. Brier difference cond−marg: mf96 oracle +0.0004 [−0.00004, +0.0010]; mf144 oracle −0.0043 [−0.0057, −0.0031] (cond slightly better); mf96 local +0.0011 (cond worse); mf144 local −0.0011 [−0.0023, +0.0001]. AUC 0.54–0.70 for both. Rank correlation of the two scores 0.9985–0.9999, top-25% overlap 0.96–1.00. mf24 oracle skipped (single-class). The observed joint-failure excess exists (P(copy fails | primary fails)/P(copy fails | primary ok) = 1.30–1.31 at mf96/mf144, section E) but it does not change which messages a score ranks highest, so admission decisions are the same.

## E. Item 2 — causes of primary/backup failures (DIAG-FIT, 180 runs; `17_exp2_t1..t7.csv`)
* Primary outcome shares (primary_only): mobility 0.10–0.17, AODV routing 0.07–0.19, no route 0.03–0.10, congestion 0.02 except synthetic bursts (bg128: 0.40), interference ≤0.016 (the PHY model has no capture, so interference is rare).
* Retry-drop distances cluster at 299–325 m, supporting the 300 m mobility label.
* Joint failure vs run-stratified independence: ratio 1.58 (bg64), 0.97 (bg128), 1.30 [1.17, 1.47] (mf96), 1.31 [1.22, 1.44] (mf144). Shared relays raise copy failure only under path-targeted synthetic background (bg64 0.63 vs 0.35). Under self-induced load a shared relay makes no difference (mf144 0.417 vs 0.419). Source MAC queue ≥3: copy failure 0.499 vs 0.357 (mf144; association only).
* Paired contrast, same mobility: copies cause AODV discovery failures, stale routes and queue expiry (mf144: no route +0.040, congestion +0.068).

## F. Item 4 — multi-flow workload with self-induced congestion (verified)
Primary on-time, primary_only→always_copy: mf48 0.694→0.602, mf96 0.634→0.506, mf144 0.563→0.371 (pilot); T2: primary on-time lost to copying −0.099 / −0.159 / −0.164 (mf48/96/144), CIs exclude 0; on TEST seeds mf96 −0.114 [−0.164, −0.064].

## G. Item 5 — local information and its overhead (DIAG-TEST)
Source sees reported positions/velocities/queues (48 B flooded every 2 s, 3 m Gaussian position noise [IMPL]), own state exact, primary path estimated as own AODV next hop + min-hop graph path (the true downstream AODV path is not visible).
* On-time loss versus oracle information, same strategy: LT −0.073 (mf24), −0.083 (mf96), −0.069 (mf144), all CIs exclude 0; copies/msg fall by 0.046 / 0.091 / 0.067. LT's copy count drops 3–4× (e.g. 0.123 → 0.032 at mf96) because the min-hop estimate of the downstream path is optimistic, so the flag fires less. Under local information LT gains only +0.020 [−0.009, +0.051] at mf96.
* Report airtime: 3.0–3.3 s per 30 s run = 0.95 / 0.21 / 0.13 of primary data airtime at mf24 / mf96 / mf144 (4.6 / 1.1 / 0.7 ms per message).
* Report period at mf96 (20 seeds, descriptive means only): on time primary_only 0.632 (1 s) / 0.684 (2 s) / 0.685 (4 s); LT 0.684 / 0.704 / 0.718; cond@b3 0.684 / 0.737 / 0.706. Reporting every second costs about 5 points; 4 s is no worse than 2 s here.
**Limitation.** LT's dependence on seeing the true path is a new weakness: it is not an artefact of path choice but of the information it needs.

## H. Item 8 — literature status
Not novel (admission/selective duplication under load): RAPID (marginal utility), R3, Chuat 2017, RATIO 2026, Segura 2022, Dong 2026, Wang 2026, Alvarez-Merino 2026, Cena 2025, Misra et al. 2025 (EURASIP, selective duplication when many UEs share resources; not read in full), SMURF 2020 (FANET multipath; not read in full), a MAMS link-aware duplication patent. None found that combines correlated-failure-aware admission, an airtime budget and a multi-hop FANET with self-induced load, but this does not establish novelty. CCAT, QTAR, Cui 2002, Spyropoulos 2008 and Li 2024 are **not read in full**. The Alvarez-Merino arXiv record (2604.24352) lists a DOI whose Crossref title differs from the arXiv title, so it is cited by arXiv ID only.

## I. What this means for the research direction
1. LT is already the strongest policy per copy; probabilistic admission, RAPID-style scoring and correlated-failure estimation did not improve it at matched budgets, and correlation estimation made no measurable difference.
2. LT's weakness is **recall, not path quality**: it sees link breaks, not AODV routing state, and under realistic local information it sees even less. This is a defensible, testable gap; it is not yet a contribution.
3. Open lead (untested): a source-side trigger from locally observable AODV state (route age, RERR, pending discovery) added to LT's lifetime flag. It must beat LT at equal copies on **new** seeds; the margin-only trigger already failed that test (A3).
4. Under local information the primary route estimate is the largest loss; improving it (e.g. broadcasting route/next-hop information inside the reports) is the second lead.

## J. Seed accounting
DIAG-FIT used for fitting, cause diagnosis, path comparison and offline replays (nothing is claimed as confirmatory from them). DIAG-TEST 5011–5030 used once for B1/B2/B3 and must not be reused for new policies; a new pool (e.g. 5031–5060) is needed before testing any new trigger.
