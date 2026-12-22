# docs/23 — literature extraction for the delay-prediction model (Part 1)

Scope as requested: delay equations, measured variables, assumptions, parameter values, implementation mechanisms and validation methods that can be adapted to our predictor. No complete routing protocol and no Q-learning is adopted. Papers marked "(not read in full)" were not available as full text.

## 0. Sources and read status

| paper | DOI | read status |
|---|---|---|
| Li, Cheng, Zhou, Zhuang (2013), "Routing Metrics for Minimizing End-to-End Delay in Multiradio Multichannel Wireless Networks", IEEE TPDS (EED / WEED) | https://doi.org/10.1109/tpds.2012.327 | read in full (PDF supplied, 17 pp incl. supplement) |
| Wu et al. (2025), "Traj-Q-GPSR: A Trajectory-Informed and Q-Learning Enhanced GPSR Protocol for Mission-Oriented FANETs", Drones | https://doi.org/10.3390/drones9070489 | read in full (PDF supplied, 26 pp); only the delay/queue model and HELLO content are used |
| El-Basioni et al. (2024), "Intensive study, tuning and modification of reactive routing approach to improve flat FANET performance in data collection scenario", Sci. Rep. | https://doi.org/10.1038/s41598-024-72983-y | read in full (PDF supplied). NOTE: this is the file attached in place of the requested Islam paper |
| Islam et al. (2010), "High throughput path selection for IEEE 802.11s based wireless mesh networks" (Expected Forwarding Delay, EFD) | https://doi.org/10.1145/2108616.2108696 | read in full (PDF supplied by the user on 2026-12-20; the first version of this file relied on a page summary and has been corrected, section 4) and must be checked against the PDF before reuse; its formulas as summarised are not usable (see 4). |

## 1. Li et al. 2013 (EED / WEED)

**Delay model.** Per-hop delay at node i: `D_i = E[Y_i + T_i]` (1), queueing delay Y_i plus service time T_i. Service time is measured at the MAC from the moment a packet reaches the head of line until it is acknowledged or dropped after the maximum number of retransmissions; queueing delay runs from enqueue to head of line. Service time is smoothed by an EWMA, `E[T_i] <- (1-β)E[T_i] + β T_{i,n}`, 0 ≤ β ≤ 1 (2). With a memoryless service-time assumption (justified in the paper by an exponential approximation of the 802.11 DCF service time) the delay of a newly arriving packet is `D_i = (Q_i + 1) E[T_i]` (3), and the path metric is `EED = Σ_{i=1..H} D_i` (4). Queue length is also EWMA-smoothed (`Q̄ = (1-β)Q̄ + βQ_n`, eq. 16). WEED = α·ΣD_i + (1-α)·N_P·L/MRAB (adds a path-capacity term, α = 0.5), not needed here.
**Measured variables.** MAC head-of-line to ACK/drop time per frame, queue length at arrival, per-link failure probability from HELLO probe counts `p_i = V_i/(λT)`.
**Mechanism.** Each node measures its own service time and queue length and carries the EWMA service time and queue length in its periodic HELLO; the source sums them along candidate paths.
**Parameters.** β is not given as a single value in the main text (the supplement studies its sensitivity: small β favours the long-run average, large β the latest sample); HELLO interval 5 s; route-update interval 50 s (their optimum was tens of seconds in a static mesh).
**Validation.** NS-2, 40 static mesh nodes, 1000×1000 m, 11 Mb/s, 1000-byte packets, 100 runs, 95% CI; routing quality (end-to-end delay of the chosen paths), not per-packet prediction error.
**Assumptions that do not carry over to us:** static topology; routes recomputed every tens of seconds; memoryless service time; no route-discovery delay (they replace routing, they do not predict AODV buffering).

## 2. Wu et al. 2025 (Traj-Q-GPSR), delay part only

**Delay model.** M/M/1 queueing: `T_q = ρ / (µ(1-ρ))`, ρ = λ/µ < 1, `µ = B/L`; Bianchi-style back-off `T_backoff = (CW_min+1)/2 · T_slot`, `E[b] = (1-p_c)/p_c`, `T_c = E[b]·T_backoff`, `T_t = L/B`; total `T_delay = ρL/(B(1-ρ)) + E[b]·T_backoff + L/B` (12). A packet is dropped when no next hop exists at `t + T_delay` according to shared planned trajectories.
**Measured variables.** Queue length (1 byte) and energy in HELLO; arrival rate λ from traffic.
**Mechanism / assumptions.** Trajectory sharing by a mission planner (not available to us); µ from nominal bandwidth (ignores MAC overhead); Poisson arrivals and exponential service.
**Validation.** Packet-delivery/delay comparison of the whole protocol with other routing protocols; the delay model itself is not validated against measured per-hop delays in the part I read.
**Adaptable:** the three conditions (ρ < 1, exponential service, Poisson arrivals) can be tested on our logs (done: `docs/23_mm1_applicability.md`); the explicit back-off term can be tested as a channel-busy term (done, `κ = 0`).

