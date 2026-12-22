# 15. Results on the ns-3 environment (calibration seeds 1-10 only)

Phases 2 and 3: the six original strategies, unchanged, inside the validated ns-3 environment (`13_ns3_environment.md`, `13_ns3_validation.md`). Final-evaluation seeds 1001-1030 were never run (the code refuses them; the set of seeds in every `runs/ns3_*/results.jsonl` is 1-10).

Metric: share of the 61 foreground messages per run whose first copy arrives within 2 s of generation ("on time"). Mean over seeds with a seed-cluster bootstrap 95 % CI (5,000 resamples). Differences are paired by (seed, rep). 1 s and 3 s deadlines are in the `report.md` of each suite (checked for the normal-load suite: same ordering). Raw data: `runs/ns3_<suite>/results.jsonl`; tables: `report.csv`/`report.md` in the same folder; produced by `ns3env/analyze_ns3.py`.

## 1. What was run

| Suite | Runs | Conditions |
|---|---|---|
| `normal` | 300 | seeds 1-10 x reps 0-4 x 6 strategies, no background |
| `congested_burst` | 360 | seeds 1-10 x reps 0-1 x 6 strategies, r = 16, 64, 128 replication copies per foreground message, all released at the generation instant |
| `congested_uniform` | 120 | same, r = 256 spread uniformly over the 2 s message interval |
| `diag_*` | 150 + 180 + 60 | diagnostic control (section 5) plus repeats of primary_only and lifetime_rule |
| `sens_macq5` | 30 | r = 128 with the MAC queue expiry raised from the stock 500 ms to 5 s (section 6) |

Load actually delivered to the channel (primary_only runs; from the MAC drop trace): r = 16 -> 922 background frames per run, 0.1 % expired in the queue; r = 64 -> 3,686, 12.8 % expired; r = 128 -> 7,373, 46.7 % expired; r = 256 uniform -> 14,776, 17.5 % expired. Retry-limit drops of background frames stay at 1-3 %.

## 2. Normal load (r = 0), on time within 2 s

| Strategy | On time [95 % CI] | Diff vs primary_only | Copies per run |
|---|---|---|---|
| primary_only | 0.685 [0.657, 0.712] | -- | 0 |
| lifetime_rule (LT) | 0.741 [0.709, 0.767] | +0.056 [+0.041, +0.072] | 3.6 |
| no_shared_relays | 0.749 [0.717, 0.773] | +0.064 [+0.047, +0.081] | 3.9 |
| spatial_sep | 0.745 [0.716, 0.770] | +0.060 [+0.045, +0.078] | 3.8 |
| better_single | 0.762 [0.738, 0.783] | +0.077 [+0.057, +0.099] | 4.3 |
| always_copy | 0.835 [0.814, 0.854] | +0.150 [+0.128, +0.173] | 29.8 |

## 3. Replication-based background load, on time within 2 s

| Load | primary_only | LT (diff) | always_copy (diff) | no_shared | spatial_sep | better_single |
|---|---|---|---|---|---|---|
| r = 16 burst | 0.732 | 0.774 (+0.042 [+0.005,+0.080]) | 0.834 (+0.102 [+0.073,+0.136]) | 0.789 | 0.790 | 0.807 |
| r = 64 burst | 0.652 | 0.687 (+0.035 [+0.007,+0.066]) | 0.743 (+0.091 [+0.052,+0.128]) | 0.676 | 0.674 | 0.678 |
| r = 128 burst | 0.393 | 0.407 (+0.013 [-0.006,+0.032]) | 0.475 (+0.081 [+0.048,+0.122]) | 0.412 | 0.404 | 0.396 |
| r = 256 uniform | 0.555 | 0.561 (+0.006 [-0.015,+0.025]) | 0.707 (+0.152 [+0.134,+0.170]) | 0.571 | 0.581 | 0.584 |

Figure: `figures/ns3_fig1_timely_2s.png` (panel a normal load, panel b load sweep).

## 4. What the results say (and do not say)

