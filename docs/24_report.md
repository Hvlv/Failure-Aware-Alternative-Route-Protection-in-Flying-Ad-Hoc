# docs/24 — Does LT+E1 provide a reliable benefit, and under which conditions? (TEST9)

Scope: as requested, no new algorithm and no threshold change. LT+E1 = frozen LT (Per-Hop Survival, Deadline Feasibility, Mobility Diversity with theta_M = 1.0 s, one copy) + frozen E1 model with tau = 0.5. Python/ns-3 only; **MATLAB transfer has not been started**. Full tables: `docs/24_results.md`; design written and hashed before any run: `docs/24_design_predeclared.md`, `docs/24_freeze_manifest.json`.

## 1. Answer in one paragraph
The benefit of LT+E1 is **small, positive on average, and not established scenario by scenario**. In the pre-declared primary family (14 tests, Holm) only one test is supported: LT+E1 beats the budget-matched random trigger at mf96 (+5.4 points of timely share, Holm 0.0049). The single pre-declared pooled test over the 7 scenarios supports a gain of about +2.2 points over LT (95% CI +1.0 to +3.5) and +2.2 points over the matched random trigger (CI +1.3 to +3.3), at a cost of 0.05 to 0.10 extra copies per message. In hl1 the effect is zero or negative. Per-scenario "not supported" results are not evidence of no effect: the per-seed standard deviation of the contrast is 0.05 to 0.08, so a 20-seed 95% CI is about ±2.2 to ±3.4 points.

## 2. What was run
Seeds 5231–5250 (fresh, 20, same in every cell). Scenarios: mf24 base, mf24 zone8, mf24 hm (30–60 m/s), mf24 hl1 (AODV hello-loss 1), mf24 nohello, mf96 base, mf144 base. Strategies: the six originals (primary_only, lifetime_rule, always_copy, no_shared_relays, spatial_sep, better_single), LT+E1, and a random control whose probability was set per seed and scenario from that seed's realised LT+E1 extra-copy rate. 1,120 runs, all with raw traces.

**Scenario verification (pre-declared criteria, all met):** zone8 true queue>=3 on 22% of routes; hm link-change rate x1.71 and RERR x1.62 vs base; hl1 RREQ x2.03, RERR x2.31; nohello RREQ x2.33, RERR x2.48; mf96 and mf144 queue>=3 share x12 and x37 and primary-only timely share 0.698 and 0.598 vs 0.771. Caveat: hl1 produced more AODV control traffic but *higher* primary-only timely share (0.828 vs 0.771), so it is an AODV-churn scenario, not a harder one.

## 3. Delivery results (timely share within 2 s)
| scenario | PO | LT | LT+E1 | random | AC | LT+E1 - LT (Holm) | LT+E1 - random (Holm) |
|---|---|---|---|---|---|---|---|
| mf24 base | .771 | .804 | .824 | .817 | .878 | +.021 (1.0) | +.007 (1.0) |
| zone8 | .573 | .606 | .644 | .622 | .664 | +.038 (0.40) | +.022 (0.59) |
| hm | .686 | .729 | .766 | .737 | .798 | +.037 (0.20) | +.029 (0.19) |
| hl1 | .828 | .870 | .862 | .862 | .896 | -.009 (1.0) | -.000 (1.0) |
| nohello | .780 | .842 | .862 | .850 | .877 | +.019 (1.0) | +.012 (1.0) |
| mf96 | .699 | .726 | .755 | .701 | .718 | +.030 (0.40) | **+.054 (0.0049)** |
| mf144 | .598 | .632 | .648 | .615 | .576 | +.016 (1.0) | +.033 (0.32) |

Against the originals (secondary family, 35 tests, Holm): better than primary_only in hm, nohello, mf96, mf144 (+5.0 to +8.1 points; base and zone8 not supported after Holm); never distinguishable from better_single; better than no_shared_relays in zone8 and than spatial_sep in hm and mf96. Against always_copy it is worse at mf24 base (-5.4, supported), inconclusive elsewhere in light load, and **better at mf144 (+7.2, supported)** where always_copy (0.52 copies/msg, 21 s of copy airtime per run) degrades the network below primary_only. always_copy remains the highest-delivery option in the light scenarios (+1 to +5 points over LT+E1) at 4–6x the copies.

