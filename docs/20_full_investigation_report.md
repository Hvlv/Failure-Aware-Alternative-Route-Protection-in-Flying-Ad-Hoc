# Deadline-feasible, mobility-diverse selective second copy in FANETs: the complete investigation

CE6024, Scenario C (disaster-response FANET). Prepared 2026-12-14. Python / ns-3.44 only; no MATLAB migration.

**How to read this document.** Parts A to E are the story up to and including the exploratory work. They use calibration, regression and diagnostic seeds only and are **exploratory**: none of their numbers is a confirmatory result. Part F reports the **final evaluation** on the untouched seeds 1001–1030, exactly as obtained, in a separate section that is the only confirmatory evidence of the project (its tables are also in `docs/20_final_results.md` and the `docs/20_final_*.csv` files). Parts G to I draw conclusions from both (G: supported and unproven; H: limits; I: recommendations). Tags: [LIT] from a paper, [CAL] calibrated, [IMPL] our implementation choice. Papers marked "(not read in full)" were cited from an abstract, record or summary only and carry no number into this report.

---

## A. The original question and why we asked it

**Research question (unchanged since the start).** Does combining **Per-Hop Survival** (a backup route is feasible only if each of its links survives until the transmission over that link is completed, and the message arrives before the deadline) with **Selective Second-Copy** (send one backup copy only when the primary route is predicted to fail) improve deadline-meeting delivery in drone networks (FANETs) while limiting communication cost?

**The method under test, "LT" (`lifetime_rule`).** (1) *Risk trigger:* the primary route is predicted to fail if some link of it will not survive until the packet has been sent over it (constant-velocity link-lifetime prediction, `risk = not P_eval.ok`). (2) *Feasible backup:* a candidate backup route passes the same per-hop survival test and its predicted delivery time fits the remaining deadline. (3) *Mobility-diversity gate:* the backup's predicted route lifetime exceeds the primary's by at least θ_M = 1 s [CAL, pilot value, never tuned afterwards]. (4) *One copy*, the candidate with the largest mobility advantage A_M (earliest arrival as tie-break). Otherwise no copy.

**Hypotheses, as they were formulated before any experiment.**

| | Hypothesis | Theoretical motivation |
|---|---|---|
| H1 | LT delivers more messages on time than sending only on the primary route. | In a mobile network a primary route breaks for kinematic reasons that are partly predictable; a second copy on a different path converts a predicted failure into a delivery. |
| H2 | LT recovers a large part of what "always send a copy" gains, at a small fraction of its communication cost. | A copy is a real extra transmission: it costs airtime and queue space, and under load it harms other messages (RAPID, R3 and the replication literature report exactly this trade-off). Copying only when needed should keep the cost low. |
| H3 | Checking each backup link only until *its own* transmission completes (Per-Hop Survival) accepts more good backups than the usual whole-route lifetime (the minimum link lifetime of the route). | Hop i is traversed at time e_i, long before the last hop; requiring all links to survive until the end of the route is over-conservative. |
| H4 | Requiring the backup to live noticeably longer than the primary (mobility diversity) makes the copy more useful than an arbitrary second path. | The backup should not fail for the same reason, at the same time, as the primary. |

H1 and H2 concern the whole method and are the ones the final evaluation tests. H3 and H4 concern components; they were examined in exploratory ablations (parts C and D) and the final evaluation contains no component ablation (see section F.1 and G).

---

## B. What was done, in order (all exploratory)

| Phase | What | Seeds | Doc |
|---|---|---|---|
| 1 | Literature scan on packet replication and information exchange; framework in stages; research questions fixed before experiments | – | 01, 02, 03 |
| 2 | Hand-built Python simulator, six strategies (primary_only, lifetime_rule, always_copy, no_shared_relays, spatial_sep, better_single), mobility/MAC verification, control-plane (Hello/RREQ) on the channel, queue information, no-route policy, delay model, trigger misses | calibration 1–10 | 04–11 |
| 3 | Literature-first review and mapping of papers to implementation | – | 12 |
| 4 | Move to stock ns-3.44 (802.11b, AODV, 15 UAVs, 39 dBm, ~300 m range), validation independent of the method, the six strategies unchanged, normal and congested background load | calibration 1–10 | 13, 15 |
| 5 | Novelty reassessment and proofs of concept (admission by marginal utility, correlated failure, closed-loop admission) | calibration + DIAG | 16 |
| 6 | Investigation: why LT does not outperform (paths, trigger recall, failure causes, matched budgets, local information, paced rule) | DIAG-FIT 5001–5010, DIAG-TEST 5011–5030 | 17 |
| 7 | Improving the risk trigger with locally observable AODV state, and testing θ_M, with a pre-declared design | FIT2 5031–5040, TEST2 5041–5070 | 18 |
| 8 | One ablation: Per-Hop Survival against whole-route lifetime as the backup feasibility test | DIAG3 5071–5100 | 19 |
| 9 | **Method frozen; one-shot final evaluation** | **1001–1030** | **20** |

