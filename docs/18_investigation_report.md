# docs/18 — Improving LT's risk trigger with local AODV state, and testing the 1 s mobility threshold

Scope (as instructed): Deadline Feasibility and Mobility Diversity stay exactly as in the original method; one copy only. The only things studied are (a) adding **locally available AODV routing information** to LT's risk trigger and (b) the mobility-advantage threshold θ_M = 1 s. The two components are tested separately and together. No new research direction is introduced. Design, pools and amendments are in `docs/18_design_predeclared.md` (written before any TEST2 seed was run; amendments A1–A3 are listed there and in section 6 below).

## 0. Result in six lines

1. **Nothing is supported.** Under the pre-declared rule (Holm-adjusted p < 0.05, positive difference, and a positive matched-random control), neither the AODV-state trigger, nor θ_M = 0, nor both together beats the original LT on mf24, mf96 or mf144 (30 paired seeds).
2. **The information exists, the net gain is small.** The kept feature (own route to the gateway absent, DOWN or in discovery, "D") flags 12.9 % of messages with P(primary misses) = 0.76 (0.44 overall). Copies it triggers rescue 0.42–0.55 of the time versus 0.16–0.33 for random flags with the same copy budget. The resulting on-time gain over a matched random flag is between −0.01 and +0.02 on the congested workloads, below what 30 seeds can resolve at one replicate.
3. **θ_M = 1 s does reject useful backups**, but few. Backups with A_M < 1 s still rescue 0.22–0.32 of the messages the primary almost surely loses (0.96–0.97), and about 14 % of LT-flagged messages are in that group. Dropping the gate adds only 0.004–0.015 copies per message and changes on-time by −0.006 to +0.010 (3-replicate means); mf144 is the only cell that comes close (+0.0103, unadjusted p 0.0097, Holm 0.088).
4. **Route errors (E) and route age (Y) carry no usable information** in this setup. E adds many copies with no rescue advantage and lowers on-time on mf144 (−0.026, p 0.02, unadjusted). The route-lifetime feature (O) almost never fires, because AODV refreshes a route's lifetime on use.
5. **In the uncongested single-stream setting (secondary, not in the Holm family)** the trigger gives a large raw gain over LT (+0.070 on-time) with 0.195 more copies per message; against a random flag with the same copy count the gain is +0.027 (unadjusted p 0.009).
6. **Recommendation for the submission:** keep LT as originally defined (θ_M = 1 s, kinematic trigger) as the method, and report this study as a documented, honest negative/inconclusive result with the D-flag and θ_M sensitivity as an appendix. Do not claim an improvement.

All numbers below come from `runs/ns3_18_fit2` and `runs/ns3_18_test2` through `ns3env/analysis18.py` and `ns3env/fit18.py` (CSVs `docs/18_*.csv`), except where marked "hand arithmetic".

## 1. Setup and parameter sources

* Simulator and workloads as in docs/16–17: ns-3.44, 15 UAVs, stock AODV, source-routed second copy over raw 802.11 frames, deadline 2 s, multi-flow workloads mf24 / mf96 / mf144 (30 s) and the original single-stream workload `single`.
* **Information mode: local only** (no oracle). Each UAV knows its own state exactly, other UAVs' states from flooded 48-byte reports every 2 s (σ_pos = 3 m [IMPL]); report airtime is counted in all overhead figures. The new features read only the source UAV's own AODV table and RERRs it received.
* Seeds: **FIT2 = 5031–5040** (feature study, calibration, control probabilities), **TEST2 = 5041–5070** (evaluated once, 30 seeds). Calibration (1–10), regression (9001+), final evaluation (1001–1030) and the already consumed DIAG pool (5001–5030) were not touched; the code refuses them.
* Parameter tags: θ_M = 1 s [CAL, pilot, unchanged]; D definition [IMPL]; E window w = 1 s and Y age τ = 0.5 s [CAL on FIT2, highest-precision grid values]; O threshold not used (never fires) ; AODV timers [LIT] (RFC 3561 defaults used by ns-3); polling interval 0.25 s [IMPL]; random-control probabilities [CAL on FIT2].
* Identity checks: with the original trigger and θ_M = 1 s the new policy (`lt2:th1:none`) reproduces `lifetime_rule` message for message (seed 5031, `single` and mf24), and turning the read-only AODV watch on or off changes nothing.

Variants (all use the original `choose()` for feasibility, hop survival, largest-A_M selection):

| label | risk trigger | θ_M |
|---|---|---|
| LT | original kinematic lifetime | 1 s |
| TH0 | original | 0 (threshold removed) |
| TH05 | original | 0.5 s (dose point) |
| TRIG | original OR D | 1 s |
| BOTH | original OR D | 0 |
| E, Y | original OR E (w = 1 s) / OR Y (τ = 0.5 s) | 1 s |
| R1b, R2b | original OR random flag, probability matched to the copies made by TRIG / BOTH on FIT2 | 1 s / 0 |

