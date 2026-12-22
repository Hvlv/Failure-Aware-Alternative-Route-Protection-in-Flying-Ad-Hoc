# Per-message trace report: where primary messages stop, and why the backup does not help more

**Status: exploratory, descriptive.** No new simulation was run. All numbers come from the stored raw ns-3 logs of `runs/ns3_17_cause6` (diagnostic seeds 5001–5010, **oracle** information, workloads `single`, `mf24`, `mf96`, six strategies, 180 runs, 219,660 message records). The final-evaluation seeds 1001–1030 are not used (they kept no raw logs) and the final results of docs/20 are unchanged. Code: `ns3env/analysis_trace.py` (reads the logs through `ns3env/causes.py`; a consistency check found 0 mismatches between the cause class "ok" and the 2-second on-time flag in 219,660 records). Tables: `docs/21_trace_t1…t7*.csv`.

Cause classes are those of docs/17 (`causes.py`). Distances come from position samples every 0.5 s, linearly interpolated, so the mobility/interference split carries an error of up to about 20 m at 40 m/s.

## 1. What fails in primary-only (T1: `21_trace_t1_failure_mix.csv`)

Share of the failed messages (primary-only runs, 2 s deadline):

| Workload | Messages | Failed | Fail rate | Link broke by motion | AODV routing failure at a relay | No route at the source | Congestion | Interference | Late (source wait) |
|---|---|---|---|---|---|---|---|---|---|
| single | 610 | 164 | 0.269 | 0.524 | 0.244 | 0.116 | 0.000 | 0.000 | 0.116 |
| mf24 | 7,200 | 2,253 | 0.313 | 0.544 | 0.216 | 0.183 | 0.007 | 0.003 | 0.047 |
| mf96 | 28,800 | 10,418 | 0.362 | 0.277 | 0.379 | 0.261 | 0.019 | 0.017 | 0.047 |
| all | 36,610 | 12,835 | 0.351 | 0.327 | 0.349 | 0.245 | 0.017 | 0.014 | 0.048 |

Congestion (queue expiry or full queue) is 1.7 % of failures overall and 1.9 % at mf96. In these workloads, the failures are mainly motion, AODV state at relays, and missing routes. Congestion is large only in the synthetic background-burst scenarios of docs/17 (up to 0.40 of all messages at bg128), not in the multi-flow workloads.

## 2. Where along the path they stop (T2: `21_trace_t2_stop_position.csv`)

Hops completed (MAC-acknowledged) before the last evidence:

| Cause | n | Stopped before any hop | After 1 hop | After 2 hops | After 3+ hops | Mean planned hops |
|---|---|---|---|---|---|---|
| link broke by motion | 4,194 | 0.109 | 0.462 | 0.254 | 0.175 | 2.78 |
| AODV routing failure at a relay | 4,473 | 0.353 | 0.373 | 0.181 | 0.092 | 2.81 |
| no route at the source | 3,150 | 1.000 | 0 | 0 | 0 | 2.10 |
| congestion | 218 | 0.252 | 0.312 | 0.298 | 0.138 | 3.01 |
| interference | 179 | 0.687 | 0.218 | 0.067 | 0.028 | 3.02 |

Of the motion failures, 89 % had completed at least one hop, so most happen on links beyond the source. Of the AODV routing failures at relays, 73 % stopped after at most one completed hop. By definition, no-route failures never leave the source.

## 3. How far the LT flag and a copy get along that chain (T3: `21_trace_t3_waterfall.csv`)

For every message that failed in the primary-only run (same seed and message id): was it flagged by the LT risk trigger, did LT send a copy, did the message arrive on time in the LT run, and did it arrive on time in the always-copy (AC) run. Selected rows (all workloads pooled; n = failed primary-only messages):

| Primary failure cause | n | LT flagged | LT sent copy | On time in LT run | On time in LT run when no copy was sent | AC sent copy | On time in AC run |
|---|---|---|---|---|---|---|---|
| link broke by motion | 4,194 | 0.828 | 0.418 | 0.615 | 0.359 | 0.578 | 0.613 |
| AODV routing failure at a relay | 4,473 | 0.021 | 0.046 | 0.323 | 0.295 | 0.406 | 0.440 |
| no route at the source | 3,150 | 0.329 | 0.153 | 0.423 | 0.331 | 0.424 | 0.555 |
| congestion | 218 | 0.179 | 0.060 | 0.298 | 0.254 | 0.463 | 0.477 |
| late (source wait) | 620 | 0.000 | 0.000 | 0.090 | 0.090 | 0.271 | 0.282 |
| all failures | 12,835 | 0.362 | 0.192 | 0.435 | 0.310 | 0.463 | 0.518 |

