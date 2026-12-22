# docs/22 — Attempts to solve the problems found in docs/17–21

**Status.** New implementation and simulation experiments on fresh seed pools (5101–5170), designed before running (`docs/22_design_predeclared.md`, with amendments written before the runs they govern). The frozen final evaluation of docs/20 (seeds 1001–1030) is untouched: all new code is in `ns3env/exp22/`, and the 24 frozen files were re-hashed at the end and are unchanged. Everything here is a new exploratory phase and does not alter the final results. Local information (flooded 48-byte reports) throughout; one replicate per run; workloads mf24 and mf96 (mf24 + localized congestion for Part 4). Nothing was supported by the pre-declared rule (Holm p < 0.05, CI excludes 0, positive direction).

## Summary of outcomes

| Problem | What was done | Outcome |
|---|---|---|
| 1 Relay routing failure | Diagnosed from logs; built a relay-state report (AODV gateway-route state in the existing 48-byte report); tested on 20 + 20 fresh seeds | Mechanism works and costs +5–7 % transmissions; on-time gain over LT +0.02 to +0.03 in all four contrasts, **not demonstrated** (smallest Holm p 0.14); not better than a random flag at equal budget (not demonstrated); combining with the source's own state did not help |
| 1 Controlled relay-failure scenario | Tried three stock AODV timer settings | **Failed**: none raised failures (two raised on-time); fault injection not built |
| 2 No route vs disconnection | Connectivity check on 36,610 messages | 86 % of no-route failures had a physical path: the routing state, not the network, is the problem |
| 2 Why better detection did not translate | Arithmetic + data from docs/18 and docs/22 | Gain is bounded by (extra copies per message × rescue rate) minus the cost on the primary path; detectable routing state covers at most ~0.18–0.28 of failures |
| 3 θ_M and Per-Hop | Reviewed docs/17–19; quantified when the two rules can differ | θ_M = 0 was already tested on 30 seeds (not supported); at θ_M = 0 whole-route survival rejects 0.02–0.06 % of backups, so Per-Hop vs WR-T cannot be separated in this system by any experiment |
| 4 Congestion | Built a localized-congestion scenario (verified), queue trigger CQ5, congestion-aware backup selection CQ5x, 20 fresh seeds | Congestion is localized as intended; CQ5 − LT +0.031, **not demonstrated** (Holm 0.11); no better than a random flag at equal budget; always-copy was best in this scenario |

## 1. Relay routing failure

### 1.1 Why do AODV entries fail at relays? (`21_relay_t1/t2`, from stored logs; seeds 5001–5010, primary-only runs)
- Of the AODV routing failures at relays (4,473 messages with drop evidence), a physical path from the dropping relay to the gateway existed at the drop in **92.6 %**. The radio network was connected; the routing state was not usable.
- AODV state of the dropping relay's gateway entry at the drop: UP (with a route error) 37.2 %, in route search 21.8 %, DOWN 10.5 %, other / silent forwarding failure 30.5 %.
- 34 % of the relays had forwarded some foreground message in the previous 1 s and 46 % in the previous 5 s (logs contain foreground traffic only, so this understates route use). Median drop time after generation: 0.045 s.
- Root cause is **not established**. Consistent with the data, but untested: entries stay "UP" after the next hop has moved out of range, and entries expire between sparse transmissions.

### 1.2 Mechanism: relay-state reporting
Every UAV already floods a 48-byte report every 2 s. The patched environment adds the sender's own AODV entry for the gateway (UP flag, remaining lifetime) inside the same 48 bytes (frame size and report airtime unchanged). Identity check: with the extra trigger off the patched code reproduces the frozen `lifetime_rule` message for message (seed 5071, mf24, local information: 720/720 identical, same copies, airtime and report counts). Trigger **RL**: the original risk flag OR "a relay on the source's primary-route estimate reported its gateway route as not UP". Everything else in LT (feasibility, per-hop survival, largest A_M, A_M ≥ 1 s, one copy) is unchanged.