## 2. FIT2: which local AODV feature carries information (10 seeds × 4 workloads)

Feature occurrence (`docs/18_fit2_feature_occurrence.csv`): P(primary misses) over all 79,810 flagged-or-not messages is 0.441. D fires on 12.9 % of messages with P(miss | D) = 0.761. E (RERR about the gateway, or own route left UP, within 1 s) fires on 32 % with P(miss) = 0.476; Y (route changed < 0.5 s ago) on 13 % with 0.446; O on 0.02 %.

The first calibration rule (marginal precision ≥ 0.5) kept nothing, because under local information the prior probability that an added copy rescues a message is only ≈ 0.3. Amendment A1 (made before any TEST2 seed was run) replaced it with a **lift rule**: keep a feature if the rescue rate of its marginal copies is ≥ 1.25× that of a random added copy (n ≥ 100). Result (`docs/18_fit2_calibration.csv`): D lift 1.40 (6,302 copies, rescue 0.412 versus base 0.295); E 1.02–1.06; Y ≤ 1.11; O fires 4–22 times. **Only D is kept** (trigger "T" = D). E and Y were still run as single-feature tests on TEST2 so that "route errors" and "route age" are investigated, not assumed useless.

## 3. θ_M counterfactual (FIT2, θ = 0 all-copy run, LT-flagged messages)

`docs/18_fit2_theta_counterfactual.csv`. For messages LT flags, grouped by the A_M of the best feasible backup:

| A_M of best backup | n | rescue rate | P(primary missed) |
|---|---|---|---|
| [0, 0.5) s | 275 | 0.225 | 0.96 |
| [0.5, 1) s | 332 | 0.316 | 0.97 |
| [1, 2) s | 730 | 0.419 | 0.96 |
| [2, 4) s | 1279 | 0.539 | 0.97 |
| ≥ 4 s | 1787 | 0.499 | 0.97 |

Backups below 1 s (607 of 4,383 flagged messages, ≈ 14 %) are clearly worse than those above, but they still rescue 0.23–0.32 of messages that the primary almost surely loses, which is about the rescue rate of a random added copy (0.295). So the gate is not clearly "selecting better than random" for those messages, and it is not clearly harmless either. This is an observational split of a θ = 0 run.

## 4. TEST2: factorial result on fresh seeds

Unit = seed, 30 paired differences; two-sided paired sign-flip permutation test (20,000), paired bootstrap 95 % CI (10,000), t-test and Wilcoxon as robustness; Holm over the pre-declared families. No conclusion rests on overlapping marginal CIs. Permutation p-values are Monte-Carlo and vary by about ±0.003 between runs. `docs/18_test2_*.csv` hold the rep-0 analysis; `*_reps.csv` the 3-replicate analysis.

### 4.1 Main contrasts against original LT (primary analysis = replicate 0, 30 seeds; Holm over 9)

On-time delivery difference (variant − LT), with 95 % paired-bootstrap CI and extra copies per message:

| workload | TRIG (D only) | TH0 (no θ gate) | BOTH |
|---|---|---|---|
| mf24 | −0.012 [−0.049, +0.021], p 0.53, +0.024 copies | −0.009 [−0.024, +0.003], p 0.24, +0.006 | +0.013 [−0.013, +0.037], p 0.33, +0.056 |
| mf96 | +0.004 [−0.032, +0.041], p 0.85, +0.034 | +0.002 [−0.022, +0.022], p 0.88, +0.006 | +0.021 [−0.016, +0.058], p 0.30, +0.086 |
| mf144 | +0.007 [−0.013, +0.027], p 0.52, +0.052 | +0.012 [−0.004, +0.029], p 0.16, +0.018 | +0.014 [−0.004, +0.033], p 0.15, +0.104 |

All Holm-adjusted p = 1.0. Primary-path on-time falls by up to 0.036 (BOTH, mf144) in the variants that add copies (the extra copies compete with the primary stream for airtime), most strongly in BOTH.

### 4.2 Replicates (amendment A2: MAC-noise replicates 0–2 averaged per seed; Holm over 9)

| workload | TRIG | TH0 | BOTH |
|---|---|---|---|
| mf24 | −0.008 [−0.027, +0.009], p 0.40 | −0.006 [−0.016, +0.002], p 0.19 | +0.016 [−0.000, +0.031], p 0.060 (Holm 0.42) |
| mf96 | −0.008 [−0.025, +0.010], p 0.39 | +0.004 [−0.005, +0.013], p 0.38 | +0.007 [−0.015, +0.028], p 0.57 |
| mf144 | +0.005 [−0.008, +0.019], p 0.49 | **+0.010 [+0.003, +0.018], p 0.0097 (Holm 0.088)**, +0.015 copies | **+0.015 [+0.003, +0.028], p 0.023 (Holm 0.18)**, +0.116 copies |

