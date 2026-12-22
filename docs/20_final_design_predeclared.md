# docs/20 — Final evaluation: frozen method and pre-declared design

Written and frozen before any run on the final seeds. Status at the time of writing: the method has not been tuned on seeds 1001–1030; no run on those seeds exists (`runs/ns3_20_final` is created only by the frozen suite).

## 1. Research question (unchanged)
Does a **deadline-feasible, mobility-diverse, selective second copy** (the LT rule: send one backup copy only when the primary is predicted to fail, the backup is predicted to survive hop by hop and arrive before the deadline, and the backup gains at least θ_M = 1 s of predicted lifetime over the primary) improve on-time delivery of messages in a FANET at a limited communication cost, compared with sending no copy, always sending a copy, and the other path-selection rules?

## 2. What is frozen
* The method: `fanet/*.py` (strategies, prediction, graph, information, configuration) and the ns-3 driver and C++ layer (`ns3env/ns3strat.py`, `fanet_ns3.hpp`, `srfwd.hpp`, `pools.py`, `lt2.py`, `adm17.py`, `admission.py`, `fanet_ns3.py`) as hashed in `docs/20_freeze_manifest.json`. θ_M = 1 s (a pilot value, **not tuned**), link-lifetime cap 30 s, 2 s deadline, constant-velocity prediction, risk trigger without guard margin, hop-delay model "backlog": unchanged from docs/16–19. The extended triggers of docs/18 and the feasibility variants of docs/19 are exploratory and are **not** part of the final evaluation.
* The suite (`suite20.py`) and the analysis script (`analysis20.py`), also hashed. A change to any hashed file after the freeze makes the suite refuse to run.
* The final seeds 1001–1030 can only be opened with the token written by `tools/freeze_final.py`.

## 3. Evaluation conditions (identical for all compared strategies)
* **Strategies (6, the original set):** `primary_only` (PO), `lifetime_rule` (LT, the proposed method), `always_copy` (AC), `no_shared_relays` (NSR), `spatial_sep` (SS), `better_single` (BS; replaces the primary instead of copying).
* **Workloads:** `single` (the original single-stream normal-load setting, 61 messages per run), `mf24`, `mf96`, `mf144` (8 or 12 fixed flows, 24/96/144 messages per second in total, 30 s; copies are the only extra load, so congestion is self-induced).
* **Information model:** **local** (primary): reports of 48 B every 2 s, own state exact, σ_pos = 3 m, own AODV next hop, report airtime counted in all overhead figures; **oracle** (secondary): exact state of all UAVs.
* **Seeds:** 1001–1030 (30). **Replicates:** local information 3 per seed (0, 1, 2); oracle information 1 per seed (replicate 0). Replicates differ only in MAC randomness; the unit of analysis is the seed (mean over its replicates). Every strategy gets the same seeds, workloads and replicate counts within an information model.
* Runs: 30 seeds × 4 workloads × 6 strategies × (3 + 1) = 2,880.
* Simulator and environment as in `docs/13_ns3_environment.md`: 15 UAVs in 700 × 700 × 150 m, Gauss–Markov mobility, 802.11b ad hoc, stock AODV (RFC 3561), 5 s warm-up, primary = UDP over AODV, extra copy = source-routed raw frames.

## 4. Metrics
2 s on-time delivery (primary endpoint); 1 s and 3 s on-time (secondary); primary-path on-time; copies per message; copy hops per message; replaced messages per message (BS); PHY transmissions per message (including retries, ACK, control, reports); airtime per message; observed rescues (copy on time, primary not, same run); unnecessary copies (copy sent, primary on time anyway); backup failures (copy sent, copy missed the deadline). Rescue figures are observed outcomes, not counterfactuals.

## 5. Tests (fixed in advance)
* **Primary family:** LT minus each of the other five strategies, on 2 s on-time, local information, for each of the four workloads: **20 tests, Holm-adjusted**. Statistic: mean of the 30 per-seed paired differences; two-sided paired sign-flip permutation test (20,000), paired bootstrap 95 % CI (10,000), t-test and Wilcoxon as robustness checks. Overlap of marginal intervals is not used.
* **Secondary (unadjusted, descriptive):** the same contrasts under oracle information (replicate 0), and for the 1 s and 3 s deadlines under local information. All overhead metrics are reported with paired differences. No test of "equivalence" is performed; a non-significant difference is **not** read as equivalence and CIs are reported.
* **Reading rules:** "LT is better than X on on-time" only if Holm p < 0.05, the paired CI excludes zero, and the difference is positive; the mirror image for "worse". Otherwise "no difference demonstrated, CI = …". A statement that LT is cheaper than X is made only from the copy and transmission contrasts with CIs. No improvement is attributed to an individual component (trigger, per-hop survival, mobility-advantage gate, path choice) in this evaluation, because it contains no ablation; the only component statement carried over is the docs/19 one, which is exploratory.
* The final results are reported exactly as obtained, in a separate section from all exploratory results (docs/07–19).

## 6. One-shot rule
The final suite is run once. It is resumable (finished jobs are not repeated); a crash is resumed, not re-run with changes. Any deviation is logged in the final report.

## 7. Freeze log (pre-run)
* First freeze attempt (token b39c…) was followed by a launch of the final suite that stopped within seconds, **before any final-seed simulation had run** (0 result rows): the older hard guard in `ns3strat.run_one` (`assert seed not in FORBIDDEN`) rejected the seeds although the token was valid. The guard line was changed to `assert seed not in FORBIDDEN or pools.final_unlocked()`; no method code, parameter or strategy was touched. The lock and manifest were then rewritten (second freeze) and `runs/ns3_20_final/` emptied of its two zero-byte worker files. Regression (selftest, 13/9/26 checks, seed-7 identity) is re-run after this edit and before the second freeze.
