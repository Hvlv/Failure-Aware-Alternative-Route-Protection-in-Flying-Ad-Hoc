# 16. Novelty reassessment: deadline-aware second-copy admission

Prepared 2026-12-14 for the CE6024 FANET project (Scenario C). Tags: [LIT] from a paper, [CAL] calibrated here, [IMPL] our implementation choice. Nothing in the existing implementation was changed except the added diagnostic strategies listed in section 7; the six original strategies, the T0 baseline and the seed rules are untouched (seeds 1001-1030 not used).

## 1. Verdict

1. **As a method concept, the proposed admission rule is not novel.** Its core idea (replicate a packet only when the marginal gain in deadline probability outweighs the resource cost, under a budget) is the RAPID principle [Balasubramanian 2010](https://doi.org/10.1109/tnet.2009.2036365); deadline-constrained replication with bandwidth and cost budgets is the LP of [Chuat 2017](https://doi.org/10.1109/dsn.2017.32); redundancy-controlled replication under link capacity is RATIO ([Lei 2026](https://arxiv.org/abs/2606.17481)); admission plus a backup budget on two paths is [Wang 2026](https://doi.org/10.20944/preprints202611.2003.v1) (not read in full); and trigger-based adaptive duplication is [Segura 2022](https://doi.org/10.3390/s22020587) and [Dong 2026](https://doi.org/10.32604/cmc.2026.084301). Combining the six elements would not by itself be a defensible novelty claim.
2. **A narrower gap is real and has evidence behind it:** how the *conditional* success of the backup depends on load and on what a node can observe locally, in a contention-limited FANET with a stock MAC and reactive routing. Every analytic model surveyed assumes independence or ignores load; our data show the conditional success collapsing from 1.00 to 0.31 as load rises, and weak predictability from local state.
3. **The proof-of-concept does not support replacing LT.** At LT's own budget at normal load, LT's trigger is already near-oracle (it rescues 3.64 late messages with 3.7 copies per run; an oracle with the same budget rescues 3.68). Learned admission loses to LT at that budget. It helps only at larger budgets (about 2.6 times LT's copies at normal load, and under moderate congestion), where it beats random admission and LT.
4. **Recommendation:** conditional go for a *reframed* direction (section 6), no-go for claiming the six-element rule as the contribution. The decision is yours and your supervisor's.

## 2. What was compared

The proposal has six elements: (a) P(primary fails before the deadline), (b) P(backup succeeds | primary fails), (c) correlated failures from shared interference, congestion, mobility and network resources, (d) expected airtime and transmission cost of the copy, (e) negative impact of the copy on other messages, (f) a limited communication budget. Each work below is scored against these six. Search covered IEEE Xplore, ACM DL, ScienceDirect, Springer, Google Scholar and recent preprints through web search only (no database API); see Coverage.

## 3. Novelty matrix

Y = modelled and used in the decision; P = partial or only a proxy; N = not modelled. "Read" says how the paper was read. Full cell-by-cell evidence is in `docs/16_novelty_matrix.csv`.

<!--MATRIX-->

## 4. Equations and algorithms of the nearest works

Extracted from each paper's text via a fetch tool's account; check an exact symbol against the paper before reusing it.

**RAPID** ([Balasubramanian 2010](https://doi.org/10.1109/tnet.2009.2036365); conference version [Balasubramanian 2007](https://doi.org/10.1145/1282427.1282422), not read in full). Missed-deadline metric: U_i = P(a(i) < L(i) - T(i)) if L(i) > T(i), else 0, where L is the packet lifetime, T the time since creation and a(i) the remaining delivery time. With k replicas and independence: P(a(i) < t) = 1 - prod over y of (1 - P(a_y(i) < t)). A packet is replicated in decreasing order of marginal utility per byte, delta U_i / s_i. Assumption 2 (independent replica delays) "does not hold in general" in the authors' words; meeting times are modelled as exponential. Evaluation: 40 buses, bus DTN, not a MAC-level network.

**R3** ([Tie 2011](https://doi.org/10.1145/2030613.2030634)). Forwarding delay mu = min E[X_i]; replication delay mu(1) = E[min X_i] (Eqs. 1-2), gain mu/mu(1) (Eq. 3). Replicate only if D_1,i < 0.9 E[X_1] (gain at least 1.1), at most two paths. Reactive load rule: if measured two-path delay exceeds twice the estimate, revert to single path. Stated limitation: the model ignores load and interference and extending it is open.

**Chuat/Perrig/Hu** ([Chuat 2017](https://doi.org/10.1109/dsn.2017.32); read as arXiv 1706.05867). Maximise p^T x' subject to bandwidth S_i = sum_j x_ij*lambda + sum_j x_ji*lambda*tau_j <= b_i, cost C = sum_i c_i S_i <= mu, with p_l = 1 - tau_i*tau_j if d_i + d_min + d_j <= delta (independent losses). The second transmission is a retransmission (the delay terms include the acknowledgement path d_min), not a parallel duplicate. Correlated losses and shared sub-paths are listed as not modelled.

**RATIO** ([Lei 2026](https://arxiv.org/abs/2606.17481), preprint). Ideal problem (Eq. 8): minimise total transmission load rho_tot(I, c) subject to PDR_k(I, c; delta_max_k) >= tau_k for every flow k and per-link capacity sum_k c_ij^k A_k <= C_ij. Heuristic H-RATIO: up to 4 candidate paths, replication factor Pi raised by 0.2 at forks when estimated PDR is below target, lowered where link utilisation exceeds 0.9. The PDR surrogate assumes independence across paths; effects of replication on other flows enter only through link load.

**Predictive-Q Dual-Path** ([Dong 2026](https://doi.org/10.32604/cmc.2026.084301)). Split rule (Eq. 20): split if PDR_ij1(t) < tau_split AND Q2 >= theta_Q * Q1, with tau_split = 0.75 and theta_Q = 0.5; death rule (Eq. 21): terminate the backup if Q_best-avail < theta_death * Q_max-visited, theta_death = 0.3; at most one split per packet. Q update (Eq. 18): Q <- (1 - alpha) Q + alpha [r + gamma max Q'], alpha = 0.55, gamma = 0.5. Link lifetime (Eq. 10) from relative motion, entering only through the reward. Overhead bound (Eq. 23): E[Extra Tx] <= p_split * T_backup * ETX. The backup is the second-best Q neighbour; no disjointness, correlation, airtime budget or effect on other traffic is modelled; interference comes from external emitters only; the simulation is MATLAB with a SINR-based link model, and no MAC contention model is described in the parts I could see.

**Dynamic packet duplication** ([Segura 2022](https://doi.org/10.3390/s22020587)). A random forest predicts latency from SINR, modulation index and the last HARQ outcome; the packet is duplicated when predicted latency exceeds 2 ms. Cost is counted as duplicated packets (81 % fewer than always-duplicate); correlation between links and effects on other users are not modelled.

**Feedback-guided frame replication** ([Wang 2026](https://doi.org/10.20944/preprints202611.2003.v1), preprint, not peer reviewed, not read in full). Per-path ledger admission, backup budget B_backup = (w + m + 1) u + 1000 us (Eq. 6), on two Wi-Fi paths with a 10 ms deadline; correlation not modelled; the effect of replicas on other packets is measured empirically.

**JarmRout** ([Pu 2018](https://doi.org/10.1109/ACCESS.2018.2879758)). Two node-disjoint paths chosen to minimise P_prio = 0.2 (Lqt_p + Lqt_q) + 0.2 (Tld_p + Tld_q) + 0.6 e^(1/Upsilon(p,q)), where Upsilon is the mean node-to-path distance between the two paths (Eqs. 9-12) and Tld is a traffic-load index from MAC busy time and queue length (Eqs. 6-8). Spatial distance is the proxy for regional jamming. Both paths are used; there is no admission decision.

## 5. Overlap analysis by theme

**Admission as marginal utility.** RAPID already ranks replication by marginal deadline utility per byte, Chuat et al. put deadline, bandwidth and cost into one optimisation, and RATIO and Wang et al. add budgets and capacity. None is a FANET with a stock MAC and AODV, so a FANET-specific *evaluation* is new, but the decision principle is not.

**Independence versus correlated failure.** RAPID (Assumption 2), R3, Chuat et al. and RATIO all treat replica or path failures as independent, and say so. Correlated-failure work exists in wired overlays ([Cui 2002](https://doi.org/10.1109/icnp.2002.1181411), not read in full: abstract-level, minimises joint failure of primary and backup) and as a spatial proxy in JarmRout, but the surveyed replication decisions do not estimate the backup's success *given that the primary failed* under load. Our PoC1 measures exactly this quantity.

**Cost and externality.** Cost is counted as packets, bytes or hops in all surveyed work; the effect of a copy on *other messages* appears only as link load in RATIO, as a reactive switch in R3, or as an empirical observation in Wang et al. In our own data (PoC1c) copies from always-copy did not measurably delay the primaries, but the workload is dominated by synthetic background copies, so this term is untested rather than absent (section 7.4).

**FANET protocols.** CCAT ([Wu 2021](https://doi.org/10.1155/2021/8580795), not read in full: abstract only) controls the number of copies with a transmit-prediction utility and a connectivity estimate; QTAR ([Arafat 2022](https://doi.org/10.1109/jiot.2021.3089759), not read in full) is Q-learning routing that uses two-hop neighbour information (no duplication in its abstract); Predictive-Q Dual-Path is above. Copy-count control in intermittently connected networks goes back to Spray-and-Wait ([Spyropoulos 2008](https://doi.org/10.1109/TNET.2007.897964), not read in full) and has learned variants ([Li 2024](https://doi.org/10.1109/TITS.2023.3292592), not read in full). In the papers I could read, none combines a per-message admission decision with a conditional backup-success estimate or a load-dependent externality term; this is "not found", not "does not exist".

## 6. Unresolved problem and recommended gap

**Unresolved problem.** In a contention-limited multihop FANET, a second copy is worth sending only if the backup survives *when the primary does not*. Replication models assume that probability is load-independent or ignore it, and trigger-based schemes never estimate it. How it depends on load and on locally observable state, and whether a node can predict it well enough to gate replication, is not answered in the work I could read.

**How our contribution would differ.** Not "a rule combining six terms", but:

1. A **measurement-backed model of conditional backup success** versus load, queue state and route-state in a stock 802.11/AODV FANET (PoC1: 1.00, 0.67, 0.31, 0.82 at r = 0, 64, 128, 256; joint failure 1.6x to 1.9x the independence value at moderate congestion).
2. A **copy-budgeted admission gate** built on it, with LT kept as the high-precision first tier (LT is the most copy-efficient policy at normal load: 10.2 rescued messages per 10 copies against 3.3 for always-copy), compared with random admission, always-copy and a RAPID-style independent-replica marginal-utility rule at matched budgets.
3. An **externality study in the regime where it can exist**: many foreground flows whose own copies make up most of the load, which the current workload cannot test.
4. A **negative-result clause**: the PoC found that local features predict backup success poorly (AUC 0.63-0.67). If that holds up, the contribution is the finding that simple local admission cannot do much better than LT's trigger plus a budget, which is publishable as an honest characterisation, not as a new algorithm.

## 7. Proof-of-concept experiments

All use calibration seeds only (1-10); the closed-loop model is fitted on seeds 1-5 and tested on 6-10. LT is the baseline throughout. Scripts: `ns3env/poc_admission.py` (PoC1, 1b, 1c, 2, 2b), `ns3env/admission.py` (model and policies), `ns3env/poc3_analyze.py` (PoC3). Outputs: `docs/16_poc12_offline_output.md`, `docs/16_poc3_closed_loop_output.md` and the CSVs `docs/16_poc1_failure_correlation.csv`, `16_poc1c_externality.csv`, `16_poc2_frontier.csv`, `16_poc3_closed_loop.csv`.

### 7.1 Offline from existing always-copy rows (no new simulation)

Caveat that applies to every table in this subsection: all rows come from always_copy runs, so the channel carries every available copy; a selective policy loads it less, so these numbers are a feasibility screen, not a performance claim.

<!--POC12-->

Reading: (i) failure of the copy depends strongly on load, and within a load level the backup is more likely to fail when the primary is late (gap -0.176 [-0.240, -0.103] at r = 64; -0.147 [-0.204, -0.095] at r = 256), but pooling across seeds also mixes in run-to-run heterogeneity, so part of this is shared run conditions rather than a per-message effect; (ii) at normal load LT's flag is close to the oracle at its own budget, so there is no headroom there for a learned rule; (iii) the headroom is at larger budgets (oracle 8.9 rescued per run for about 30 copies); (iv) q_b is hard to predict from decision-time features (AUC 0.63-0.67); (v) extending LT with a score-based fill gives little over the score alone at normal load, because LT's flagged messages are already near the top of the score.

### 7.2 Closed loop in ns-3 on test seeds 6-10

New diagnostic strategies (not among the six): `adm_pq_A` / `adm_pq_B` admit a copy when s = p_f * q_b exceeds a threshold set on training seeds at normal load, with per-run caps of 8 and 18 copies [IMPL]; `adm_cost_A` uses s divided by the backup's hop count (airtime proxy); `adm_pace_A` / `adm_pace_B` admit the top fraction (12.4 % and 30 % of candidates) seen so far in the run, so the threshold adapts to load; `rand_A` / `rand_B` admit at random with the same fractions as controls. Paired by (seed, rep): 25 pairs at normal load, 10 at each congested load; 95 % intervals by bootstrap over pairs, no multiplicity correction. The existing runs of primary_only, lifetime_rule and always_copy on the same seeds serve as comparators (deterministic repeats were verified identical).

<!--POC3-->

Reading:

- **Normal load.** At LT's budget the learned rules lose to LT (adm_pq_A -0.028 [-0.049, -0.008]; adm_cost_A -0.023 [-0.041, -0.006]; the paced rule is level with it, -0.008 [-0.030, +0.010], at 5.4 copies against 3.9). With about 2.6x LT's copies the paced rule gains more (adm_pace_B +0.038 over LT [+0.019, +0.057]) and beats random admission at the same nominal budget (+0.034 [+0.013, +0.054]), but at 6.2 rescued messages per 10 copies against LT's 10.2.
- **Moderate congestion (r = 256).** Admission ranking has value: adm_pace_A with 4.7 copies beats LT (+0.043 [+0.010, +0.074]) and random admission (+0.039 [+0.007, +0.070]); adm_pace_B reaches +0.077 [+0.049, +0.103] over primary_only. Always-copy still reaches +0.141 with 26.6 copies.
- **r = 64.** No admission variant is separable from random admission at matched budget.
- **Saturation (r = 128).** The policies with absolute thresholds, and the paced policy at the smaller budget, admitted no copies at all, so they equal primary_only. This is most likely a **design flaw of mine, not a finding about admission**: the paced rule starts from 10 prior scores that probably outweigh the in-run history, so the threshold cannot adapt when every score is low (I have not verified this cause). Always-copy still gains +0.046 [+0.023, +0.074] here, so declining everything was wrong. I did not patch it, because test seeds 6-10 have now been seen; a corrected rule must be re-fitted on seeds 1-5 and tested on a fresh seed pool.
- **Multiple looks.** Seven policies were evaluated on the same test seeds, and the paced and random-B variants were added after seeing the first four. Treat borderline intervals (those near zero) as suggestive only.

### 7.3 Externality (PoC1c)

Always-copy (about 30 copies per run) changed the primaries' on-time rate by -0.019 to +0.004 across loads, every interval including zero; LT at r = 256 lowered it by 0.025 [-0.047, -0.007] (one of ten comparisons). The copies are a small fraction of the load because the congestion is synthetic background (r x 61 background copies per run before route failures: 3,904 at r = 64, 7,808 at r = 128), so this PoC cannot say whether copies hurt other traffic when they are the dominant load.

### 7.4 What the PoC leaves open

- Externality under self-induced load (multi-flow foreground) is untested.
- p_f and q_b are pooled logistic models on seven to ten features; better models might predict more. Calibration curves were not examined.
- Decisions use oracle positions and true queue lengths, which flatters any information-based rule.
- One topology family (15 UAVs, 2 s deadline, one gateway); five test seeds.
- No RAPID-style independent-replica baseline was implemented. It is the baseline any novelty claim needs.

## 8. Go / no-go and next steps

**Go (conditional)** on the reframed direction in section 6. **No-go** on presenting the six-element admission rule as the contribution. LT remains the baseline and, on this evidence, the most copy-efficient policy at low budget; the earlier finding that LT does not beat better-single-path strategies is unchanged.

Next experiments, in order, each small:

1. Implement the RAPID-style marginal-utility rule (independence assumption) as a baseline; compare at matched budget on the same seeds.
2. Fix the paced rule's prior (drop it after a few in-run samples), re-fit on seeds 1-5, test on a fresh pool (regression seeds 9001+ are the nearest permitted pool; ask before using them for this).
3. Multi-flow foreground workload so that copies are the load; then the externality term can be measured.
4. Calibration and ablation of p_f and q_b (which local features carry the signal).
5. If 1-4 hold, a power calculation for the final 30 seeds, and only then MATLAB.

## Coverage

IEEE Xplore, ACM DL, ScienceDirect, Springer and Google Scholar were searched only through web search and open full-text pages, not through their own query interfaces, so papers behind those sites' paywalls were seen as abstracts or records at best; those are marked "(not read in full)". IETF RAW/PREOF drafts appeared only in search snippets and are not cited. Equations and numbers from papers came through a fetch tool's account of each full text, not the PDFs, so check an exact symbol before reuse.