**Reading caution.** Messages that failed in the primary-only run are not a fixed set: of those for which LT sent no copy, 31 % arrive on time in the LT run, because different strategies perturb the channel and AODV state differently. Compare the column "on time in LT run" with "when no copy was sent", not with zero. The clean within-run measure is Section 4.

Two findings from this table:

1. The flag sees 83 % of motion failures, 33 % of no-route failures, 18 % of congestion failures, and 2 % of AODV routing failures at relays. AODV routing failures are 35 % of all failures. This explains why the trigger misses so much.
2. Even for motion failures, LT sends a copy for only 42 % of messages (it flags 83 %). Section 5 gives the reason.

## 4. Messages that switched versus those that did not (T4: `21_trace_t4_switched_vs_not.csv`)

Within LT runs, flagged messages:

| Workload | Flagged | Copy sent | No copy | On time when copied | On time when not copied | Primary alone would have been on time | Copy failed |
|---|---|---|---|---|---|---|---|
| single | 44 | 34 | 10 | 1.000 | 0.000 | 0.000 | 0.000 |
| mf24 | 1,209 | 989 | 220 | 0.995 | 0.014 | 0.003 | 0.005 |
| mf96 | 2,889 | 2,312 | 577 | 0.946 | 0.009 | 0.010 | 0.054 |
| all | 4,142 | 3,335 | 807 | 0.961 | 0.010 | 0.008 | 0.039 |

When LT fires and sends a copy, the message is on time in 96 % of cases, and the primary alone would have been on time in only 0.8 %. So the flag is accurate, and the copies work. When both paths arrive, the copy arrives a median of 0.011 s after the primary. A flagged message without a copy is on time in only 1 % of cases. The limit on LT's gain is therefore how many failures it flags and can protect, not how well it protects the ones it does.

## 5. Why flagged messages get no copy (T5: `21_trace_t5_no_copy_reasons.csv`)

Of the 807 flagged messages without a copy: 591 (73.2 %) had a candidate backup but none with mobility advantage A_M ≥ θ_M = 1.0 s, and 216 (26.8 %) had no feasible backup. The threshold θ_M was a pilot value and was never tuned. This table cannot say whether a lower threshold would have rescued those messages; that needs a run with a different θ_M. docs/18 holds a threshold counterfactual that was not re-examined here.

## 6. Failures that no copy can rescue (T7: `21_trace_t7_no_path_at_generation.csv`)

| Workload | Primary failures | Share with no source→gateway path in the view graph at generation | AC on time in that group | AC on time when a path existed |
|---|---|---|---|---|
| single | 164 | 0.152 | 0.040 | 0.712 |
| mf24 | 2,253 | 0.166 | 0.013 | 0.778 |
| mf96 | 10,418 | 0.148 | 0.001 | 0.573 |
| all | 12,835 | 0.151 | 0.004 | 0.610 |

About 15 % of primary failures occur when the network was disconnected at generation; copies do not help there (0.4 % on time under always-copy). This is a ceiling for any copy-based method in this setting.

## 7. Example traces (T6: `21_trace_t6_example_traces.csv`)

The file lists the event sequence (generation, IP transmissions, MAC acknowledgements, drops, delivery) for up to two messages per failure class from mf24, seed 5001. Examples from it:

- **AODV routing failure (msg 4 and msg 12, source 13):** the source sent at t = 0 and again at 1.7 s and 1.4 s; a relay (node 7) discarded the packet at 2.75 s and 2.42 s with the AODV entry for the next hop in the "in search" state, after the deadline.
- **Late through source wait (msg 6, source 7):** the first hop went out at 1.92 s; the remaining hops took 0.48 s; delivered at 2.40 s. The delay was the wait before the first transmission, not network delay.

## 8. What this does and does not show

Supported by these exploratory data (descriptive, seeds 5001–5010, oracle information, one run per configuration; no confidence intervals were computed here):

- In these workloads the largest failure classes are motion (33 %), AODV routing failure at relays (35 %), and no route at the source (25 %); congestion is under 2 %.
- The kinematic risk trigger is accurate when it fires and misses mostly the routing-layer failures.
- A copy sent by LT is very effective when it is sent (96 % on time).

Not shown:

- That a congestion trigger would help; congestion is rare in these workloads, and the localized-hotspot scenario has not been built.
- Why AODV fails at relays (the traces show route searches in progress, but no root-cause study was done).
- Anything about the final-evaluation seeds or local information; this analysis uses oracle information only.
- That lowering θ_M would increase the gain.