### 1.3 Detection quality (`22_test45_flag_precision_recall.csv`; primary-only runs of TEST4 + TEST5, 40 seeds; recall/precision for primary failure)
| Flag | mf24 recall / precision | mf96 recall / precision |
|---|---|---|
| LT risk (original) | 0.141 / 0.805 | 0.133 / 0.852 |
| RL (reported relay state) | 0.148 / 0.468 | 0.113 / 0.693 |
| D (own state, docs/18) | 0.131 / 0.409 | 0.126 / 0.590 |
| LT or RL | 0.280 / 0.583 | 0.243 / 0.770 |
| LT or D or RL | 0.352 / 0.508 | 0.318 / 0.681 |
| RL with the relays' TRUE state (diagnostic) | 0.120 / 0.619 | 0.108 / 0.843 |
| True table chain broken (diagnostic) | 0.175 / 0.480 | 0.183 / 0.673 |
Reading: reports are up to ~2 s old, which costs precision (RL 0.47 vs 0.62 with true state at mf24). Even with perfect knowledge of the routing tables at generation, the flag covers only about 0.18 of failures, so most failures are not announced by the routing state at generation time.

### 1.4 Evaluation on fresh seeds (pre-declared; unit = seed; permutation test, bootstrap CI, Holm)
TEST4 (seeds 5111–5130, rep 0, family of 8 tests; `22_test4_*.csv`) — on-time difference:
| Contrast | mf24 | mf96 |
|---|---|---|
| RL − LT | +0.030 [+0.008, +0.057], p 0.018, Holm 0.144 | +0.022 [−0.012, +0.058], p 0.25 |
| DRL (own + relays) − LT | +0.008 [−0.022, +0.040] | −0.002 [−0.038, +0.035] |
| RL − matched random (R1) | +0.023 [−0.007, +0.057] | +0.014 [−0.011, +0.038] |
| DRL − matched random (R2) | −0.012 [−0.031, +0.009] | −0.005 [−0.039, +0.026] |
Nothing supported. Because RL was the only variant with a consistent positive direction, it was replicated on fresh seeds (amendment A1 of the design file, written before the run). TEST5 (seeds 5131–5150, family of 4; `22_test5_*.csv`):
| Contrast | mf24 | mf96 |
|---|---|---|
| RL − LT | +0.020 [−0.006, +0.054], p 0.30, Holm 0.65 | +0.026 [−0.013, +0.065], p 0.22, Holm 0.65 |
| RL − matched random | +0.026 [+0.003, +0.051], p 0.055, Holm 0.22 | +0.009 [−0.039, +0.056], p 0.73 |
**Not demonstrated** in either experiment. Pooled over the two experiments (40 seeds; secondary, unadjusted, and chosen after seeing TEST4; `22_pooled_relay_secondary.csv`): RL − LT +0.025 [+0.007, +0.047] (mf24, p 0.013) and +0.024 [−0.002, +0.051] (mf96, p 0.085); RL − matched random +0.025 [+0.005, +0.045] (mf24, p 0.024) and +0.012 [−0.016, +0.038] (mf96, p 0.41). All eight RL contrasts (against LT and against the random control, in two experiments and two workloads) have a positive point estimate; none passes the pre-declared rule. The honest reading is "a small positive effect of about 0.01–0.03 is plausible but not demonstrated".
Cost (TEST4 means, `22_test4_means.csv`): copies per message 0.058 (mf24) and 0.059 (mf96) for RL against 0.036 and 0.037 for LT and 0.51 for always-copy; PHY transmissions per message 13.35 vs 12.67 (LT) vs 12.54 (primary only) vs 15.31 (always-copy) at mf24, and 7.06 vs 6.60 vs 6.65 vs 9.65 at mf96; airtime per message 13.6 vs 12.7 vs 12.4 vs 16.7 ms and 8.7 vs 8.0 vs 8.0 vs 12.8 ms. RL costs +5.4 % (mf24) and +7.0 % (mf96) transmissions over LT. Always-copy was better than RL at mf24 (secondary: −0.028, p 0.033) and worse at mf96 (+0.041, p 0.015, unadjusted), as in the final evaluation.

### 1.5 Controlled relay-routing-failure scenario: failed attempt
Three stock AODV settings were tried on FIT4 seeds 5101–5106 (primary-only, local information; `docs/22_design_predeclared.md` §4), expecting more routing failures. mf24 on-time (base 0.680): ActiveRouteTimeout 1 s 0.688 (mf96 0.680 vs 0.673); AllowedHelloLoss 1 + ActiveRouteTimeout 1 s **0.775**; hello messages off **0.743**. None lowered delivery; two improved it, with more RREQ/RERR traffic (base 220/102; hl1 310/194; no-hello 443/266). Aggressive invalidation makes AODV recover faster than stale routes persist, so timer changes do not produce the failure type we want, and it hints that AODV timer settings affect delivery more than expected (6 seeds, one replicate: a direction, not a result). No scenario was adopted. A fault-injection scenario (forcing relay entries to be lost) was not built; it would test the plumbing, not whether real failures can be predicted.

