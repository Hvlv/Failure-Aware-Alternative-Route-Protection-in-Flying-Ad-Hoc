# Index of all investigations (docs/01-25), including negative and inconclusive results

Purpose: one place for the paper's "what was tried, what failed, and why" record. Every statement below is taken from the stage's own report (path given); numbers are not re-estimated here. Status words: **supported** = passed the stage's pre-declared rule; **not supported / not demonstrated** = did not pass (non-significance is not equivalence); **exploratory** = no pre-declared confirmatory rule. Older documents (docs/02, 06-08, 11, 14, 17, 20) mention a planned MATLAB migration: that plan was **cancelled on 2026-12-20**; those sentences are historical.

Seed pools (never reused): calibration 1-10; regression 9001+; diagnostic 5001-5100; final evaluation of docs/20: 1001-1030; 5101-5170 (docs/22); 5171-5176, 5181-5200, 5211-5230 (docs/23); 5231-5250 (docs/24); 5301-5343 (docs/25).

## A. Environment, literature and first prototype (exploratory; calibration seeds 1-10)
| docs | content | outcome / what it taught |
|---|---|---|
| 01, 12 | literature investigation and literature-first review | Published FANET work treats a second copy as paid airtime with modest gains; closest prior work Predictive-Q-Dual (reliability-triggered single split). Papers cited from abstracts only are marked "(not read in full)". |
| 02, 03, 04 | framework stages, research questions, parameter register | Design of the experiments before running; every parameter tagged [LIT]/[CAL]/[IMPL]. |
| 07, 11 | Python simulator results (exploratory) | Stress-design tie-break confound found and fixed; control packets on the channel, queue information, replica timing and MAC sensitivity explored. Status stayed exploratory. |
| 08, 09, 10 | module reconciliation, MAC verification, control plane | No collision-free "Module 8" existed; MAC/radio values confirmed from two published papers (802.11-2020 text not read); control packets modelled on the shared channel. |
| 13 | ns-3.44 environment and validation (`ns3env/selftest.py`) | Decode range, MAC delay vs analytic DCF, determinism validated independently of the method; ns-3 became the reference simulator. |
| 15 | six original strategies on ns-3 (calibration seeds) | Baseline results in the validated environment; final seeds not run. |
| 16 | novelty reassessment | The six-element admission rule is not novel as a concept (RAPID principle, deadline-constrained replication); a narrower gap remained (conditional backup success under load, stock MAC and AODV). Proof of concept did not support replacing LT at LT's own budget. |

## B. Diagnosis and negative results on diagnostic seeds
| docs | question | outcome |
|---|---|---|
| 17 | Why does LT not outperform? (eight diagnostic items) | Diagnostic only, no contribution claimed. Causes of failure and their correlation between primary and backup; LT stayed the baseline. |
| 18 | Does local AODV state improve LT's trigger? Is theta_M = 1 s harmful? (TEST2, 30 seeds) | **Nothing supported** (Holm). theta_M = 1 s rejects some useful backups but few; AODV route-error and route-age features carried no usable information; recommendation: keep LT, report as negative/inconclusive. |
| 19 | Ablation: Per-Hop Survival vs whole-route lifetime for backup feasibility | Arms not separable in this setup (the same decisions in almost all cases); documented as such. |
| 20 | Final evaluation of LT (frozen, seeds 1001-1030, exactly as obtained) | LT improved on primary_only by about +3.3 to +5.5 points; one mf24 contrast was Holm 0.053 (not supported); LT vs better_single unresolved. |
| 21 | Per-message traces: where primary messages stop (descriptive) | Dominant failures: link broken by motion and AODV routing failure at a relay; many failures have no feasible backup. |
| 22 | Attempts to solve problems found in 17-21 (fresh seeds 5101-5170) | Relay-state report: +0.02 to +0.03 on-time over LT but **not demonstrated** (smallest Holm p 0.14) and not better than a random flag at equal budget; a controlled relay-failure scenario by AODV timer changes **failed** (fault injection not built); 86 % of no-route failures had a physical path. |

