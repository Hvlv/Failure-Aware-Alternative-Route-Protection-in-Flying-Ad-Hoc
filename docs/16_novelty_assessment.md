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

| Work | Domain | (a) deadline, P(primary fails) | (b) P(backup ok given primary failed) | (c) correlated failure | (d) airtime/cost | (e) externality | (f) budget | Read |
|---|---|---|---|---|---|---|---|---|
| [Dong 2026 Predictive-Q Dual-Path](https://doi.org/10.32604/cmc.2026.084301) | UAV swarm | P | N | N | P | N | N | read (fetch account) |
| [RAPID: Balasubramanian 2010](https://doi.org/10.1109/tnet.2009.2036365) | bus DTN | Y | N | N | Y | P | Y | read (fetch account) |
| [R3: Tie 2011](https://doi.org/10.1145/2030613.2030634) | mesh and bus testbeds | P | N | N | P | P | N | read (fetch account) |
| [Chuat 2017](https://doi.org/10.1109/dsn.2017.32) | two-path ns-3 | Y | P | N | Y | N | Y | read (fetch account) |
| [RATIO: Lei 2026](https://arxiv.org/abs/2606.17481) | vehicular | Y | N | N | Y | P | P | read (fetch account) |
| [Segura 2022](https://doi.org/10.3390/s22020587) | 5G NR factory | P | N | N | P | N | N | read (fetch account) |
| [Alvarez-Merino 2026](https://arxiv.org/abs/2604.24352) | rural 5G multi-connectivity | P | N | P | Y | N | N | (not read in full) |
| [Wang 2026 Feedback-Guided Frame Replication](https://doi.org/10.20944/preprints202611.2003.v1) | two Wi-Fi paths | Y | N | N | P | P | Y | (not read in full) |
| [JarmRout: Pu 2018](https://doi.org/10.1109/ACCESS.2018.2879758) | FANET | N | N | P | N | P | N | read (fetch account) |
| [CCAT: Wu 2021](https://doi.org/10.1155/2021/8580795) | FANET multi-copy routing | n/a | n/a | n/a | n/a | n/a | n/a | (not read in full) |
| [QTAR: Arafat 2022](https://doi.org/10.1109/jiot.2021.3089759) | FANET Q-learning routing | N | N | N | N | N | N | (not read in full) |
| [Cui 2002](https://doi.org/10.1109/icnp.2002.1181411) | wired overlay networks | N | Y | Y | N | N | N | (not read in full) |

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

#### PoC1. Failure correlation between the primary and the copy (messages that had a candidate backup; on time = <=2 s)

| load | msgs with copy | P(primary late) | P(copy late) | P(both late) | independence P(both late) | joint/indep | P(copy ok &#124; primary late) | P(copy ok &#124; primary ok) | gap [95% CI] | rescued share of msgs |
|---|---|---|---|---|---|---|---|---|---|---|
| r=0 | 1491 (0.49 of all) | 0.299 | 0.000 | 0.000 | 0.000 | nan | 1.000 | 1.000 | +0.000 [+0.000,+0.000] | 0.146 |
| r=16 | 598 (0.49 of all) | 0.247 | 0.002 | 0.000 | 0.000 | 0.00 | 1.000 | 0.998 | +0.002 [+0.000,+0.007] | 0.121 |
| r=64 | 598 (0.49 of all) | 0.294 | 0.211 | 0.099 | 0.062 | 1.59 | 0.665 | 0.841 | -0.176 [-0.240,-0.103] | 0.096 |
| r=128 | 589 (0.48 of all) | 0.645 | 0.718 | 0.448 | 0.463 | 0.97 | 0.305 | 0.239 | +0.066 [-0.019,+0.161] | 0.095 |
| r=256 | 579 (0.47 of all) | 0.411 | 0.098 | 0.076 | 0.040 | 1.88 | 0.815 | 0.962 | -0.147 [-0.204,-0.095] | 0.159 |

#### PoC1c. Externality: does sending copies hurt the PRIMARY packets (on time <=2 s, primary path only), paired by (seed, rep), seeds 1-10

| load | primary_only primary on time | always_copy primary on time | change [95% CI] | lifetime_rule primary on time | change [95% CI] | always_copy copies/run | MAC queue-expiry drops/run (raw copies, always_copy) |
|---|---|---|---|---|---|---|---|
| r=0 | 0.685 | 0.689 | +0.004 [-0.016,+0.023] | 0.682 | -0.003 [-0.013,+0.007] | 29.8 | 0 |
| r=16 | 0.732 | 0.713 | -0.019 [-0.057,+0.018] | 0.722 | -0.010 [-0.036,+0.025] | 29.9 | 1 |
| r=64 | 0.652 | 0.647 | -0.005 [-0.034,+0.025] | 0.657 | +0.005 [-0.020,+0.030] | 29.9 | 478 |
| r=128 | 0.393 | 0.380 | -0.014 [-0.037,+0.007] | 0.391 | -0.002 [-0.021,+0.017] | 29.4 | 3481 |
| r=256 | 0.555 | 0.548 | -0.007 [-0.034,+0.019] | 0.530 | -0.025 [-0.047,-0.007] | 28.9 | 2609 |

#### PoC1b. Does the copy rescue depend on route state of the primary? (P(copy ok | primary late) by primary route source)

| load | AODV route: n, P(copy ok given late) | graph-only: n, P | 
|---|---|---|
| r=0 | 225, 1.000 | 221, 1.000 |
| r=16 | 84, 1.000 | 64, 1.000 |
| r=64 | 101, 0.673 | 75, 0.653 |
| r=128 | 291, 0.347 | 89, 0.169 |
| r=256 | 66, 0.879 | 172, 0.791 |

#### PoC2. Offline admission frontier at matched copy budget (2-fold across seeds: fit on seeds 1-5, test on 6-10, and reverse)

Budget = number of copies LT's own trigger flag would admit among the same candidate messages (so all policies spend the same copies).
| load | cand msgs | LT flag: copies/run, rescued/run | random | p_f only | p_f*q_b | direct P(rescued) | oracle | AUC p_f | AUC q_b (late msgs) | AUC rescued |
|---|---|---|---|---|---|---|---|---|---|---|
| r=0 | 1491 | 3.7, 3.64 | 1.10 | 2.70 [2.32,3.16] | 2.70 [2.26,3.18] | 3.06 [2.63,3.62] | 3.68 | 0.80 | nan | 0.81 |
| r=16 | 598 | 3.5, 3.50 | 0.87 | 2.75 [2.12,3.30] | 2.75 [2.17,3.38] | 2.85 [2.20,3.53] | 3.50 | 0.81 | nan | 0.79 |
| r=64 | 598 | 4.2, 2.10 | 0.81 | 1.60 [0.95,2.05] | 1.15 [0.65,1.60] | 1.65 [1.10,2.25] | 4.15 | 0.75 | 0.63 | 0.60 |
| r=128 | 589 | 5.2, 0.80 | 1.03 | 1.05 [0.72,1.45] | 1.50 [0.75,2.15] | 1.25 [0.87,2.23] | 5.25 | 0.81 | 0.64 | 0.72 |
| r=256 | 579 | 1.9, 1.80 | 0.64 | 1.15 [0.82,1.53] | 1.00 [0.45,1.45] | 1.25 [0.82,1.68] | 1.90 | 0.79 | 0.67 | 0.73 |

#### PoC2b. Extend LT instead of replacing it: LT flag first, then fill the remaining budget by score (offline, rescued messages per run)

| load | budget copies/run | random | score only (direct) | LT flag + random fill | LT flag + score fill | oracle |
|---|---|---|---|---|---|---|
| r=0 | 6 | 1.79 | 4.48 | 4.14 | 4.70 | 6.00 |
| r=0 | 9 | 2.69 | 5.70 | 4.70 | 5.70 | 8.92 |
| r=0 | 15 | 4.49 | 7.08 | 5.98 | 7.08 | 8.92 |
| r=16 | 6 | 1.48 | 4.25 | 3.90 | 4.25 | 6.00 |
| r=16 | 9 | 2.23 | 4.95 | 4.35 | 4.95 | 7.40 |
| r=16 | 15 | 3.71 | 5.80 | 4.90 | 5.80 | 7.40 |
| r=64 | 6 | 1.17 | 2.20 | 2.35 | 2.35 | 5.85 |
| r=64 | 9 | 1.76 | 2.65 | 2.75 | 2.65 | 5.85 |
| r=64 | 15 | 2.93 | 3.70 | 4.10 | 3.80 | 5.85 |
| r=128 | 6 | 1.18 | 1.60 | 0.90 | 1.00 | 5.80 |
| r=128 | 9 | 1.77 | 2.95 | 1.70 | 1.60 | 5.80 |
| r=128 | 15 | 2.95 | 5.00 | 2.70 | 4.35 | 5.80 |
| r=256 | 6 | 2.01 | 3.40 | 3.00 | 3.95 | 6.00 |
| r=256 | 9 | 3.02 | 4.70 | 3.80 | 5.20 | 9.00 |
| r=256 | 15 | 5.03 | 7.65 | 5.35 | 7.70 | 9.70 |

(rescued/run = messages per run whose primary was late but whose copy arrived on time; 61 msgs/run.)

Caveat: All numbers are measured inside always_copy runs (every available copy is sent), so channel load is that of always_copy; a selective policy loads the channel less. Offline replay, feasibility screen only.


Reading: (i) failure of the copy depends strongly on load, and within a load level the backup is more likely to fail when the primary is late (gap -0.176 [-0.240, -0.103] at r = 64; -0.147 [-0.204, -0.095] at r = 256), but pooling across seeds also mixes in run-to-run heterogeneity, so part of this is shared run conditions rather than a per-message effect; (ii) at normal load LT's flag is close to the oracle at its own budget, so there is no headroom there for a learned rule; (iii) the headroom is at larger budgets (oracle 8.9 rescued per run for about 30 copies); (iv) q_b is hard to predict from decision-time features (AUC 0.63-0.67); (v) extending LT with a score-based fill gives little over the score alone at normal load, because LT's flagged messages are already near the top of the score.

### 7.2 Closed loop in ns-3 on test seeds 6-10

New diagnostic strategies (not among the six): `adm_pq_A` / `adm_pq_B` admit a copy when s = p_f * q_b exceeds a threshold set on training seeds at normal load, with per-run caps of 8 and 18 copies [IMPL]; `adm_cost_A` uses s divided by the backup's hop count (airtime proxy); `adm_pace_A` / `adm_pace_B` admit the top fraction (12.4 % and 30 % of candidates) seen so far in the run, so the threshold adapts to load; `rand_A` / `rand_B` admit at random with the same fractions as controls. Paired by (seed, rep): 25 pairs at normal load, 10 at each congested load; 95 % intervals by bootstrap over pairs, no multiplicity correction. The existing runs of primary_only, lifetime_rule and always_copy on the same seeds serve as comparators (deterministic repeats were verified identical).

#### r=0  (paired runs: 25)

| policy | copies/run | copy hop-tx/run | on time <=2 s | gain vs primary [95% CI] | gain per 10 copies | vs LT (paired) [95% CI] | vs random admission, same nominal budget [95% CI] |
|---|---|---|---|---|---|---|---|
| primary_only | 0.0 | 0.0 | 0.694 | +0.000 [+0.000,+0.000] | 0.00 msgs | -0.066 [-0.080,-0.050] | — |
| lifetime_rule | 3.9 | 11.2 | 0.759 | +0.066 [+0.051,+0.081] | 10.20 msgs | — | — |
| always_copy | 27.7 | 72.4 | 0.842 | +0.148 [+0.114,+0.186] | 3.27 msgs | +0.083 [+0.052,+0.115] | — |
| rand_A | 4.2 | 10.8 | 0.722 | +0.028 [+0.009,+0.049] | 4.06 msgs | -0.037 [-0.055,-0.019] | — |
| adm_pq_A | 4.4 | 14.7 | 0.731 | +0.037 [+0.016,+0.058] | 5.23 msgs | -0.028 [-0.049,-0.008] | +0.009 [-0.015,+0.031] (vs rand_A) |
| adm_cost_A | 3.4 | 6.7 | 0.736 | +0.043 [+0.023,+0.064] | 7.74 msgs | -0.023 [-0.041,-0.006] | +0.014 [-0.007,+0.034] (vs rand_A) |
| adm_pace_A | 5.4 | 17.7 | 0.751 | +0.058 [+0.034,+0.078] | 6.52 msgs | -0.008 [-0.030,+0.010] | +0.030 [+0.005,+0.054] (vs rand_A) |
| rand_B | 9.3 | 25.0 | 0.763 | +0.070 [+0.045,+0.097] | 4.57 msgs | +0.004 [-0.020,+0.028] | — |
| adm_pq_B | 8.9 | 26.8 | 0.782 | +0.088 [+0.060,+0.113] | 6.01 msgs | +0.022 [+0.000,+0.044] | +0.018 [-0.011,+0.046] (vs rand_B) |
| adm_pace_B | 10.2 | 30.5 | 0.797 | +0.104 [+0.079,+0.129] | 6.20 msgs | +0.038 [+0.019,+0.057] | +0.034 [+0.013,+0.054] (vs rand_B) |

#### r=64  (paired runs: 10)

| policy | copies/run | copy hop-tx/run | on time <=2 s | gain vs primary [95% CI] | gain per 10 copies | vs LT (paired) [95% CI] | vs random admission, same nominal budget [95% CI] |
|---|---|---|---|---|---|---|---|
| primary_only | 0.0 | 0.0 | 0.666 | +0.000 [+0.000,+0.000] | 0.00 msgs | -0.023 [-0.059,+0.003] | — |
| lifetime_rule | 3.4 | 10.1 | 0.689 | +0.023 [-0.003,+0.059] | 4.12 msgs | — | — |
| always_copy | 28.7 | 75.3 | 0.731 | +0.066 [+0.028,+0.100] | 1.39 msgs | +0.043 [+0.007,+0.077] | — |
| rand_A | 4.3 | 10.9 | 0.666 | -0.000 [-0.031,+0.025] | -0.00 msgs | -0.023 [-0.066,+0.011] | — |
| adm_pq_A | 5.4 | 13.4 | 0.680 | +0.015 [-0.013,+0.051] | 1.67 msgs | -0.008 [-0.025,+0.010] | +0.015 [-0.021,+0.056] (vs rand_A) |
| adm_cost_A | 5.8 | 12.0 | 0.700 | +0.034 [-0.003,+0.075] | 3.62 msgs | +0.011 [-0.016,+0.043] | +0.034 [-0.010,+0.080] (vs rand_A) |
| adm_pace_A | 5.3 | 13.0 | 0.692 | +0.026 [-0.011,+0.067] | 3.02 msgs | +0.003 [-0.025,+0.033] | +0.026 [-0.016,+0.075] (vs rand_A) |
| rand_B | 8.9 | 23.1 | 0.692 | +0.026 [+0.002,+0.054] | 1.80 msgs | +0.003 [-0.036,+0.039] | — |
| adm_pq_B | 8.9 | 22.4 | 0.731 | +0.066 [+0.030,+0.103] | 4.49 msgs | +0.043 [+0.018,+0.070] | +0.039 [-0.015,+0.087] (vs rand_B) |
| adm_pace_B | 10.6 | 27.6 | 0.720 | +0.054 [+0.011,+0.102] | 3.11 msgs | +0.031 [-0.002,+0.067] | +0.028 [-0.025,+0.079] (vs rand_B) |

#### r=128  (paired runs: 10)

| policy | copies/run | copy hop-tx/run | on time <=2 s | gain vs primary [95% CI] | gain per 10 copies | vs LT (paired) [95% CI] | vs random admission, same nominal budget [95% CI] |
|---|---|---|---|---|---|---|---|
| primary_only | 0.0 | 0.0 | 0.441 | +0.000 [+0.000,+0.000] | 0.00 msgs | +0.002 [-0.023,+0.023] | — |
| lifetime_rule | 4.2 | 13.0 | 0.439 | -0.002 [-0.023,+0.021] | -0.24 msgs | — | — |
| always_copy | 27.8 | 73.2 | 0.487 | +0.046 [+0.023,+0.074] | 1.01 msgs | +0.048 [+0.033,+0.067] | — |
| rand_A | 4.3 | 11.1 | 0.438 | -0.003 [-0.023,+0.011] | -0.47 msgs | -0.002 [-0.026,+0.021] | — |
| adm_pq_A | 0.0 | 0.0 | 0.441 | +0.000 [+0.000,+0.000] | 0.00 msgs | +0.002 [-0.023,+0.023] | +0.003 [-0.010,+0.023] (vs rand_A) |
| adm_cost_A | 0.0 | 0.0 | 0.441 | +0.000 [+0.000,+0.000] | 0.00 msgs | +0.002 [-0.021,+0.023] | +0.003 [-0.011,+0.023] (vs rand_A) |
| adm_pace_A | 0.0 | 0.0 | 0.441 | +0.000 [+0.000,+0.000] | 0.00 msgs | +0.002 [-0.023,+0.023] | +0.003 [-0.011,+0.025] (vs rand_A) |
| rand_B | 8.8 | 22.3 | 0.444 | +0.003 [-0.016,+0.021] | 0.23 msgs | +0.005 [-0.010,+0.018] | — |
| adm_pq_B | 0.0 | 0.0 | 0.441 | +0.000 [+0.000,+0.000] | 0.00 msgs | +0.002 [-0.021,+0.021] | -0.003 [-0.021,+0.015] (vs rand_B) |
| adm_pace_B | 3.2 | 6.3 | 0.444 | +0.003 [-0.011,+0.018] | 0.62 msgs | +0.005 [-0.028,+0.033] | -0.000 [-0.028,+0.030] (vs rand_B) |

#### r=256  (paired runs: 10)

| policy | copies/run | copy hop-tx/run | on time <=2 s | gain vs primary [95% CI] | gain per 10 copies | vs LT (paired) [95% CI] | vs random admission, same nominal budget [95% CI] |
|---|---|---|---|---|---|---|---|
| primary_only | 0.0 | 0.0 | 0.548 | +0.000 [+0.000,+0.000] | 0.00 msgs | -0.011 [-0.030,+0.010] | — |
| lifetime_rule | 2.1 | 6.5 | 0.559 | +0.011 [-0.010,+0.028] | 3.33 msgs | — | — |
| always_copy | 26.6 | 70.7 | 0.689 | +0.141 [+0.098,+0.180] | 3.23 msgs | +0.130 [+0.082,+0.170] | — |
| rand_A | 4.1 | 11.3 | 0.562 | +0.015 [-0.021,+0.051] | 2.20 msgs | +0.003 [-0.041,+0.044] | — |
| adm_pq_A | 2.7 | 8.7 | 0.574 | +0.026 [-0.011,+0.064] | 5.93 msgs | +0.015 [-0.021,+0.052] | +0.011 [-0.033,+0.057] (vs rand_A) |
| adm_cost_A | 2.0 | 4.1 | 0.549 | +0.002 [-0.016,+0.023] | 0.50 msgs | -0.010 [-0.028,+0.008] | -0.013 [-0.054,+0.028] (vs rand_A) |
| adm_pace_A | 4.7 | 15.0 | 0.602 | +0.054 [+0.018,+0.089] | 7.02 msgs | +0.043 [+0.010,+0.074] | +0.039 [+0.007,+0.070] (vs rand_A) |
| rand_B | 8.7 | 23.5 | 0.577 | +0.030 [-0.016,+0.072] | 2.07 msgs | +0.018 [-0.030,+0.069] | — |
| adm_pq_B | 7.2 | 21.7 | 0.611 | +0.064 [+0.020,+0.107] | 5.42 msgs | +0.052 [+0.011,+0.092] | +0.034 [-0.025,+0.089] (vs rand_B) |
| adm_pace_B | 8.9 | 26.6 | 0.625 | +0.077 [+0.049,+0.103] | 5.28 msgs | +0.066 [+0.030,+0.097] | +0.048 [+0.015,+0.082] (vs rand_B) |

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