## 2. No-route detection
- **Unavailable AODV route vs physical disconnection** (`21_relay_t1_physical_connectivity.csv`, seeds 5001–5010, 36,610 messages): for messages that failed with "no route", a physical source→gateway path existed at generation in **86.3 %** (95.1 % at some instant within the deadline); for relay routing failures 78.3 % at generation (92.3 % within the deadline); for late messages (route-discovery wait) 46.3 %. About 15 % of all primary failures had no path at generation (always-copy rescues 0.4 % of them: a ceiling for any copy-based method). So no-route is mostly an AODV availability problem, which a copy through source-routed frames can bypass.
- **Why better detection did not become a better delivery rate.** From docs/18 §4.3 and the new data: (i) each detected message adds one copy, so the gain per message is bounded by (extra copies per message) × (rescue rate): with 0.02–0.05 extra copies and rescue rates of 0.4–0.6 this is about +0.01–0.03; (ii) extra copies lower the primary path's on-time by 0.01–0.04 (TEST4, primary-path on-time of RL − LT is mixed: +0.022 at mf24 and +0.011 at mf96, but DRL −0.009/−0.024), which eats part of the gain; (iii) a random flag with the same budget already captures most of the benefit (RL − random only +0.01 to +0.03), which means that in these workloads the benefit comes largely from sending more copies rather than from knowing which messages need them; (iv) the routing state at generation covers at most 0.18–0.28 of failures (§1.3).
- **Attempt to address it:** the source's own state (D, docs/18) and the relays' reported state (RL) were combined (DRL). Result: no gain over LT (+0.008 and −0.002) and no gain over the matched random control. Not demonstrated.

## 3. Mobility-advantage threshold and Per-Hop Survival
- **Review of earlier experiments (docs/18, 30 seeds, 3 replicates, Holm).** θ_M = 0 (no gate): −0.006 to +0.010 on-time (smallest Holm p 0.088, mf144); θ_M = 0.5 s indistinguishable from 1 s. About 14 % of LT-flagged messages have a backup with A_M < 1 s; such backups rescue 0.23–0.32 of the messages the primary loses (θ = 0 all-copy run) and 0.53–0.86 when sent under the θ = 0 policy. In the diagnostic runs of docs/21, 807 flagged messages got no copy: 591 (73 %) because no backup had A_M ≥ 1 s and 216 (27 %) because no backup was feasible.
- **The 591 messages:** the earlier experiments already tested the direct remedy (θ = 0) on fresh seeds and found no supported gain; a new test of the same remedy on new seeds would repeat docs/18 TH0, so it was not run again.
- **Can Per-Hop and WR-T differ at all?** `22_ph_vs_wrt_opportunity.csv` (docs/18 θ = 0 all-copy runs, backups actually chosen): the whole-route condition L ≥ T would reject 0.000 % (single), 0.021 % (mf24), 0.042 % (mf96) and 0.061 % (mf144) of backups even with no mobility gate (Per-Hop accepts a superset), because predicted delivery times are 6–300 ms while link lifetimes are seconds. Only if delivery were 10 to 30 times slower than predicted would 0.4–19 % of backups differ. So **the two rules cannot be separated in this system by any experiment, with or without the θ_M gate**; a comparison would need a regime in which delivery times approach link lifetimes (a much longer deadline or very high speeds), which is outside the research question. No new experiment was run because the answer is structural.

## 4. Congestion

### 4.1 Controlled localized-congestion scenario (`zone8`; verification `ns3env/exp22/zone22_verify.py`)
Background packets are sent between random nodes that are inside a 200 m zone around the centre of the area. Verification (single-stream workload, trace logging, FIT4 seeds 5101–5103): with 384 background packets per foreground message 80 % of the congestion drops (MAC queue expiry or full queue; mean 399 per run) occurred at nodes within 300 m of the zone centre, where 58 % of the node-time is; with 1024 per message 99.6 % (about 25,700 drops); with no load, 0 drops. In contrast to a random-pair spread over the whole area, 12 % of the drops were near a corner zone against 22 % expected (the same data). A first attempt with a corner zone of radius 120 m and 256 packets per message produced no congestion (0 drops; too few nodes inside the zone). Congestion therefore occurs in the intended part of the network. In the multi-flow version (mf24 + 8 zone packets per message) the primary-only on-time rate is 0.52 (TEST6) against 0.71 without the zone.

