# docs/24 — Novelty investigation: failure prediction combined with deadline-feasible, mobility-diverse selective replication

Question (item 6 of the 2026-12-19 request): has anyone combined an E1-style failure prediction (a model of whether the primary path will miss) with a selective-replication mechanism whose backup copy is checked for deadline feasibility, per-hop survival and mobility diversity, and capped at one copy?

Scope of the search: web search, 8 queries (FANET/MANET/UAV/vehicular/DTN/5G multi-connectivity; terms: selective or adaptive duplication, predicted link failure, backup path, deadline, budget-matched random control, link lifetime, preemptive routing), then full-text reading of the closest hits. Not searched: IEEE Xplore / ACM DL / Scopus directly (no access), patents were seen but are not cited. Absence of a hit is therefore not proof of absence.

## 1. What was found

**Prediction-triggered duplication exists, in several settings.**

* FANET, closest in spirit: [Dong 2026](https://doi.org/10.32604/cmc.2026.084301) (Predictive-Q dual-path routing for UAV swarms). A backup branch is created only when the best next hop is unreliable (measured PDR below 0.75, second-best Q-value at least 0.5 of the best), at most one split per packet. Read from the publisher's full-text page (fetch-tool account). It uses measured link PDR, not a model of the end-to-end miss; its split rule has no deadline-feasibility test and no per-hop survival or mobility-diversity condition (predicted link lifetime enters only the Q-learning reward); the backup is the second-best Q choice; no random or budget-matched control.
* Industrial 5G, closest in method: [Segura 2022](https://doi.org/10.3390/s22020587). A random forest predicts whether latency will exceed 2 ms from SINR, MCS and previous HARQ feedback; a packet is duplicated to the secondary gNB only when the prediction says so. About 19% of the duplications of "always duplicate" gave about the same share of packets under 2 ms. Read from the PMC full text (fetch-tool account). Two paths only, no feasibility check on the secondary path, baselines are single connection and always-duplicate, no random control at equal budget. Cellular, not ad hoc.
* Rural 5G multi-connectivity: [Alvarez-Merino 2026 (arXiv preprint)](https://arxiv.org/abs/2604.24352). Rule-based triggers (RSRP, uplink power, one-way latency) switch partial duplication on; overhead roughly 8% to 34% against 100% for full duplication. Read to character 100,000 of 121,898 (fetch-tool account). No learned predictor, no budget-matched random control in the part read. The journal version carries a different title, so only the preprint is cited.
* Drones, QoS: [Laidig 2025](https://doi.org/10.1109/ICCCN65249.2025.11133801), "Improving Drone Communication QoS Through Adaptive Redundancy" (not read in full; only the Crossref record was seen).

**Limited-copy replication under a budget is old.** Spray-and-Wait fixes the number of copies in advance ([Spyropoulos 2005](https://doi.org/10.1145/1080139.1080143), not read in full); the relevant lesson for our design is that the copy count is the controlled resource.

**Link-lifetime prediction for route maintenance is old.** [Su 2001](https://doi.org/10.1002/nem.386) (read in full earlier) predicts link expiry from GPS kinematics and rebuilds routes before breaks; [Taleb 2007](https://doi.org/10.1109/tvt.2007.906873) (read in full earlier) does the same for vehicular platoons. Both repair or re-route; neither sends a second copy of the message.

## 2. What this means for the combination

1. The ingredients are not new. Prediction-triggered selective duplication (Dong, Segura, Alvarez-Merino), at most one extra copy (Dong, Segura), kinematic link-lifetime prediction (Su, Taleb) and fixed copy budgets (Spray-and-Wait) all appear in the literature.
2. What none of the papers read here shows is the particular combination tested in this project: a trigger that is either (a) a kinematic link-lifetime risk test or (b) a learned end-to-end miss-probability model, in both cases gated by a backup that passes a deadline-feasibility test, a per-hop survival test against the backup's own transmission completion time, a minimum mobility-diversity margin (A_M >= theta_M) and a one-copy cap, and evaluated against a budget-matched random control. This statement is limited to the papers found; it is not a claim that no such paper exists.
3. Because of (2), the project should not describe the combination as novel in a strong sense. A defensible statement is: "to our knowledge, among the works we found, none gates a prediction-triggered backup copy by deadline feasibility, per-hop survival and mobility diversity, or compares it with a copy-budget-matched random trigger." The matched-random comparison is also the most informative contribution of this work, because none of the closest papers reports one, and in this project's own earlier result (TEST8, docs/23) the matched control reduced the apparent benefit of the trigger.
4. Open points for a reviewer to check: whether Laidig 2025 contains a prediction trigger; whether a venue we could not search (IEEE Xplore, ACM) has a FANET paper with the same gating.

## 3. Reading status

Read from full text through a fetch-tool account: Dong 2026, Segura 2022, Alvarez-Merino 2026 (first 100,000 characters). Read in full earlier in this project: Su 2001, Taleb 2007. Not read in full: Laidig 2025, Spyropoulos 2005. Numbers quoted from fetch-tool accounts should be checked against the papers before reuse.
