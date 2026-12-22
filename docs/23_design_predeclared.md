# docs/23 — pre-declared design: independent validation of the delay predictor (written BEFORE any TEST7 run)

Status: frozen by `docs/23_freeze_manifest.json` (SHA-256 of code, calibration file and this design) before the first TEST7 job starts.
Constraint: no frozen docs/20-22 file or result is touched; all new code is in `ns3env/exp23/`; the ns-3 instrumentation is read-only (identity test: 720/720 message rows identical to the frozen exp22 environment; the extra estimator fields occupy the free bytes 40–47 of the existing 48-byte report, so frame size and airtime are unchanged).

## 1. What is being validated
The predictor of the per-message delivery time used by LT: `T = Σ_senders hop_mean·(1+q)`, `hop_mean = 2.81 ms` (V5 idle per-hop time), `q` = queue length (own exact, others from reports ≤ ~2 s old).
Diagnosis on the development pool (docs/23_fit5_diagnosis.md) showed that for delivered messages the typical error is small but the tail is dominated by (i) AODV route discovery/recovery waiting before the first MAC frame and (ii) messages lost silently at relays; queue wait and service time matter mainly under localized congestion.

## 2. Predictors under test (all causal: only information the source had at the generation time; ground truth is a label only)
| id | definition | parameter tag |
|---|---|---|
| P0 | original: Σ 2.81 ms·(1+q_i) | frozen (docs/13 V5) |
| P1 | EED (Li et al. 2013, eq. 2–4): Σ (1+q_i)·E_i, E_i = EWMA(β=0.1) of the MAC service time (HOL to ACK or retry-limit drop) of ALL unicast frames of node i, carried in the report | β: [CAL-FIT5] (best of 0.1/0.3/0.7 on FIT5: 0.1); EWMA form [LIT] |
| P2 | like P1, but the EWMA uses only SUCCESSFUL (ACKed) unicast frames; drops are not mixed into the service time | β=0.1 [CAL-FIT5]; success-only restriction [IMPL, motivated by FIT5 only] |
| P3 | P2 with queue = ½(reported q + smoothed queue q̄), q̄ = EWMA(0.1 per 0.1 s tick) carried in the report | [IMPL] |
| CBR | factor (1+κ·busy) tested on FIT5: best κ = 0 → no channel term is carried forward | [CAL-FIT5] |
| E1 | logistic P(miss) over observable features {hops, Σq_reported, max q_reported, f_D (source AODV entry not UP), f_RL (a relay reported its AODV gateway route not UP), Psrc=graph, mean report age, max CBR}; messages with no route estimate use the FIT5 miss rate | coefficients [CAL-FIT5] in `docs/23_cal23.json` |
Not implemented (stated explicitly): event-triggered reports; modelling AODV discovery time as a delay value (only its observable correlates enter E1); M/M/1 queue model of Traj-Q-GPSR as a predictor (its applicability conditions are tested offline, see docs/23_report.md).

## 3. Experiment (TEST7, seeds 5181–5200, never used before; primary_only; info period 2 s unless stated; 30-s mf workloads)
Scenarios (20 seeds each): `mf24 base` (normal), `mf24 hm` (high mobility: speeds 30–60 m/s instead of 10–40), `mf24 zone8` (localized congestion: 8 background flows inside the central zone), `mf96 base` (general congestion), `mf24 hl1` (AODV AllowedHelloLoss=1, ActiveRouteTimeout=1 s: faster route expiry → more discovery/recovery), `mf24 nohello` (AODV hello disabled).
Report-period study (D): `mf24 base` and `mf24 zone8` at 0.5 s and 1 s, same 20 seeds.
Scenario verification (reported, not assumed): timely/lost share, share of delivered messages with pre-MAC wait > 50 ms, AODV RREQ/RERR counts, share of messages whose route had a true queue ≥ 3.

## 4. Endpoints, statistics, decision rules (fixed now)
Unit of replication = seed (per-seed metric, paired across predictors). Sign-flip permutation test (20,000), paired bootstrap 95% CI (10,000). "Supported" = Holm p < 0.05 within the family, CI excludes 0, direction as hypothesised.
* **F1 (MAC-part accuracy)**, primary endpoint MAE of (queue wait + service time summed over hops) on messages delivered on the predicted path with pre-MAC wait < 50 ms. Comparisons P1, P2, P3 vs P0 in each of the 6 scenarios (family of 18, Holm). Secondary (reported with their own Holm families, never used to rescue F1): bias, frequency of under-estimation.
* **F2 (deadline-miss detection)**, endpoint = per-seed AUC (miss = late or lost) among messages with a route estimate; E1 vs the P0 predicted delay as score; 6 scenarios, Holm. Operating points reported pooled: delay > 2 s rule, E1 ≥ 0.5, top-20% matched flag rate.
* **F3 (report period)**, MAE of P2 at 1 s and 0.5 s vs 2 s per scenario (4 comparisons, Holm), plus overhead = share of channel airtime used by reports, and the primary delivery share.
* Descriptive only (no test): total delay of delivered messages incl. pre-MAC wait; lost messages (how many the original predictor called feasible); errors by congestion level; per-hop errors.
Integration rule (Part 5): a component is integrated into LT (TEST8, seeds 5211–5230) ONLY IF it is "supported" for its endpoint in at least 3 of the 6 scenarios and not significantly worse in any. Otherwise it is not integrated and the reason is reported. Independently of validation, the decision-level sensitivity of LT to the predicted delays is reported from development seeds (docs/23_lt_sensitivity.md).
Negative and inconclusive results are reported as such; non-significance is not equivalence; no parameter is changed after seeing TEST7.