### 4.2 Detection and backup selection
- The predicted-delay trigger (predicted primary delivery time greater than the deadline) never fires: the largest predicted time on FIT4-zone was 0.25 s. The backlog model does not anticipate congestion delays; it cannot be used as a congestion trigger.
- **CQ5**: original risk flag OR the largest queue on the primary route estimate is ≥ 5 packets (reported queues of relays, own queue exact; threshold fixed on FIT4-zone, rule in the design file). **CQ5x**: CQ5 plus congestion-aware backup selection for the extra copies (exclude candidates with a relay whose reported queue is ≥ 5; no copy if none remains).

### 4.3 Evaluation on fresh seeds (TEST6, seeds 5151–5170, mf24, rep 0; `22_test6_*.csv`)
| Strategy (zone8) | On-time | Primary-path on-time | Copies/msg | Copies sent on messages whose primary was fine | Flag recall / precision |
|---|---|---|---|---|---|
| primary only | 0.523 | 0.523 | 0 | 0 | 0.147 / 0.886 (LT flag, computed) |
| LT | 0.534 | 0.489 | 0.067 | 0.004 | 0.162 / 0.909 |
| CQ5 | 0.566 | 0.487 | 0.155 | 0.038 | 0.269 / 0.756 |
| CQ5x | 0.556 | 0.494 | 0.117 | 0.027 | 0.208 / 0.743 |
| random flag, same budget as CQ5 (R3) | 0.579 | 0.515 | 0.163 | 0.069 | 0.226 / 0.589 |
| always copy | 0.614 | 0.448 | 0.481 | 0.235 | 0.121 / 0.874 |
| better single | 0.554 | 0.496 | 0 | 0 | 0.173 / 0.983 |
Primary family (Holm over 3): CQ5 − LT +0.031 [+0.005, +0.060], p 0.038, **Holm 0.113**; CQ5x − LT +0.022 [−0.005, +0.052], p 0.16; CQ5 − R3 **−0.014** [−0.042, +0.013], p 0.33. **Not demonstrated.** The queue-based information is no better than random flags that make the same number of copies. Congestion-aware selection (CQ5x) cuts extra copies on healthy messages from 0.038 to 0.027 per message, but its on-time is not different from CQ5 (−0.009, p 0.54). In this scenario always-copy has the best on-time (0.614, +0.079 over LT, p < 0.001 unadjusted) while taking 0.48 copies per message and costing +7.2 % transmissions over primary-only; its cost in primary-path on-time is −0.075. In the base scenario CQ5 is inert (−0.001 on-time, 0.0001 extra flags per message), as intended.

## 5. What this does and does not show
- Supported by the evidence: congestion in the zone scenario is localized as designed; routing-state information is only weakly informative about failures at generation time; the relay-state report costs 5–7 % extra transmissions; LT − primary-only on mf24 was positive in all three new experiments (+0.015 in TEST4, +0.023 in TEST5, +0.065 in TEST6 base; unadjusted p 0.35, 0.32, 0.002), consistent with the direction in docs/20 but significant only in one of them.
- Not demonstrated: any improvement of the relay-state trigger, the combined routing-state trigger, or the congestion trigger over the original LT under the pre-declared rule. For two of them (RL pooled over 40 seeds, CQ5) the point estimate is positive, +0.02 to +0.03, and a larger study could resolve it; in both cases a random flag with the same budget gave a similar or larger gain.
- Not done: mf144; a fault-injection relay-failure scenario; root-cause analysis of AODV entry loss (e.g. how often an entry stays UP after its next hop left range); congestion with the final-evaluation seeds or oracle-information comparisons; anything on oracle information.
- Limits: one replicate per run; 20 seeds per experiment (CI half-widths about 0.03); local information only; the zone scenario and the AODV scenarios are our own constructions; FIT4 data (seeds 5101–5110) were used to set parameters (QTHR, random-control probabilities) and are not part of any test.

## 6. Files
Code: `ns3env/exp22/` (`fanet_ns3.hpp` patched copy, `strat22.py`, `pools22.py`, `suite22.py`, `ident22.py`, `analysis22_fit.py`, `analysis22_test.py`, `analysis22_cong.py`, `zone22_verify.py`, `cal22.json`) and `ns3env/analysis_trace.py`, `analysis_relay21.py`. Tables: `docs/21_*.csv`, `docs/22_*.csv`. Design: `docs/22_design_predeclared.md`. Raw results: `runs/ns3_22_*` (not in the package; regenerate or ask).