## C. Delay-prediction model and LT+E1
| docs | question | outcome |
|---|---|---|
| 23 | Does a better delay predictor help LT? (FIT5 development; TEST7 validation 5181-5200; TEST8 integration 5211-5230) | Maximum-prediction problem is not mainly queue/service time (most misses are losses). EED/EWMA service-time estimation removes bias but gives no absolute-error (MAE) gain. **E1 miss-probability model validated** (AUC higher than the delay score in 6 of 6 scenarios, +0.025 to +0.077). Integration TEST8: LT+E1 vs LT not supported (Holm 0.20 / 0.054); vs matched random supported only in zone8 (Holm 0.017). Per-Hop vs whole-route-T never disagree with measured delays. |
| 24 | Is the LT+E1 benefit reliable? (TEST9, seeds 5231-5250, 7 scenarios, 14 pre-declared tests) | Small, positive on average, not established scenario by scenario: **one of 14** tests supported (LT+E1 over matched random at mf96, +5.4 points, Holm 0.0049); pooled gain over LT about +2.2 points. Novelty search limited (`docs/24_novelty.md`). |
| 25 | Final independent validation VAL10 (seeds 5301-5343, N = 43 fixed by power analysis, 7 scenarios incl. hl1, 8 strategies, 2,408 runs, no extension) | **Pre-declared outcome: validated.** Pooled LT+E1 - RND +2.58 points [+1.70, +3.45]; - better_single +2.81; - LT +3.36 (all Holm 0.0001); budget match -0.0011 copies/message; always_copy +1.2 points better pooled at 3.8x copies and worse at mf144; hl1 +2.0 vs RND not significant; nohello +0.1 vs RND. Reports: `25_report.md`, `25_final_study.md`, `25_val10_results.md`, `25_posthoc_message_level.md`. |

## D. Unsuccessful or limiting results to state in the paper
1. No per-scenario confirmation of LT+E1 in TEST9; VAL10 supports the pooled effect only.
2. LT's AODV-state trigger and theta_M = 0 (docs/18) and the relay-state report (docs/22) were not demonstrated.
3. Per-Hop Survival could not be separated from whole-route lifetime (docs/19, docs/23): the two coincide when measured delays are used.
4. Service-time predictors (EED/EWMA) reduce bias but not absolute delay error (docs/23).
5. The controlled relay-failure scenario failed (docs/22).
6. Roughly half of primary misses have no feasible backup under the rule's own conditions (docs/21, 25); results depend on the information model (reports every 2 s, 3 m noise; oracle information gave 1.5-3.9 times larger LT benefit, docs/20).
7. always_copy still delivers 1.2 points more on average in VAL10 (at 3.8 times the copies); the contribution is cost-efficiency, not maximum delivery.
8. Not done: component ablation of LT+E1 in the final evaluation, scales beyond 15 UAVs, hardware experiments. The mechanism sections of docs/25 were written after the results were seen (descriptive).
9. Literature caveats: Laidig 2025 was not read in full (no reference found in the project files) and Spyropoulos et al. 2008 (ToN, the source of the Lemma 5.1 citation) was not read in full; Spyropoulos 2005 (Spray and Wait) was read in full on 2026-12-20. Islam et al. 2010 was read in full on 2026-12-20 (`23_literature_extraction.md` section 4 corrected; it is a static-mesh routing-metric paper with no delay-prediction-accuracy evaluation).

## E. How to re-run each stage
| stage | command / driver | data kept |
|---|---|---|
| docs/25 (final) | notebook `FANET_LT_E1_Reproduction.ipynb` (modes A-D), or `cd ns3env/exp23 && python suite25.py --stage 1 --workers 2` then `--stage 2`, then `python analysis25.py` | `runs/ns3_25_val10` (summary 67 MB gz; raw logs 600 MB) |
| docs/24 | `ns3env/exp23/suite24.py`, `analysis24.py` | summary tables `docs/24_*.csv` / `.md`; raw runs not packaged |
| docs/23 | design files `23_design_*.md` give seeds and scenarios; **the stage commands were run interactively and no consolidated driver exists** (the code that was run is `ns3env/exp23/suite23.py`, `suite23lt.py`, `analysis23_*.py`) | tables `docs/23_*` |
| docs/22 | `ns3env/exp22/suite22.py`, `analysis22_*.py`; design `22_design_predeclared.md` | tables `docs/22_*.csv` |
| docs/20 | `ns3env/suite20.py` with the FINAL_LOCK token; notebook `FANET_NS3_Colab.ipynb` | `docs/20_*.csv` |
| docs/19, 18, 17 | `ns3env/suite19.py` via `ns3env/run_abl19.sh`; `suite18.py` via `run_test2.sh`, `run_test2b.sh`; `suite17.py` via `run_test_phase.sh` (interpreter via the `PY` variable) | `docs/19_*`, `18_*`, `17_*` tables; raw runs (about 12 GB) not packaged |
| docs/13, 15 | `ns3env/selftest.py`, `ns3env/val_*.py` | `docs/13_*`, `15_*` |
The 16 GB of raw runs of the earlier stages are kept only on the original workspace; they were not transferable to Drive from the chat. The derived tables listed above are in the package.