1. **always_copy is the best strategy in every condition, and the risk-triggered strategies do not beat it.** It spends about 30 copies per run against 3-5 for the others. It is not an artefact of a single deadline: the normal-load ordering is the same at 1 s, 2 s and 3 s.
2. **The risk-triggered strategies improve on primary_only at normal load and light background (about +0.04 to +0.08)**, with CIs that exclude zero, for about 4 copies per run (about 12 % of the copies always_copy sends).
3. **The gain shrinks with load and is statistically indistinguishable from zero at r = 128 burst and r = 256 uniform** for LT. Under the heavy load the primary itself is lost mostly to MAC queue expiry and retry drops (IP drops per run for primary_only: 14 expired at r = 64, 37 at r = 128, 50 at r = 256), which a single extra copy cannot repair.
4. **LT is not better than the other risk-triggered strategies.** Paired LT minus better_single is -0.021 [-0.040, -0.004] at normal load and -0.033 [-0.056, -0.011] at r = 16; LT minus no_shared_relays and minus spatial_sep are within +-0.02 with CIs that include zero in every condition (`15_paired_lt_ns3.csv`). The ordering of the three diversity variants against LT is not resolved by these data, and better_single (replacement without an extra copy slot) is the strongest of the four at light load. This is not tuned; all strategies use the same configuration.
5. **The trigger is the limiting component.** For primary_only at normal load, 7.3 % of messages are flagged at risk; of the 961 primary failures in that suite only 23 % were flagged (recall 0.23). Messages that were flagged succeed on time only 0.5 % of the time (n = 222), so the flag is precise but covers a small part of the loss. The rest of the loss is concentrated where the decision information does not look: on-time delivery is 0.771 when the source already holds an AODV route, 0.658 when it does not yet (48.8 % of messages, route discovery needed), and 0.196 when no route exists in the oracle graph (5.3 % of messages). Table: `15_diagnostics_ns3.csv`.
6. **When a copy is sent it almost always works at normal load**: for LT the copy arrives on time for 100 % of the copied messages at normal load (182 messages), and 99.5 % of those messages had a late primary (rescued). Under heavy burst load the copy's own success falls (r = 64: 51 %, r = 128: 21 %).
7. At r = 16 primary_only is better than at r = 0 (paired +0.052 over 20 runs, SD 0.079). I have no explanation for this and I did not test one; treat comparisons between r = 0 and r = 16 as unresolved. Within each load level the comparison between strategies is unaffected, since all strategies see the same conditions.

## 5. Diagnostic control: does the gain come from path diversity or from bypassing AODV?

The copy is source-routed and skips ARP, route discovery and route buffering, which the primary has to go through (fairness caveat, `13_ns3_environment.md` section 4). To test whether that alone explains the gain I added one diagnostic strategy, `diag_samepath`: it uses LT's trigger and feasibility check but sends the copy along the **primary's own path** through the same raw forwarder. It is NOT one of the six strategies and is labelled `diag_` everywhere.

| Condition | LT diff vs primary_only | diag_samepath diff vs primary_only |
|---|---|---|
| normal | +0.056 [+0.041, +0.072] | +0.004 [-0.007, +0.015] |
| r = 16 burst | +0.042 [+0.007, +0.080] | -0.017 [-0.030, -0.002] |
| r = 64 burst | +0.035 [+0.007, +0.066] | +0.006 [-0.011, +0.024] |
| r = 128 burst | +0.013 [-0.005, +0.032] | -0.004 [-0.016, +0.004] |
| r = 256 uniform | +0.006 [-0.015, +0.025] | +0.005 [-0.012, +0.018] |

Reading: a raw copy on the same path as the primary gains nothing, so skipping the AODV machinery does not explain the benefit of the second copy; the benefit comes from using a different path. This is evidence for the mechanism the method is built on. It does not remove the caveat for the absolute numbers: an implementation in which the copy also had to use AODV would likely deliver the copy less often than here. The LT numbers in these diag suites are repeats of the main suites and are identical run for run (100 of 100, 120 of 120 and 40 of 40 runs matched), which also confirms determinism.

## 6. Sensitivity: stock MAC queue expiry (500 ms) vs 5 s, r = 128 burst, 10 seeds x 1 rep

| | stock 500 ms (main suite) | queue expiry 5 s |
|---|---|---|
| primary_only | 0.393 | 0.554 |
| LT diff vs primary_only | +0.013 [-0.006, +0.032] | +0.056 [+0.033, +0.079] |
| always_copy diff vs primary_only | +0.081 [+0.048, +0.122] | +0.167 [+0.128, +0.208] |
| background frames expired | 46.7 % | 2.8 % |
| background frames dropped at retry limit | 1.1 % | 15.3 % |

Reading: the stock 500 ms expiry is a large part of why the heavy-load result is flat for LT. With the expiry raised the primary is much better and LT's benefit comes back (about +0.056). I report the stock configuration as the main result (stock defaults are the point of using ns-3) and this as sensitivity; which setting is the right "heavily congested" environment is a design choice that belongs to you (see decisions below). One replicate per seed; 30 runs.

## 7. Limits

- Oracle decision information (true positions, velocities, queue lengths); the netsim round-2 findings on Hello/RREQ-based information are not re-tested here.
- 15 UAVs, one geometry and traffic pattern, calibration seeds only; no claim about the final evaluation.
- RTS/CTS on is only checked for plain AODV (`13_ns3_validation.md`, V4: worse delivery); the strategy suites were not repeated with it.
- The copy bypasses ARP/AODV (section 5). The primary is stock AODV.
- The r = 0 vs r = 16 primary_only rise is unexplained (finding 7).
- Colab: the notebook was executed end to end in a clean virtual environment on this workspace (selftest, validation, all suites in quick mode, figures); it was not run in your Colab session (sign-in required). A quick-mode run reproduced the full-suite numbers exactly for the same seeds and reps (12 of 12 runs identical).
