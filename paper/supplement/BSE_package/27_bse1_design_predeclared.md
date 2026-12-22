# docs/27 BS+E1: pre-declared design (written and hashed BEFORE any run of the BSE pool)

Date written: 2026-12-20, after VAL10 (docs/25) and after the review point "is the benefit due to duplication or to replacing the primary under the same trigger?". Nothing about LT+E1, E1 (`docs/23_cal23.json`) or tau = 0.5 is changed. This is an additional, independent experiment; it is not part of the VAL10 confirmatory family and does not re-open it.

## Question
Under an identical trigger (LT risk flag OR frozen E1 miss probability >= 0.5), identical candidate generation, feasibility gates (survival, deadline, A_M >= 1 s) and identical backup selection, does sending the backup **in addition** to the primary (LT+E1) deliver more messages within 2 s than sending it **instead of** the primary (BS+E1)?

## Strategies (all other settings as in docs/25)
* `lt23:E1@0.5` = LT+E1, reference, code unchanged (identity with the stored VAL10 run checked: `ns3env/exp23/test26.py`).
* `lt23:BSE1@0.5` = BS+E1: same decision as LT+E1; for a triggered message with a feasible backup the primary is not sent and the backup is sent source-routed (implemented by `ns3env/exp23/strat26.py`, which patches two lines of `strat23.py` in memory; `strat23.py` is untouched).
* `better_single` = BS (LT trigger only, replacement, A_M > 0), unchanged.

## Data
Seeds 5401-5443 (43, disjoint from every earlier pool; same N as VAL10 for comparability, not a new power analysis). Seven VAL10 scenarios; one run per cell; `suite26.py`. Output `runs/ns3_27_bse1`. Total 903 runs. No seed is added or dropped after the results are seen; failed runs are re-run, not replaced.

## Analysis (fixed; `ns3env/exp23/analysis26.py`)
Unit = seed; per-seed value = mean over the 7 scenarios of the cell difference (equal scenario weights); paired sign-flip permutation (20,000), paired bootstrap 95% CI (10,000), Holm within family.
* **Primary:** LT+E1 - BS+E1, timely delivery, pooled. Supported (LT+E1 better) only if p < 0.05 and CI > 0; supported (BS+E1 better) only if p < 0.05 and CI < 0; otherwise inconclusive. Non-significance is not read as equivalence.
* **Secondary (Holm over 2):** BS+E1 - BS (effect of the E1 trigger on replacement); LT+E1 - BS (VAL10 contrast on fresh seeds).
* **Exploratory:** per-scenario LT+E1 - BS+E1 (Holm over 7); costs: extra copies, replacements, source-routed airtime, accounted airtime.

## Reporting rule
Reported exactly as obtained and carried into the paper whichever direction it has. If BS+E1 matches or exceeds LT+E1, the paper's contribution statement is changed accordingly (duplication is not shown to be necessary). Limits stated in advance: simulation only; one forwarding method for the replacement (source route, outside AODV); the experiment cannot separate the effect of bypassing AODV route discovery from the effect of path choice because both BS+E1 and LT+E1 share it.

## Amendment A1 (written after the primary BS+E1 result was known; before any BS+RND run)
Result that prompted it: LT+E1 - BS+E1 = -1.17 points [-1.86, -0.43] (replacement better). The question left open is whether E1's selection adds value under replacement or whether BS+E1 simply replaces more messages than BS. Control added (exploratory, not part of the pre-declared families): `lt23:BSRND@p` = BS+RND, same as BS+E1 but the trigger is replaced by a random draw over the same eligible messages (eligible = feasible backup and no LT flag), with p set per (scenario, seed) to the realised E1-triggered replacement rate of that seed's BS+E1 run (stage 2 of `suite26.py`, same seeds 5401-5443, 301 runs). Analysis added to `analysis26.py` (section 6, appended after the earlier sections, which are unchanged): BS+E1 - BS+RND and LT+E1 - BS+RND, Holm over 2, same reading rule. Pre-amendment hashes of strat26.py, suite26.py, analysis26.py are in `docs/27_freeze_manifest.json` (key `pre_A1`). BSE1 and E1 code paths are unchanged (the identity test is re-run).