The smallest Holm-adjusted p over the nine tests is 0.088. By the pre-declared rule none is supported. Replicates lowered the standard error of a paired difference to about 0.004–0.009 (from about 0.01–0.02; hand arithmetic from the CI widths), so effects of about 0.01–0.025 are now resolvable, and only θ = 0 at mf144 approaches that.

### 4.3 Does the information help? Triggered copies against random flags with the same copy budget

Corrected random controls R1b/R2b (amendment A3) make the same number of extra copies as TRIG/BOTH (Δcopies −0.028…+0.010 per message; Δcopy hops −0.04…+0.07 on the multi-flow workloads). Difference (variant − matched random), replicate 0, Holm over 6:

| workload | TRIG − R1b | BOTH − R2b |
|---|---|---|
| mf24 | −0.004 [−0.038, +0.026], p 0.82 | +0.025 [−0.001, +0.051], p 0.071 (Holm 0.43) |
| mf96 | −0.002 [−0.032, +0.028], p 0.89 | +0.011 [−0.017, +0.039], p 0.45 |
| mf144 | −0.001 [−0.025, +0.023], p 0.95 | +0.018 [−0.003, +0.041], p 0.13 (Holm 0.65) |

3-replicate means: TRIG − R1b = −0.006 / −0.013 / +0.009 and BOTH − R2b = +0.015 / −0.003 / +0.014 (mf24 / mf96 / mf144; smallest Holm p 0.117, BOTH − R2b at mf144, raw p 0.0195). The first controls (R1/R2) made 1.7× the total copies of TRIG/BOTH at mf96 and mf144 (about 2.4× the extra copies at mf96) and are reported unadjusted in `docs/18_test2_contrasts.csv` for transparency only.

**Mechanism** (`docs/18_test2_mechanism.csv`, 3-replicate): copies triggered by D rescue 0.42 (mf24), 0.52 (mf96), 0.55 (mf144) of their messages, against 0.16, 0.25, 0.33 for R1b. The trigger therefore picks messages whose primary really fails more often, as FIT2 predicted, but each such rescue only changes the on-time rate by (extra copies/message × rescue rate) ≈ 0.03–0.04 × 0.5 ≈ 0.015–0.02 per message (hand arithmetic), and part of that is lost again because more copies lower primary on-time by 0.015–0.025.

### 4.4 Components separately and interaction

* **Trigger alone (TRIG):** no significant effect on any congested workload.
* **Threshold alone (TH0):** removing the gate adds only 0.004–0.015 copies per message and changes on-time by −0.006 (mf24), +0.004 (mf96), +0.010 (mf144) in the 3-replicate means; the only unadjusted p < 0.05 is mf144 (Holm 0.088). Copies with A_M < 1 s are rare (0.005–0.009 per message at θ = 0) but rescue 0.53–0.86 of their messages (rep 0, `docs/18_test2_mechanism.csv`). θ = 0.5 s (dose point) is indistinguishable from LT everywhere (|d| ≤ 0.007, all p ≥ 0.45).
* **Interaction** (BOTH − LT) − (TRIG − LT) − (TH0 − LT): mf24 +0.034 [+0.002, +0.069] (rep 0, p 0.056), +0.030 [+0.013, +0.047] (3 replicates, p 0.002, unadjusted, not in the pre-declared Holm family); mf96 and mf144 ≈ 0. A positive interaction at mf24 is plausible: the D flag finds failures, and the threshold gate then removes some of the only backups available for them. It is a single-workload, secondary observation.
* **E and Y alone** (unadjusted, rep 0): E −0.026 [−0.046, −0.004] at mf144 (p 0.02, 24 of 30 seeds worse) with 0.21 more copies per message; Y −0.032 [−0.063, −0.002] at mf24 (p 0.055). E on `single`: +0.018 [+0.004, +0.032] (p 0.029). None is a supported improvement.

### 4.5 Original single-stream workload (secondary, unadjusted)

| | on-time | copies/msg |
|---|---|---|
| primary only | 0.7005 | 0 |
| LT | 0.7388 | 0.052 |
| TH0 | 0.7475 | 0.058 |
| TRIG | 0.8087 | 0.247 |
| BOTH | 0.8639 | 0.396 |
| R1b / R2b | 0.7814 / 0.8492 | 0.239 / 0.391 |
| always copy | 0.8404 | 0.466 |

