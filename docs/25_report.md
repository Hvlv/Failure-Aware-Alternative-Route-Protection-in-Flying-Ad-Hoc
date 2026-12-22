# docs/25 — Final independent validation of LT+E1 (VAL10)

Scope as requested: algorithm, thresholds and simulation parameters unchanged (LT = Per-Hop Survival + Deadline Feasibility + Mobility Diversity, theta_M = 1.0 s, one copy; E1 model and tau = 0.5 frozen in `docs/23_cal23.json`); sample size fixed by power analysis before any run; all seven scenarios including hl1; fresh seeds; same comparison strategies. Design written and hashed before the first run (`docs/25_design_predeclared.md`, `docs/25_freeze_manifest.json`; all hashes re-checked after the last run and the analysis: unchanged). Full tables: `docs/25_val10_results.md`, `25_val10_cells.csv`, `25_val10_mechanism.csv`; post-hoc decomposition: `docs/25_posthoc_message_level.md`.

## 1. Design as run
* **Fixed N = 43 seeds (5301–5343)**, chosen by power analysis (`docs/25_power.json`): 80% power, Holm over three contrasts (alpha 0.05/3), smallest effect of interest 2.0 points of timely share, per-seed SD of the pooled contrasts taken from TEST9 as an 80% upper confidence bound (LT 0.0336, random 0.0277, better_single 0.0388). That gave N = 33 / 23 / 43; the largest was used. No look at the data before the end, no extension, no seed replaced. Observed per-seed SDs (LT / random / better_single) were 0.0306 / 0.0296 / 0.0326: below the planning values for LT and better_single, slightly above for random (0.0277 planned); with 0.0296 the power for a 2-point effect is still about 0.98 (normal approximation).
* 7 scenarios x 8 strategies x 43 seeds = **2,408 runs, all completed, no duplicates, none repeated** (primary_only, LT, LT+E1, always_copy, no_shared_relays, spatial_sep, better_single, matched random trigger).
* Matched random trigger: per seed and scenario, probability = that seed's realised LT+E1 extra copies per eligible message. Realised budget: random minus LT+E1 = **-0.0011 copies/message** pooled (criterion |d| <= 0.015: met).
* Scenario verification (pre-declared criteria, on this run's primary_only runs): all passed (zone8 true queue >= 3 on 25% of routes; hm link-change x1.82, RERR x1.64; hl1 RREQ x1.66, RERR x1.86; nohello x1.88 / x2.15; mf96 and mf144 queue share x9.2 and x20.6, primary-only timely -6.8 and -17.6 points). As in TEST9, hl1 produces more AODV control traffic but a *higher* primary-only timely share (0.794 vs 0.735): it is an AODV-churn scenario, not a harder one.

## 2. Pre-declared outcome: LT+E1 is validated
| confirmatory contrast (mean over the 7 scenarios, per-seed paired) | d timely share | 95% CI | Holm p | verdict |
|---|---|---|---|---|
| LT+E1 - matched random trigger | **+0.0258** | [+0.0170, +0.0345] | 0.0001 | supported |
| LT+E1 - better_single | **+0.0281** | [+0.0189, +0.0381] | 0.0001 | supported |
| LT+E1 - LT | **+0.0336** | [+0.0248, +0.0429] | 0.0001 | supported |

By the rule fixed in advance ("validated" iff all three are supported) the outcome is **validated**. The direction was positive in all seven scenarios for all three contrasts (point estimates +0.1 to +5.3 points), but this is a description, not a test, because the scenarios are not independent conditions. The pooled number answers "average effect over this suite of seven conditions", not "effect in any one deployment".

Compared with TEST9 (20 seeds, same design, different seeds) the pooled estimates were +2.2 / +1.8 / +2.2 points and are now +2.6 / +2.8 / +3.4. The CIs overlap; TEST9 estimates were the ones used to set the design, so VAL10 is the unbiased one.

Secondary pooled family (Holm over 4): LT+E1 beats primary_only (+7.2 points, [+5.8, +8.6]), no_shared_relays (+3.0) and spatial_sep (+3.6). **always_copy is better than LT+E1 by 1.2 points pooled** (LT+E1 - AC = -0.0124 [-0.0233, -0.0018], Holm 0.031), at 0.50 vs 0.13 copies per message, so LT+E1 is not as good as always copying on delivery; it is better only in mf144 (+6.6 points, supported), where always_copy collapses the primary traffic.

## 3. Better Single, replication overhead, matched random (the three points asked for)
**Better Single.** Pooled +2.81 points for LT+E1 [+1.89, +3.81]. Per scenario the difference is positive in all seven (+1.3 to +4.6) but supported after Holm (21 tests) only in zone8 (+4.6, Holm 0.0034). In the docs/20 final evaluation better_single was nominally ahead of plain LT in all four workloads without significance; here LT with the E1 trigger passes better_single by about 3 points on average, so the earlier ordering of plain LT and better_single should not be read as a general ranking of single-path switching over replication. Cost: LT+E1 sends 0.133 more copies per message and +2.27 s of total airtime per run (+15%; CI [+1.92, +2.62]) than better_single. Timely gain per +0.01 copies/message = 0.21 points.

**Replication overhead (pooled).**
| strategy | timely | copies/msg | copy airtime s/run | total airtime s/run |
|---|---|---|---|---|
| primary_only | 0.674 | 0 | 0 | 14.1 |
| LT | 0.712 | 0.047 | 0.72 | 15.1 |
| LT+E1 | 0.746 | 0.133 | 2.72 | 17.0 |
| matched random | 0.720 | 0.132 | 2.28 | 16.4 |
| always_copy | 0.758 | 0.499 | 7.24 | 21.2 |
| better_single | 0.718 | 0 | 1.00 | 14.7 |
LT+E1 over LT costs +0.086 copies/message and +1.84 s total airtime per run for +3.4 points (0.39 points per +0.01 copies). Against the matched random trigger LT+E1 uses the same number of copies but +0.44 s more copy airtime per run (+0.56 s total, CI [+0.32, +0.82]): E1 selects messages that need longer or more loaded backups, so the equal-copy comparison is not an equal-airtime comparison; this is a cost of the E1 choice that is reported, not removed.

**Matched random trigger.** +2.58 points at equal copies. Significant per scenario (Holm 21) only at mf96 (+5.3) and mf144 (+4.1); hl1 +2.0, zone8 +1.9, base +2.2, hm +2.5 not supported individually; **nohello +0.1: no benefit beyond random** (raw p 0.96).

## 4. Why: message-level evidence
Timely share = primary-path timely share + rescues per message (primary missed, copy timely), an exact identity. Pooled over the seven scenarios, LT+E1 minus matched random = +2.58 = **+2.29 from more rescues** + 0.29 from the primary path; LT+E1 minus LT = +3.37 = **+4.70 rescues, -1.34 primary path**; minus primary_only = +7.16 = +8.65 rescues, -1.48 primary path (from the pre-declared table 6e, arithmetic only).
* **E1 ranks failures well.** On the eligible messages (feasible backup, not flagged by LT) AUC is 0.83–0.89 in all seven scenarios (model unchanged; fitted on 6 other seeds). E1 extra copies go to messages whose primary then misses in 44–87% of cases (random extras: 15–46%); recall among eligible misses 39–56%, false-positive rate 5.7–10.5%.
* **Extra-trigger rescues per message: E1 exceeds random by +1.6 to +3.3 per 100 messages in every scenario**, paired CIs exclude 0 in all seven (post-hoc diagnostic). This is the mechanism behind the matched-random result.
* **Where the gain sits** (post-hoc decomposition, `25_posthoc_message_level.md`, same messages in every strategy): the 8.5% of messages that receive an E1-only copy have timely rate 0.90 under LT+E1 against 0.54 (random), 0.46 (better_single), 0.47 (LT) for the same messages; they contribute +3.1 / +3.8 / +3.7 points. Messages with an LT-trigger copy contribute +0.6 against all three (a copy beats replacing the route: 0.92 vs 0.80). The 87% of messages with no copy lose 0.9–1.5 points (extra load on the primary traffic). That is why better_single, which can only swap routes for messages LT flags, cannot reach the E1-flagged messages.
* **Externality and congestion.** Primary-path timely share falls versus primary_only by 4.0 (mf96) and 4.7 points (mf144) under LT+E1 (CIs exclude 0), by 6.3 and 6.4 under random and by 15.7 and 17.5 under always_copy; for LT+E1 and random the changes in the other five scenarios are within the CIs (always_copy: -5.5 at zone8 and -4.0 at hl1 also exclude 0). At mf96/mf144 LT+E1 loses less on the primary path than random, which is part of its advantage there.
* **Ceiling.** 51–58% of primary misses have no feasible backup at all (copy impossible); LT+E1 rescues 20–34% of all misses. Of all failure causes, mobility losses and no-route losses are rescued (25–51% of lost_mobility, 23–36% of lost_noroute); AODV routing losses (lost_routing) and long pre-MAC waits are mostly unreachable (58–74% / 68–94% without any feasible backup).
* **hl1.** The effect is the same sign as the other scenarios (+2.0 vs random, +2.4 vs better_single, +2.1 vs LT; none supported after Holm; raw p 0.044 / 0.114 / 0.027). In TEST9 hl1 was -0.9 vs LT. The 3-point swing between the two experiments is about 1.8 standard errors of the difference (per-seed SD about 0.06; 20 and 43 seeds): compatible with sampling noise, which is not proof of it; neither result supports a hl1-specific effect, and neither excludes one. E1's precision is lowest in hl1 and nohello (0.47, 0.44): about half of E1 copies are unnecessary there.
* Cell-level Spearman correlations (301 cells, exploratory) do not explain the scenario differences of the gain over random (all |rho| < 0.09, p > 0.13).

## 5. Deviations and limits (all disclosed)
* Section 6f of `25_val10_results.md` has a stale heading ("over 20 seeds"); its numbers are over the 43 seeds. The post-hoc decomposition (`analysis25_posthoc.py`) was written after the confirmatory result was seen and is descriptive.
* A MATLAB port of the decision layer was prepared during the run on CPU left free; it changed no frozen file and no result. **Update 2026-12-20: MATLAB migration was cancelled; the port is archived in `archive/unused_matlab_port/` and Python + ns-3 (Google Colab) is the final environment (`docs/26_reproduction_guide.md`).**
* "No feasible backup" is not logged for LT rows; always_copy's feasibility test lacks the A_M threshold (comparison of its no-backup share with E1/random rows is approximate).
* Power: 43 seeds resolve pooled effects of about 2 points; per-scenario tests (half-width 1.5–2.4 points) cannot confirm effects below about 4 points, so every "not supported" per-scenario result is "not resolved", not "no effect".
* Single simulator (ns-3.44, AODV, 802.11b), 15 UAVs, one fixed gateway, Gauss-Markov mobility, E1 fitted on 6 development seeds of this simulator; the design (effect size, SD) was chosen from TEST9.