## 3. El-Basioni et al. 2024 (AODV tuning in FANET)

OMNeT++/INET study of AODV parameters in a data-collection FANET. Relevant to delay prediction: route-discovery time can exceed the end-to-end delay of data packets (they report 124 % at low density), and many packets are found to have missed or inactive routes; shortening timers (`ACTIVE_ROUTE_TIMEOUT` 13 s, `NET_DIAMETER` 2, `NODE_TRAVERSAL_TIME` 0.01 s, `TTL_START` 2, `RREQ_RETRIES` 1) improves some delay metrics at a cost in delivery ratio (−24.5 % in their tuned set). This supports our measurement that the dominant unmodelled delay is waiting for an AODV route, not MAC queueing. Their parameter values are NOT adopted (we use stock AODV; we only vary AllowedHelloLoss/ActiveRouteTimeout/EnableHello as stress scenarios from docs/22).

## 4. Islam et al. 2010 (EFD) - read in full (PDF supplied by the user, 2026-12-20; the earlier version of this section came from a page summary)

* EFD is the expected sojourn time of a packet of traffic class j on a link l, defined with Little's formula as EFD = q̄ / (d̄acc(j) + d_trans) (eq. 3), summed over the links of a path (CEFD, eq. 5). q̄ is an EWMA of the instantaneous queue size (eq. 4, tuning parameter α, no value given; the equation as printed writes q̄(k) on both sides, which we read as a typo for q̄(k-1)). d̄acc(j) is the average medium-access delay (defer plus back-off over up to M attempts, M = 3/3/5/7 for the four 802.11e classes; eqs. 1-2) also estimated by EWMA; d_trans is the air time at the current rate (ARF assumed).
* **As printed, eq. 3 divides a queue length by a time, which does not give a delay.** With Little's law the expected sojourn time is the queue length times the service time (q̄ x (d̄acc + d_trans)); we read the paper's intent that way but this is our reading, not the paper's statement. We therefore do not use eq. 3 as written. Our own predictor (Li et al. eqs. 3-4: (Q+1) x E[T] per hop) has the same product form.
* Scope of the paper: static IEEE 802.11s mesh (HWMP), ns-2, 50 routers in 1500 m x 1500 m, UDP CBR, 15 runs per point, routing-metric comparison against ETX/ETT/Airtime/MIC on throughput, end-to-end delay and loss rate. It does not report how accurately EFD predicts the delay a packet actually experiences, and it has no mobility. It therefore supports the structure of a per-hop delay estimate (queue x medium access + transmission, EWMA-smoothed) but gives no evidence about prediction error in a FANET.
* The HWMP changes (20 % improvement threshold before a route update, RANN interval 1000 -> 1500 TU, EFD carried in PREQ) concern mesh routing and are not used here.
* What is adopted from it conceptually: the queue EWMA (also in Li et al.) and a separate medium-access-delay term, which we tested through the channel-busy fraction (kappa = 0 after calibration, section 5).

## 5. What each element of our predictor is based on

| element | status |
|---|---|
| per-hop delay = (Q+1)·E[T] summed over hops | [LIT] Li et al. eq. 3–4 |
| EWMA service time carried in the state report | [LIT] mechanism; β = 0.1 [CAL-FIT5] (β not fixed in the paper) |
| EWMA over successful frames only | [IMPL], our modification, motivated only by FIT5 (retry-limit drops inflate the EWMA); drops are handled by the loss model instead |
| smoothed queue q̄ (β = 0.1 per 0.1-s tick) | [LIT] form (eq. 16), tick and β [IMPL] |
| channel busy fraction (CBR) | [LIT]-inspired (medium-access term of EFD / back-off term of Traj-Q-GPSR); κ [CAL-FIT5] = 0 |
| bytes 40–47 of the existing 48-B report carry E[T] (three EWMAs), q̄ and CBR | [IMPL] (no frame-size change) |
| AODV route state as an observable class (source entry UP?, relay reported UP?) | [IMPL]; no paper gives a way to predict AODV route-discovery time from observable state |
| logistic miss-probability model | [IMPL] / [CAL-FIT5] |