TRIG − LT = +0.070 [+0.048, +0.092]; BOTH − LT = +0.125 [+0.105, +0.145]; these come with +0.195 and +0.344 more copies per message (+0.60 and +1.13 more copy hops per message), so the comparison with LT is not at equal overhead. Against matched random flags: TRIG − R1b = +0.027 [+0.009, +0.047] (p 0.009; 18 of 23 non-tied seeds better; +0.11 more copy hops per message than R1b), BOTH − R2b = +0.015 [−0.003, +0.033] (p 0.14). Each `single` run contains only 61 messages, so one seed is a noisy unit. BOTH exceeds always-copy on-time (0.864 vs 0.840) at 85 % of the copies.

## 5. Overhead

Per message (rep 0, `docs/18_test2_means.csv`): at mf96 LT sends 0.034 copies, TRIG 0.067, BOTH 0.120, always-copy 0.473. Report airtime is unchanged by the variants (1.09 ms/msg at mf96). Total airtime per message rises by +0.36 ms (TRIG) and +1.22 ms (BOTH) over LT at mf96 (about +4 % and +15 %); PHY transmissions per message (retries, ACK and control included) rise by +0.16 and +0.69 (of 6.9). Every variant that adds copies pays for them with primary-path on-time, which is why the net on-time effect is small. The comparison "same overhead" is therefore made against R1b/R2b (section 4.3) rather than against LT.

## 6. Amendments and deviations (all documented before the affected analysis was read)

* **A1 (lift rule).** The first precision rule kept no feature; replaced by the lift rule after FIT2, before any TEST2 seed was run. It selects D, and D only.
* **A3 (control over-matched).** The first random controls made about 2.4× too many extra copies at mf96 (0.114 vs 0.067 total copies per message) because they were calibrated on all-copy runs. Found from copy counts, not from on-time. Replaced by R1b/R2b matched on the T variants' own FIT2 runs. Old controls kept and flagged.
* **A2 (replicates).** Added because one replicate had too little power (standard error ≈ 0.02). Applied to every workload.
* `analysis18.py` now streams the 2.4 GB result file; analysis and numbers unchanged.
* Limits: 30 seeds; smallest effect resolvable at rep 0 ≈ 0.05 and at 3 replicates ≈ 0.025 (hand arithmetic: 2.8 × standard error); local-information estimate of the primary path is the min-hop graph path from the own AODV next hop; three congested/non-congested workloads plus `single`; gateway-only destination; D, E, Y, O are the only AODV features examined; AODV only.

## 7. Closest literature (this specific improvement)

Searched with web search and Crossref; DOIs checked. The closest work is at the **route level** (switching or keeping alternate routes), not a decision to send a single deadline-aware second copy:

* AODV itself defines the control-plane state used here (route table flags, lifetimes, RERR, discovery): [Perkins et al. 2003, RFC 3561](https://doi.org/10.17487/RFC3561) (not read in full).
* Backup routes and route switching in AODV-type protocols: [Lee and Gerla 2000, AODV-BR](https://doi.org/10.1109/wcnc.2000.904822) (not read in full); preemptive route repair before a link breaks: [Goff et al. 2001](https://doi.org/10.1145/381677.381682) (not read in full).
* UAV-specific reactive routing with route longevity, delay and congestion measures: [Garg and Ihler 2025, Hyd-AODV](https://doi.org/10.1109/taes.2025.3570276) (read in part; it switches routes and does not duplicate messages; the text I obtained was truncated).
* Related duplication/redundancy work from docs/17: [Wang 2026](https://doi.org/10.20944/preprints202611.2003.v1) (not read in full), [Cena et al. 2025](https://doi.org/10.1109/ETFA65518.2025.11205557) (not read in full), [Misra et al. 2025](https://doi.org/10.1186/s13638-025-02463-y) (not read in full), SMURF ([doi](https://doi.org/10.1109/medcomnet49392.2020.9191526), not read in full).

I found no paper that uses AODV control-plane state (no route, discovery in progress, RERR, route age) as the trigger for a single deadline-feasible, mobility-diverse second copy. That is the result of a limited search over mostly unread abstracts and is not evidence of novelty; **no novelty claim is made**.

## 8. Reproduction (the notebook QUICK smoke test in a clean environment passes: self-test ALL PASS, `lt2:th1:none` identical to `lifetime_rule`)

```
python3 ns3env/fit18.py fit2 ; python3 ns3env/fit18.py rand_b      # FIT2 (5031-5040)
bash ns3env/run_test2.sh ; bash ns3env/run_test2b.sh                 # TEST2 (5041-5070), one-shot, ~4 h on 2 cores
python3 ns3env/analysis18.py test2 rep0 ; python3 ns3env/analysis18.py test2 all
```

The Colab notebook has the same steps in section 8 (the QUICK mode never touches TEST2 seeds and never overwrites `models18/`). The raw run files are about 2.5 GB and are not in the package; the analysis CSVs are.