Random control budget: realised copies per message were +0.001 to +0.022 higher for random than for LT+E1 (conservative for LT+E1; largest at nohello and mf144).

## 4. Why it helps in some places and not others (message-level evidence)
* **E1 detects well.** On the messages where it can act, AUC is 0.86–0.90 in all seven scenarios (E1 unchanged). E1's extra copies go to messages whose primary then misses 51–87% of the time, versus 18–44% for random extras; recall among eligible misses is 36–53%; false-positive rate 4.5–6.9%.
* **A copy rescues a message that would have failed** for 49–63% of E1 extra copies (random: 16–35%). E1 extras rescue 1.6 to 2.6 more messages per 100 than random extras in every scenario (paired CI excludes 0 in all seven). This is a post-hoc diagnostic, not one of the pre-declared tests.
* **Part of that gain is lost on the primary paths.** In LT+E1 runs the primary-path timely share is lower than in primary_only by 0.4 to 1.8 points (hm: +1.9), and by 4.8 points at mf144 (CI -6.8 to -3.0); this is extra channel load plus run-to-run divergence. Random extras lose more at mf96 (-5.9) — the reason is not identified in the logs.
* **Ceiling.** 46–60% of primary misses have no feasible backup at all (the copy is not possible), so at most 40–54% of misses can be addressed; actual rescued share of misses was 20–38%.
* **Failure causes** (trace classifier): mobility losses and no-route losses are the ones copies rescue (nohello lost_mobility: 57% copied, 56% rescued; base lost_noroute 52% / 51%). AODV routing losses (`lost_routing`, 5–14% of all messages) and long pre-MAC waits (`late_wait`) are mostly unreachable: 63–77% of lost_routing and 77–98% of late_wait messages have no feasible backup, and only 10–22% receive a copy.
* **hl1, where there is no gain:** primary-only miss rate is the lowest (0.17–0.19), LT alone already gains +4.2 points, 49% of E1's extra copies go to messages that would have been timely, and extra rescues (+2.8 per 100) are offset by -1.7 on primary paths: net -0.9 [-3.8, +2.4].
* Cell-level Spearman correlations (140 seed-scenario cells, 12 uncorrected tests, exploratory): the LT+E1 gain over random correlates weakly with copies per message (+0.22, p 0.010) and with the share of misses lacking a backup (-0.18, p 0.034), not with the primary miss rate (+0.11, p 0.21). They do not explain the scenario differences.

## 5. Novelty
Prediction-triggered selective duplication already exists (Dong 2026 in FANETs, Segura 2022 and Alvarez-Merino 2026 in 5G), as do one-extra-copy caps and link-lifetime prediction. In the papers found, none gates the copy by deadline feasibility, per-hop survival and mobility diversity, and none compares with a copy-budget-matched random trigger. Only a hedged statement is supported ("to our knowledge, among the works we found"); see `docs/24_novelty.md`.

## 6. Deviations and limits (all disclosed)
* Sections 6e (primary-path externality, extra-trigger rescues) and 6f (E1 classifier metrics, power note) of the results were added after the first full results were seen; they are diagnostics, not confirmatory tests. The analysis script hash is in `docs/24_analysis_hash.json`.
* The "no feasible backup" share is not measurable for LT rows (only logged for E1/random rows); always_copy's feasibility test lacks the A_M threshold, so its share is not identical.
* The tertiary pooled test averages over scenarios that are not independent conditions; it answers "average effect over this suite", not "effect in any one deployment".
* One simulator, 15 UAVs, fixed gateway, 20 seeds; 20 seeds cannot resolve per-scenario effects below roughly 3–5 points.
* `docs/23_freeze_manifest.json` (TEST7 freeze) lists `strat23.py` and `23_cal23.json` hashes that differ today because of the flag-gated `lt23:` extension documented in docs/23; the TEST8/TEST9 manifests match. The 24 files of `docs/20_freeze_manifest.json` re-hash identical.
* Stage 2 started slowly because the unchanged script re-read the 600 MB result files per job; no effect on results.

## 7. Conclusion
LT+E1 gives a modest average improvement over LT and over a copy-matched random trigger, driven by a well-ranked failure predictor; it is not reliably significant in any single scenario under strict multiplicity control, is absent under AODV-churn (hl1), and is bounded by half of the misses having no feasible backup and by load side effects. Before MATLAB transfer, the natural check is more seeds in the scenarios with positive point estimates; this has not been run.