Seed pools were kept disjoint and a pool was not reused for a new policy once consumed; the code refused the final seeds until the freeze (a token written by `tools/freeze_final.py` is now required).

---

## C. Exploratory findings, by outcome

### C.1 Positive findings (exploratory)

1. **A single risk-triggered copy improves on-time delivery over primary-only, at a small cost.** On ns-3 at normal load (10 calibration seeds × 5 replicates): LT +0.056 [+0.041, +0.072] over primary_only for 3.6 copies per run, against 29.8 copies per run for always_copy (+0.150) (docs/15). In the multi-flow workloads on the 30 TEST2 seeds (LT and primary_only as means of 3 replicates; **not pre-declared**, an after-the-fact contrast): LT − primary_only was +0.0354 [+0.0212, +0.0505] (mf24), +0.0260 [+0.0111, +0.0416] (mf96), +0.0364 [+0.0233, +0.0494] (mf144) and +0.0383 [+0.0251, +0.0519] (single stream), for 0.03–0.05 copies per message against about 0.46 for always_copy (docs/18).
2. **The benefit comes from using a different path, not from skipping AODV.** A diagnostic copy on the primary's *own* path gained nothing (+0.004 [−0.007, +0.015] at normal load) while LT gained +0.056 (docs/15 section 5).
3. **LT's flag is highly precise**: P(primary fails | flagged) 0.986–1.000; when a copy is sent it usually works (copy on time in 99.5 % (mf24) and 94.6 % (mf96) of cases, oracle information; docs/17 A1).
4. **At matched copy budgets LT beat the alternative admission rules we built** (RAPID-style marginal utility, conditional-probability score, failure-probability score, random admission): at budget b1 (1× LT's copies) cond − LT was −0.048 [−0.093, −0.002] (mf96) and −0.047 [−0.071, −0.022] (mf144); equal gain needed more than twice the copies (docs/17 C). These are re-implementations of the idea, not the original protocols.
5. **A source-side AODV-state feature (own route to the gateway absent, DOWN or being searched) identifies failing messages that LT's kinematic trigger misses**: copies it triggered rescued 0.42–0.55 of messages versus 0.16–0.33 for size-matched random flags (docs/18 R1b/R2b).

### C.2 Negative findings (exploratory)

1. **LT does not beat the other path-selection strategies.** no_shared_relays, spatial_sep and better_single are indistinguishable from LT with 10 seeds (all intervals overlap), and better_single (the backup *replaces* the primary) was nominally better than LT at normal load on the calibration seeds (LT − better_single −0.021 [−0.040, −0.004]) (docs/15, 17 A1). Mobility diversity as a path-choice principle gave no demonstrated edge.
2. **always_copy delivers more on-time messages than LT at normal load** (docs/15: 0.835 vs 0.741), at about eight times the copies. On the TEST2 data LT − always_copy was −0.1016 (single stream) and −0.0565 (mf24); at mf96 it was −0.0193 (not significant) and at mf144 +0.0290 (p 0.009), where always_copy's extra load hurts the primary traffic (those always_copy numbers are replicate 0 only, so approximate). The "low-cost" part of H2 holds; the "recovers most of the gain" part holds only under heavier load.
3. **LT's recall is low.** It flags only 27 % (single), 54 % (mf24), 33 % (mf96) and 33 % (mf144) of the primary failures (docs/17 A2). It sees link breaks (recall 0.78–0.84 for mobility failures) but almost nothing of AODV routing failures at relays (0.01–0.04) and little of no-route and congestion failures (0.31–0.45 and 0.17–0.19). 37–68 % of the messages that an always-copy policy rescues are routing, no-route or congestion failures.
4. **Widening the trigger with the link-lifetime margin does not help**: the extra copies rescue no more than a randomly chosen always-copied message (docs/17 A3).
5. **Correlated-failure modelling gave no measurable benefit** over independence-based scoring (Brier difference ≤ 0.004; rank correlation of the two scores 0.9985–0.9999; docs/17 D), although joint failures do occur more often than independence predicts (ratio 1.30–1.58).
6. **Realistic (local) information costs LT a lot**: −0.073 / −0.083 / −0.069 on-time versus oracle information at mf24 / mf96 / mf144, copies fall 3–4× because the min-hop estimate of the downstream path is optimistic; the reports cost 0.95 / 0.21 / 0.13 of the primary data airtime (docs/17 G).
7. **Under heavy self-induced load copies hurt the primary traffic** (primary on-time lost to copying −0.099 / −0.159 / −0.164 at mf48 / mf96 / mf144 for always_copy), and with the stock 500 ms MAC queue lifetime the benefit of LT vanishes at r = 128 burst and r = 256 uniform (docs/15 sections 3, 6; with a 5 s queue lifetime it returns, +0.056).
8. **Earlier simulator (docs/07, 11).** With unloaded predicted hop delays LT was indistinguishable from primary_only because the trigger almost never fired; the whole benefit rested on the backlog delay model. LT and "better replace" gave almost the same results *because the trigger fires rarely*, not because the selection rules agree.

### C.3 Inconclusive findings (exploratory)

1. **Whether the θ_M = 1 s gate helps or hurts.** Backups with A_M < 1 s rescued 0.22–0.32 of the messages in which they would have been sent, against 0.42–0.54 for A_M ≥ 1 s; the gate blocks about 14–15 % of flagged messages. In the TEST2 factorial, removing the gate (θ = 0) was the closest to a significant gain (mf144 +0.0103, raw p 0.0097, Holm 0.088). Not significant after correction.
2. **Whether the AODV-state trigger improves on-time delivery net of its extra copies.** D-triggered copies rescue more per copy than random ones, but the net gain over size-matched random flags was −0.01…+0.02 and not significant at mf24/96/144; on the secondary single stream TRIG was +0.070 over LT for +0.195 copies per message and +0.027 over matched random (raw p 0.009). No component (trigger, θ, both) was significantly better than LT after Holm (BOTH at mf144: +0.0154, Holm 0.18).
3. **Whether a second path always costs less than it gains** — mixed, depends on load (above).
4. **Per-Hop Survival against whole-route lifetime** — see section D. The only separable difference was against an over-strict reading (route must live for the whole 2 s deadline), at mf24 only.
5. **Unexplained:** the rise of primary_only from r = 0 to r = 16 (docs/15, finding 7); the mf24 primary-path on-time component (−0.016) of the WR-D loss, which appears after the arms diverge and has the opposite sign at mf144 (docs/19).

---

## D. Why Per-Hop Survival became redundant under the mobility-advantage threshold

This is a result about the structure of the method, verified message by message in docs/19, not a statistical inference.

LT only accepts a backup whose mobility advantage is at least θ_M: A_M = Lcap(backup) − Lcap(primary) ≥ 1 s, where Lcap is the minimum link lifetime of the route, capped at 30 s. Since Lcap(primary) ≥ 0, every accepted backup has a **minimum link lifetime of at least 1 s**. Per-Hop Survival asks for L_i ≥ e_i for each link i, where e_i is the predicted time at which the transmission over link i completes, so the last constraint is L_N ≥ T, the predicted delivery time. In all of our runs the predicted delivery times of accepted backups were small (observed upper bounds 0.03 / 0.13 / 0.30 s at mf24 / mf96 / mf144), well below 1 s. Hence any backup that passes the θ_M gate has every link alive for at least 1 s ≫ e_i, and the per-hop test can never reject it. A whole-route test of the form "minimum link life ≥ T" is the same condition, and is also never binding.

Verified: with the per-hop test replaced by "minimum link life ≥ T" (WR-T), **0 of 712,800 messages** received a different copy decision (270 of 270 runs identical; 30 seeds × 3 replicates × 3 workloads). The per-hop condition would only bite if θ_M were small or zero, or if predicted transmission times approached θ_M (very long routes or heavy queueing).

What this does and does not say. It says that, *in this method as configured*, the difference between per-hop and whole-route-to-delivery feasibility is zero by construction; the per-hop idea is not wrong, it is inactive. It does not say that the per-hop idea is useless in general, nor that per-hop is better; a method without the θ_M gate, or with much longer paths, was not tested for this. The one non-redundant alternative (WR-D, "the route must live for the whole remaining deadline") was *worse* at mf24 (−0.0192 [−0.0315, −0.0093], Holm 0.0012; WR-D better than PH in 4 seeds and worse in 25), nominally worse at mf96 (−0.0146 [−0.0285, −0.0017], Holm 0.24) and undetermined at mf144 (+0.0035 [−0.0071, +0.0149]); WR-D sent fewer copies (−0.0045 / −0.0096 / −0.0117 per message) and made fewer rescues. 15.5 / 16.3 / 16.4 % of PH's copies had a predicted lifetime below 2 s and still arrived on time in 0.980 / 0.942 / 0.886 of cases. So per-hop (delivery-time) feasibility avoids over-conservative whole-deadline screening, but it cannot be told apart from the delivery-time whole-route reading. **The contribution of the method therefore rests on selective second-copy and the mobility-diversity gate, not on Per-Hop Survival as a separate component.**

---

## E. Literature: what is checked and what is not

The project makes **no novelty claim** for the method. Selective duplication under a budget (RAPID: [Balasubramanian et al. 2010](https://doi.org/10.1109/tnet.2009.2036365), read through a fetch tool's account), replication on mesh paths (R3: [Tie et al. 2011](https://doi.org/10.1145/2030613.2030634)), deadline-constrained retransmission with cost budgets ([Chuat et al. 2017](https://doi.org/10.1109/dsn.2017.32)), redundancy control under link capacity ([Lei 2026](https://arxiv.org/abs/2606.17481), preprint), a conditional second copy in UAV swarms ([Dong et al. 2026](https://doi.org/10.32604/cmc.2026.084301)) and others (docs/16 matrix) already cover the core idea. What none of the surveyed works was found to combine is an airtime-budgeted, mobility-diverse, per-hop-survival copy in a multi-hop FANET with self-induced load on a stock MAC and reactive routing, but absence from a finite search is not proof of novelty.

**References whose content was not read in full (flagged; do not use their numbers):** [Lee, Su and Gerla 2001](https://doi.org/10.1023/a:1011478628358) (not read in full); AODV-BR [Lee and Gerla 2000](https://doi.org/10.1109/wcnc.2000.904822) (not read in full); [Goff et al. 2001](https://doi.org/10.1145/381677.381682) (not read in full); [Garg and Ihler 2025](https://doi.org/10.1109/taes.2025.3570276) (read in part); RFC 3561 (doi 10.17487/RFC3561, not read in full here); [Wang 2026](https://doi.org/10.20944/preprints202611.2003.v1) (not read in full); Cena et al. 2025 (doi 10.1109/ETFA65518.2025.11205557, not read in full); Misra et al. 2025 (doi 10.1186/s13638-025-02463-y, not read in full); [SMURF, Deshpande et al. 2020](https://doi.org/10.1109/medcomnet49392.2020.9191526) (not read in full); QTAR, CCAT and other FANET entries in docs/16 marked "(not read in full)" there. Spray and Wait ([Spyropoulos et al. 2005](https://doi.org/10.1145/1080139.1080143)) (not read in full). [Lee, Su and Gerla 2001](https://doi.org/10.1023/a:1011478628358) stays unread.

**References read in full (the PDFs were supplied by you on 2026-12-14, after the ablation and the final run).** [Su, Lee and Gerla 2001](https://doi.org/10.1002/nem.386) give the link expiration time formula for constant-velocity nodes in free space (2D), define the route expiration time as the minimum link expiration time along the route ("as soon as a single link on a path is disconnected, the entire path is invalidated"), choose the route with the largest value, and trigger rerouting at the critical time T_c = RET − T_d, where T_d is the delay of the latest packet. [Taleb et al. 2007](https://doi.org/10.1109/tvt.2007.906873) reuse that formula, take the bottleneck link as the shortest-lived link on the path, and let the source accept a path only if its bottleneck lifetime is at least the time required to transmit the requested data (data size over bottleneck bandwidth); they add that a highly durable path is not needed for short-lived applications. Consequences for this project: (i) the whole-route baseline WR-T of docs/19 (minimum link lifetime ≥ predicted delivery time) is the reading closest to both papers, so "per-hop feasibility equals the conventional whole-route feasibility in our configuration" is now a statement about the literature-style test; (ii) WR-D (route must live for the whole remaining deadline) is our own stricter variant, not from either paper; (iii) neither paper contains a per-hop (cumulative transmission time) condition, so Per-Hop Survival is not found in them; (iv) our `link_lifetime` is the 3-D, numerically stabilised root of the same constant-velocity quadratic: against the 2-D formula of Su et al. it agreed to 1.1 × 10⁻¹² s on 15,770 random link configurations. Taleb et al. is a vehicular (VANET, road-constrained, 400 m range) study and Su et al. a 50-node 1000 × 1000 m GloMoSim study with 250 m range and free-space propagation; both evaluate path stability and delivery ratio, not deadline-constrained duplication, and neither tests a selective second copy.

---

## F. FINAL EVALUATION (seeds 1001–1030) — reported exactly as obtained

Everything in this part comes from the frozen suite and the frozen, pre-declared analysis (design: `20_final_design_predeclared.md`; full tables: `20_final_results.md`, `20_final_*.csv`). It is kept separate from parts B to E on purpose; the exploratory results played no role in it except that they chose the six strategies and workloads, which were fixed in the design before the run. Conditions identical for all six strategies: 30 seeds; four workloads; local information with 3 replicates per seed (primary analysis), oracle information with 1 replicate (secondary). 2,880 runs; all completed; no run excluded or repeated.

### F.1 Primary result: on-time delivery within 2 s, local information (mean over 30 seeds)

| workload | primary_only | **LT** | always_copy | no_shared_relays | spatial_sep | better_single |
|---|---|---|---|---|---|---|
| single stream | 0.6876 | **0.7423** | 0.8403 | 0.7472 | 0.7508 | 0.7625 |
| mf24 | 0.7090 | **0.7461** | 0.8201 | 0.7488 | 0.7461 | 0.7617 |
| mf96 | 0.6363 | **0.6774** | 0.7136 | 0.6730 | 0.6824 | 0.6931 |
| mf144 | 0.5763 | **0.6089** | 0.5685 | 0.6021 | 0.5981 | 0.6243 |
| copies per message, single / mf24 / mf96 / mf144 | 0 | 0.059 / 0.039 / 0.041 / 0.055 | 0.485 / 0.510 / 0.503 / 0.515 | 0.064 / 0.046 / 0.048 / 0.059 | 0.062 / 0.044 / 0.053 / 0.061 | 0 (replaces the primary) |

### F.2 Pre-declared contrasts (LT minus X, 20 tests, Holm)

| workload | LT − PO | LT − AC | LT − NSR | LT − SS | LT − BS |
|---|---|---|---|---|---|
| single | **+0.0546** [+0.0421, +0.0678], Holm 0.0010 | **−0.0980** [−0.1202, −0.0781], Holm 0.0010 | −0.0049 [−0.0148, +0.0046], 1.0 | −0.0086 [−0.0193, +0.0016], 1.0 | −0.0202 [−0.0348, −0.0058], 0.13 |
| mf24 | +0.0371 [+0.0139, +0.0599], Holm 0.053 | **−0.0740** [−0.1018, −0.0469], Holm 0.0018 | −0.0027 [−0.0236, +0.0197], 1.0 | +0.0000 [−0.0185, +0.0197], 1.0 | −0.0155 [−0.0417, +0.0095], 1.0 |
| mf96 | **+0.0412** [+0.0206, +0.0622], Holm 0.016 | −0.0362 [−0.0661, −0.0065], Holm 0.29 | +0.0044 [−0.0169, +0.0260], 1.0 | −0.0050 [−0.0261, +0.0169], 1.0 | −0.0157 [−0.0299, −0.0004], 0.51 |
| mf144 | **+0.0326** [+0.0151, +0.0497], Holm 0.015 | +0.0404 [+0.0138, +0.0673], Holm 0.11 | +0.0068 [−0.0054, +0.0191], 1.0 | +0.0107 [−0.0012, +0.0229], 0.94 | −0.0154 [−0.0265, −0.0038], 0.16 |

Bold = meets the pre-declared reading rule (Holm p < 0.05, CI excludes 0).

### F.3 Cost

LT sends 0.04–0.06 copies per message (always_copy 0.49–0.52). Relative to primary_only LT adds +0.07 % (single), +4.8 % (mf24), +9.0 % (mf96) and +7.1 % (mf144) PHY transmissions per message and +0.35 / +0.85 / +0.83 / +0.63 ms of airtime per message; always_copy adds +0.9 / +24 / +56 / +37 % transmissions. Unnecessary LT copies: 0.002–0.005 per message; backup failures 0.001–0.006 per message (always_copy: 0.19–0.36 unnecessary, backup failures up to 0.15 per message at mf144). always_copy lowers the primary traffic's own on-time share to 0.512 (mf96) and 0.374 (mf144) from 0.636 and 0.576 (primary_only).

### F.4 What the final evaluation shows, in one paragraph

With realistic (local) information the proposed rule improves on-time delivery over primary-only by about 3–5 percentage points for 4–6 copies per 100 messages. That is supported at three workloads after multiplicity correction and borderline at the fourth (mf24, Holm 0.053). The rule does **not** match always_copy at light load, where always_copy is 7–10 points better (about ten times the copies), and its advantage over always_copy at the heaviest load is nominal and not supported after correction. The rule is indistinguishable (with intervals of about ±0.02) from the two diversity variants no_shared_relays and spatial_sep, and the variant that simply replaces the primary with the backup (better_single, no extra copy) is nominally higher than LT in every workload, by 0.015–0.020, without surviving correction. The final evaluation has no ablation, so it says nothing about which component of LT produces its gain over primary-only.

---

## G. What is supported and what remains unproven

**Supported by the final evaluation (confirmatory, seeds 1001–1030, Holm-corrected)**
* G1. LT improves 2 s on-time delivery over primary_only at the single stream, mf96 and mf144 (+0.033 to +0.055), at a small cost (4–6 copies per 100 messages; ≤ 9 % more transmissions). At mf24 the same direction and a CI excluding zero, but Holm 0.053: not supported by the rule fixed in advance.
* G2. always_copy is better than LT on the single stream and mf24 (−0.098, −0.074), at roughly 8–13× the copies. LT therefore does not match always_copy at light load.

**Supported only by exploratory evidence (not confirmed)**
* G3. The benefit of the copy comes from a different path rather than from bypassing AODV (diagnostic, calibration seeds).
* G4. LT's flag is precise (≈ 0.99) but has low recall (27–54 %) and sees link breaks, not AODV routing failures (DIAG-FIT).
* G5. At matched copy budgets LT beat the re-implemented RAPID-style, conditional-probability and random admission rules; correlated-failure modelling gave no measurable benefit (DIAG-TEST).
* G6. Local information costs LT 0.07–0.08 on-time versus oracle information and reduces its copies 3–4× (DIAG-TEST); the final secondary data show the same direction (oracle LT − PO +0.085 … +0.143 versus local +0.033 … +0.055, descriptive).
* G7. Per-Hop Survival is inactive under the θ_M gate (a structural fact, verified message by message, DIAG3): WR-T made identical decisions in 270 of 270 runs.

**Unproven or unresolved**
* G8. That LT is better than no_shared_relays or spatial_sep, or that mobility diversity matters for path choice (no difference demonstrated; CIs of ±0.02).
* G9. That LT is better than better_single; the data lean the other way (BS nominally higher in 4 of 4 workloads) without confirmation.
* G10. That the θ_M = 1 s gate helps, that the AODV-state trigger raises net on-time delivery over a copy-matched random trigger, and that any component of LT produces its gain: none was separated by the experiments.
* G11. That Per-Hop Survival is better than whole-route lifetime (in the Su et al. / Taleb et al. sense) in any setting where the θ_M gate is not binding: not tested.
* G12. Any statement about other densities, speeds, deadlines, ranges, MACs, queue lifetimes, mobility models, or about an implementation in which the copy is an ordinary AODV packet.
* G13. Equivalence of any two strategies. Non-significant contrasts mean "no difference demonstrated, interval as reported".
* G14. Novelty of the approach (not established; related work covers selective duplication, and several relevant sources were read only in part).

**Honest summary of the contribution.** What this project establishes is a measured, cost-aware baseline: one risk-triggered copy over a different path gives a consistent, modest gain over primary-only in a stock-AODV FANET, at a small fraction of always-copy's cost, and degrades under realistic information. It does not establish that LT is better than the simpler alternatives we compared it with (path-diversity variants, replacing the primary), nor that Per-Hop Survival or mobility diversity are responsible for the gain. The most valuable positive leads are the trigger (AODV-state information) and the information model, not the feasibility test.

---

## H. Limits that apply to every result in this project

* **One scale, one geometry family.** 15 UAVs in 700 × 700 × 150 m, Gauss–Markov mobility, a 300 m range set by TX power 39 dBm [CAL], 802.11b at 2 Mbps, stock AODV. Nothing was varied in speed, density or deadline in the ns-3 phase; the ranges of validity are not known.
* **The extra copy is not an AODV packet.** It is a source-routed raw 802.11 frame that bypasses ARP, route discovery and route buffering (docs/13 section 4). A diagnostic copy on the primary's own path gained nothing, so this does not explain LT's gain, but absolute copy delivery rates would probably be lower if the copy also had to use AODV.
* **Link-lifetime prediction is constant-velocity with a 30 s cap**, using reported positions with σ = 3 m under local information. Retry-drop distances cluster at 299–325 m, which supports the 300 m range label, but the model has no capture effect (interference failures are rare by construction) and ignores fading beyond the log-distance model.
* **The trigger sees link breaks, not routing state** (recall 27–54 %, docs/17). Under local information it also does not see the true downstream AODV path; the min-hop estimate is optimistic and LT's copies fall 3–4× (docs/17 G). Everything about LT must be read with this in mind.
* **θ_M = 1 s is a pilot value** and was not tuned. Nothing here says it is the best value; the exploratory θ = 0 contrast was not significant after correction.
* **Workloads.** The multi-flow workloads (8 or 12 flows to one gateway, 30 s) create self-induced congestion; the single stream is the original 61-message setting. Background "replication" load (docs/15) is synthetic. With the stock 500 ms MAC queue lifetime heavy-load results are flat; this is a design choice of the environment, not of the method.
* **Power.** With 30 seeds the paired 95 % CI half-widths in the final evaluation are about 0.01–0.03, so effects below roughly 0.01–0.03 cannot be told from zero. A non-significant result is therefore **not** evidence of equivalence; every non-significant contrast in this project should be read as "no difference demonstrated, interval X".
* **Open anomalies:** the primary_only rise from r = 0 to r = 16 (docs/15); the mf24 primary-path on-time loss of WR-D (docs/19); the 4574 vs 2981 Hello count difference between channel and analytic schedules (docs/11); better_single flagging more messages than LT at mf24 (docs/17 A5, untested explanation).
* **Process deviations, all logged.** The first whole-route definition (L ≥ T) was found vacuous on consumed data before the DIAG3 run, and the deadline-based definition was added in advance (docs/19). The LT-vs-primary-only and LT-vs-always-copy contrasts on TEST2 data were computed after the fact and are not pre-declared (always-copy: replicate 0 only). Amendments A1–A3 in docs/18 were written before the corresponding TEST2 seeds were run. In the final run one guard line in `ns3strat.py` (a legacy hard assertion that rejected seeds 1001–1030 even with a valid token) had to be changed after the first freeze and before any final-seed simulation had run (0 result rows); the lock was rewritten after re-running the regression checks (docs/20_final_design_predeclared.md section 7).

## I. Practical recommendations for future researchers

1. **Fix the trigger before anything else.** The largest loss is recall, not path quality. A source-side feature from AODV state (own route to the gateway absent/DOWN/IN_SEARCH) carries information that link lifetime does not, and its copies rescue more per copy than random ones. Whether that survives accounting for the extra copies' cost is unproven; test it on a **fresh** pool with a pre-declared matched-budget control (random flags with the same copy count), and plan for at least 60–100 seeds, since the net effects seen here are 0.01–0.02.
2. **Do not evaluate a component through an on-time difference when its decisions can be shown identical.** Before a long ablation, log the decisions of the arms on one consumed seed and compute how many differ; docs/19's WR-T arm would have been caught in minutes. State the non-binding condition analytically (here: T ≪ θ_M).
3. **If Per-Hop Survival is to be tested as a contribution, remove or lower the θ_M gate, or use topologies and loads with long routes and large queueing delays,** so that predicted delivery times are comparable to link lifetimes. Otherwise the per-hop test has nothing to do.
4. **Treat information as part of the method.** Oracle information overstates LT by 0.07–0.08 on-time and 3–4× in copies. Broadcast the route/next-hop information needed to estimate the downstream path, count the report airtime (0.13–0.95 of primary airtime in these workloads), and test a report period (1 s costs ~5 points, 4 s was no worse than 2 s at mf96 in a descriptive comparison).
5. **Make the copy an AODV-level object** (or a stock multipath protocol) to remove the fairness caveat before claiming absolute gains, and compare against stock AODV with local repair or an AODV-BR style backup route ([Lee and Gerla 2000](https://doi.org/10.1109/wcnc.2000.904822), not read in full), which this study did not include.
6. **Report cost with the benefit.** Copies per message, PHY transmissions including retries, and the primary on-time *loss* caused by copying; always-copy looks best until the primary's loss under load is counted (mf144).
7. **Use paired seeds as the unit, a pre-declared test family with Holm correction, and treat non-significance as unresolved, never as equality.** Keep pools disjoint and consume each once; lock the final pool technically (a hashed manifest plus token) so that tuning on it is impossible.
8. **Vary what this study held fixed:** speed, density, deadline, range, MAC queue lifetime, mobility model, and traffic pattern; and test other replication policies (budgeted marginal utility with the AODV-state features) against LT at matched budgets.
9. **Whole-route lifetime papers:** Su et al. and Taleb et al. have now been read in full and match the baseline definition (WR-T); only Lee, Su and Gerla 2001 is still unread, and WR-D is not from the literature.

## J. Problems identified, what was tried against each, and what remains untried

This part exists because "the method did not show an advantage" must not be read as "no solution exists". It lists each strategic problem found, the attempt made against it, the outcome, and the solutions that were **not** tried. Evidence is exploratory (docs/15, 17, 18) unless marked final. The failure classes are those of `ns3env/causes.py`: *lost_noroute* = no hop of the packet was ever completed (the source had no usable AODV route; the packet was buffered by route discovery); *lost_routing* = a relay's IP layer discarded the packet for lack of a valid route (no route / route error) while its AODV next hop was still within range, i.e. the routing table failed, not the radio link; *lost_mobility* = the link broke by motion; *lost_congestion* = MAC queue-lifetime expiry or full queue.

| # | Problem | Evidence | Attempt made | Outcome | Not tried |
|---|---|---|---|---|---|
| 1 | Link breaks by motion | 10–17 % of messages; LT recall 78–84 % | LT's kinematic risk trigger | Caught; final evaluation: LT − primary_only +0.033…+0.055 | – |
| 2 | No route at the source | 3–10 % of messages; LT recall 31–45 % | Source-side AODV-state trigger (own route absent / DOWN / being searched), docs/18 | Informative (lift 1.40; its copies rescue 0.42–0.55 versus 0.16–0.33 for size-matched random flags) but net on-time gain over matched random −0.01…+0.02, not significant | Proactive route discovery or route pre-warming; re-sending at the source when the route comes back |
| 3 | Routing-table failure at a relay | 7–19 % of messages (the largest class); LT recall 1–4 % | Route-error (RERR) and route-age features, docs/18 | No information beyond the kinematic trigger | Reports of relay state; AODV with local repair or backup routes (AODV-BR); proactive or multipath routing |
| 4 | Congestion | ≈ 2 % of messages in normal runs, up to 40 % under synthetic bursts; LT recall 17–19 % | No congestion-specific trigger. Queue backlog enters the hop-delay model; uniform and burst background loads tested (docs/15) | LT's gain vanishes at r = 128 burst and r = 256 uniform with the stock 500 ms queue lifetime (+0.056 returns with 5 s) | A congestion trigger (queue or MAC-busy signal); congestion-aware backup selection; a spatially localized hotspot scenario (the unstudied case raised by the supervisor); zone-based analysis |
| 5 | The copy itself loads the network | always_copy lowers primary on-time to 0.512 (mf96) and 0.374 (mf144) from 0.636 / 0.576 (final) | Selective copying (LT, 0.04–0.06 copies per message); matched-budget comparisons (docs/17) | Overhead small (+5 to +9 % transmissions in multi-flow loads) | Adaptive thresholds that react to measured load; budget-controlled admission |
| 6 | Imperfect information | Local information costs 0.07–0.08 on-time and 3–4× fewer copies (docs/17) | Flooded 48-byte reports, paced rule, report airtime counted | Partial; final secondary data show the same gap | Better downstream-path estimation; other report periods |
| 7 | Backup copies that fail | Final: 1.9 / 2.5 / 4.6 / 11 % of LT copies failed (single / mf24 / mf96 / mf144) | Per-hop survival, deadline feasibility, mobility-diversity gate | Per-hop inactive under the gate; gate not shown to help | Congestion-aware backup choice; second-best backup |

**Per-message tracing.** The cause attribution above exists only for the diagnostic runs of docs/17 (raw MAC/IP logs were kept there). The final evaluation did not keep raw logs, so a per-message trace for seeds 1001–1030 cannot be produced without re-running them, which the one-shot rule forbids for tuning purposes. A trace of where each failed message stopped, and whether the copy rescued it, can be produced from the docs/17 data.

**Closest prior work, not replicated.** The nearest published work to the idea is the conditional dual-path scheme for UAV swarms of [Dong et al. 2026](https://doi.org/10.32604/cmc.2026.084301) (not read in full; equations known only from a fetch account): split a packet if the predicted path delivery ratio is below a threshold and the second path's Q-value is at least a fraction of the first, one split per packet, with Q-learning. It was **not** reproduced. An exact reproduction needs their simulator, traffic, hyper-parameters and training procedure, which were not available to us; a rule that only imitates the split condition would be a "Dong-style" rule, not their method, and testing it would need a fresh seed pool and a pre-declared design. It is listed as the first item of future work.

**What can be said and what cannot.** Supported: under the tested conditions (15 UAVs, stock AODV and 802.11b, one gateway, 2 s deadline, constant-velocity prediction) LT improves on-time delivery over primary-only at a small cost, but not over always_copy at light load, and no component was shown to cause the gain. Not supported: that the approach "fails" in general, or that it cannot be improved. Problems 2 to 4 and 6 are untried or only partly tried, so the investigation is incomplete, not negative.

## K. Per-message trace (added after the final evaluation; exploratory)

The supervisor asked where failed messages stop and why a backup path gives no larger improvement. `docs/21_trace_report.md` answers this from the stored raw logs of the diagnostic runs (seeds 5001–5010, oracle information; 12,835 failed primary messages; no new simulation, final results unchanged). Main findings: failed primary messages split into link breaks by motion 33 %, AODV routing failures at relays 35 %, no route at the source 25 %, congestion 1.7 %; the LT flag sees 83 % of motion failures but 2 % of relay routing failures; when LT sends a copy the message is on time in 96 % of cases (the primary alone in 0.8 %), so the limit on its gain is coverage of failures, not the quality of protection; 15 % of failures occur when no source-to-gateway path existed at generation, where no copy helps (0.4 % on time under always-copy). Of the flagged messages that got no copy, 73 % had candidates that failed the A_M ≥ 1.0 s gate; whether another threshold would help was not tested here. A localized-congestion scenario and a congestion trigger remain untried.

## L. Attempts to solve the identified problems (added after the final evaluation; new exploratory phase, `docs/22_report.md`)

After the supervisor asked for actual attempts, a relay-state report (AODV gateway-route state inside the existing 48-byte report), a source-plus-relay routing-state trigger, a queue-based congestion trigger and congestion-aware backup selection were implemented in a separate copy of the environment (`ns3env/exp22`, frozen files untouched) and tested on fresh seeds 5101–5170 with designs written before the runs. Results: the relay-state trigger gave +0.02 to +0.03 on-time over LT in all eight contrasts (two experiments of 20 seeds, two workloads) but none passed the pre-declared rule (smallest Holm p 0.14) and it was not better than a random flag with the same copy budget; the combined source-plus-relay trigger gave no gain; a localized-congestion scenario was built and verified (80 to 99.6 % of congestion drops at nodes near the zone), but the queue-based trigger (+0.031, Holm 0.11) was not better than random flags either; the predicted-delay trigger never fires; three attempts to create a relay-routing-failure scenario with AODV timers failed (two improved delivery); 86 % of no-route failures had a physical path, so they are routing-state problems; Per-Hop Survival and the whole-route delivery-time rule differ for under 0.07 % of backups even without the mobility threshold, so they cannot be separated in this system. Not done: mf144, fault-injection scenario, root-cause study of AODV entry loss. The exploratory and final results remain separate.

