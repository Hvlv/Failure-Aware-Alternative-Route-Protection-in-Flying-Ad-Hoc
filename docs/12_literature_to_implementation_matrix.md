# Literature-to-implementation matrix

One block per problem; the same rows are in `12_literature_to_implementation_matrix.csv`. Papers marked '(not read in full)' were cited from abstracts or catalogue records only. Nothing here has been implemented.

## M1  1 Simulation environment

- **Current problem:** Scenario (15 UAVs, 700x700x150 m, 300 m range, 120 s) was chosen by us; no published justification for size, density or mobility.
- **Current implementation:** Custom Python netsim; 15 UAVs; one foreground message every 2 s; 61 messages per run; ranges and area tagged [IMPL]/[CAL].
- **Relevant research paper:** [Bujari et al. 2017](https://doi.org/10.1177/1550147717738192); [Cui et al. 2022](https://doi.org/10.1109/jiot.2022.3162849); [Rosati et al. 2016](https://doi.org/10.1109/TVT.2015.2414819); [Broch et al. 1998](https://doi.org/10.1145/288235.288256); [Karp & Kung 2000](https://doi.org/10.1145/345910.345953)
- **Published solution:** Published FANET studies use 3-D boxes with 40-50 nodes, 802.11b/n MAC, free-space or Nakagami propagation; for search and rescue Bujari et al. recommend randomized-search or connectivity-preserving models (BSA, GM, ST, SDPC) and call pure random models 'too unrealistic'.
- **Mathematical model:** None (descriptive). TARRAQ Table III gives the setting; Bujari Table 3 maps scenario to mobility model.
- **Parameter values:** TARRAQ: 40 UAVs, 600x600x150 m, 3-D random waypoint, 5-60 m/s, 802.11b, 300 s, 50 runs, 90% CI. QFAN (NS-2.35): 20-100 UAVs, 2000x2000x300 m, 10-40 m/s, 3-D Gauss-Markov, 802.11n, r=250 m. P-OLSR: 3 real eBee UAVs, about 57 km/h cruise. Broch: 50 nodes, 1500x300 m, 250 m, 20 m/s max, 900 s.
- **Available source code:** No repository located for TARRAQ (MATLAB) or QTAR. ns-2 mobility extensions (Broch) and ns-3/INET mobility models exist.
- **Required adaptation:** Keep our scenario as one point; add a published-style point (e.g. 40 UAVs / 600x600x150 / 802.11b-class MAC) as a sensitivity row. State mobility model and why (Bujari Table 3) in the methodology.
- **Validation procedure:** Report network graph statistics (mean degree, partition rate, link lifetime) for our scenario and compare to the published settings; no simulator-vs-simulator claim needed.
- **Limitations:** No published emergency-response FANET benchmark with a 2 s message deadline exists in the sources read. Bujari is a survey; page numbers are approximate.
- **Recommended decision:** ADOPT as framing, DO NOT claim 'validated realistic'. Describe our scenario as a stress scenario in the span of the published settings. Add the 40-UAV sensitivity point (decision D1).
- **Locator (section / equation / table / page):** Bujari: 'Application scenarios' pp.3-4, Table 1 p.12, Table 3 p.14, conclusion p.16. TARRAQ: Sec. VI-B, Table III. QFAN: Simulation section, Table 2.

## M2  2 Traffic and load

- **Current problem:** Foreground (1 msg / 2 s, 512 B) and background loads were set by us; nothing ties them to published loads or to emergency traffic.
- **Current implementation:** Foreground 61 messages/run; background load levels up to r=64 (see 11_results_round2.md); radio 2 Mbit/s; 512 B [LIT JarmRout Table IV].
- **Relevant research paper:** [Broch et al. 1998](https://doi.org/10.1145/288235.288256); [Karp & Kung 2000](https://doi.org/10.1145/345910.345953); [Cui et al. 2022](https://doi.org/10.1109/jiot.2022.3162849); [Gorczak et al. 2019](https://arxiv.org/abs/1907.12307) (preprint; no DOI); [NSF PAR 10482394](https://par.nsf.gov/servlets/purl/10482394) (Hurricane Ian drone-network study; title/authors not confirmed; no DOI); [Tickoo & Sikdar 2008](https://doi.org/10.1109/tnet.2007.904010)
- **Published solution:** Published loads are CBR flows: Broch 4 pkt/s x 10/20/30 sources, 64 B; GPSR 2 kbps x 30 flows, 64 B; TARRAQ Poisson with 1 s mean interval, 1 Mbps CBR; Tickoo UDP 1000 B with Bernoulli arrivals. Emergency traffic is described, not generated: telemetry 47 msg/s at 10-40 B (Gorczak); bulk uploads and bursts (Hurricane Ian).
- **Mathematical model:** Tickoo Eq. (32): Bernoulli arrival model. No emergency traffic generator found.
- **Parameter values:** Broch: 40/80/120 pkt/s total, 64 B. GPSR: 30 flows x 2 kbps, 64 B. Gorczak: 47 msg/s, 19.5 kbps mean, 27 message types. Tickoo: 1000 B UDP, 10 and 20 nodes.
- **Available source code:** Traffic scripts are part of ns-2 / ns-3 distributions (cbrgen, OnOffApplication); none specific to emergencies.
- **Required adaptation:** Express our background in packets/s and kbps per node and place it on the same axis as the published loads. Keep the CBR/Poisson form; do not invent an 'emergency' generator.
- **Validation procedure:** Table of aggregate offered load (pkt/s, kbps, channel utilisation) per stress level next to published values.
- **Limitations:** Published loads are mostly light; our severe-congestion levels have no published counterpart. The user already approved deliberate severe congestion (12 Dec).
- **Recommended decision:** ADOPT the reporting convention; label stress levels 'stress' not 'realistic'. No new generator.
- **Locator (section / equation / table / page):** Broch Sec. 4.2; GPSR Sec. 3.1, Table 2; TARRAQ Table III; Gorczak Sec. V; NSF PAR Secs. III, V-VI; Tickoo Eq. (32), Table I.

## M3  8 Deadlines

- **Current problem:** Deadline 2 s was our choice; no source for it.
- **Current implementation:** Deadline 2 s [IMPL]; theta_M = 1 s pilot value.
- **Relevant research paper:** [3GPP TS 22.179 V13.3.0](https://www.etsi.org/deliver/etsi_ts/122100_122199/122179/13.03.00_60/ts_122179v130300p.pdf) (standard; no DOI); [3GPP TS 22.282 V18.0.1](https://etsi.org/deliver/etsi_ts/122200_122299/122282/18.00.01_60/ts_122282v180001p.pdf) (standard; no DOI); [Gorczak et al. 2019](https://arxiv.org/abs/1907.12307) (preprint; no DOI); [Kaleem et al. 2019](https://doi.org/10.1109/mnet.2019.1800431); [NSF PAR 10482394](https://par.nsf.gov/servlets/purl/10482394) (Hurricane Ian drone-network study; title/authors not confirmed; no DOI)
- **Published solution:** No standard states a 2 s end-to-end deadline for multi-hop FANET messages. Nearest anchors: MCPTT end-to-end access time < 1000 ms (R-6.15.3.2-014); access time < 300 ms for 95% (R-6.15.3.2-012; 99% for emergency calls R-6.15.3.2-013); mouth-to-ear < 300 ms for 95% (R-6.15.3.2-015); MCData data-streaming setup < 1 s immediate and < 3 s normal (R-5.4.2-009); robot control 50 ms aerial (R-6.1.2.1.2-003). Short Data Service and file distribution have no numeric latency. Off-network MCPTT values are 'FFS' (7.11.1). Public warning notification 'within 4 seconds' (Kaleem, uncited there).
- **Mathematical model:** None.
- **Parameter values:** 1 s, 3 s, 300 ms, 50 ms as listed; reliability 95% / 99% / 99.9% (Gorczak, citing 3GPP TR 36.777).
- **Available source code:** Not applicable.
- **Required adaptation:** Report delivery ratio at deadlines 1 s, 2 s and 3 s from the same runs (no new runs needed if arrival times are stored). Keep 2 s as primary, tagged [CAL], bracketed by R-6.15.3.2-014 and R-5.4.2-009.
- **Validation procedure:** Re-score stored arrival times at the three deadlines; show whether strategy ranking is stable.
- **Limitations:** 300 ms KPIs are single-hop LTE voice; applying them to ad hoc store-and-forward messages is an analogy. TS 22.179 V13.3.0 is an old release; 22.282 is Release 18.
- **Recommended decision:** ADOPT the bracket 1 s / 3 s as sensitivity; keep 2 s primary. Do not cite 300 ms as a requirement for our messages.
- **Locator (section / equation / table / page):** TS 22.179: 6.15.3.2, 7.11.1, 7.16. TS 22.282: R-5.4.2-009, R-6.1.2.1.2-003. Gorczak Sec. I, V.A. Kaleem Sec. IV-E. NSF PAR Sec. VI(4).

## M4  3 MAC delay estimation

- **Current problem:** Delay predictor under-predicts: hop_mean x (1 + serviceScale*q) misses contention and collision drops; trigger fires on only about 2% of messages and collision drops are invisible to it.
- **Current implementation:** Predicted hop delay = (txTime + mean access 2.1 ms) x (1 + serviceScale*q), q = queue length (ideal/delayed/local/table/none information models). serviceScale x4 raised recall 14->56% but cut precision 46->39%.
- **Relevant research paper:** [Arafat & Moh 2022](https://doi.org/10.1109/JIOT.2021.3089759) (not read in full); QMR as quoted by [Lansky et al. 2022](https://doi.org/10.1038/s41598-022-20353-x); [Tickoo & Sikdar 2008](https://doi.org/10.1109/tnet.2007.904010); [Bianchi 2000](https://doi.org/10.1109/49.840210); [Wang & Garcia-Luna-Aceves 2002](https://doi.org/10.1109/icnp.2002.1181387)
- **Published solution:** (a) Measurement-based: link delay t = D_que + D_mac, with D_mac taken from the time until the next hop's ACK (QMR, quoted by Lansky et al.; QTAR uses MAC and queuing delay in its reward). (b) Analytic: Tickoo-Sikdar derive the service-time pgf B(z) = Y(z)L(z) for unsaturated 802.11 DCF and mean system time of a G/G/1 queue. (c) Bianchi gives saturation collision probability p and tau.
- **Mathematical model:** Lansky Eq. (12): t(i,i+1) = D_que + D_mac. Tickoo Eqs. (22) B(z)=Y(z)L(z), (25) mean system time V = 1 - F + B'(1) + [A'(1)^2 B''(1) + A''(1)B'(1)] / (2A'(1)[1 - A'(1)B'(1)]), (26) Q = A'(1)V, collision probability Eq. (6), fixed point Eqs. (8),(10),(11). Bianchi Eqs. (7) and (9) (bodies not in the extracted text).
- **Parameter values:** Tickoo Table I: 2 Mbps, slot 20 us, SIFS 10 us, DIFS 50 us, RTS 44 B, CTS 38 B; CWmin/CWmax/ACK size not given. QTAR smoothing factor and measurement window: NOT OBTAINED (full text not read).
- **Available source code:** None located for QTAR/QMR. Tickoo has no code. ns-3/INET can generate measured delays.
- **Required adaptation:** Measured model: each node keeps a per-neighbour EWMA of (ACK time - handoff time) and shares it in Hello; this needs ACK frames in netsim (see M6). Analytic model: needs hidden-terminal and retry-limit extensions that Tickoo and Bianchi explicitly omit.
- **Validation procedure:** Compare predicted vs realised hop delay (bias, RMSE, recall/precision of the trigger) on calibration seeds 1-10 only; cross-check realised delay distribution against ns-3 in micro-scenarios (M15).
- **Limitations:** QTAR's own estimator equation was not read; QTAR/QMR are routing protocols whose reward, not their estimator, was validated against delay and PDR. Tickoo: no hidden terminal, retries neglected, Bernoulli arrivals. Bianchi: saturation, ideal channel.
- **Recommended decision:** OBTAIN the QTAR (and QMR) PDF, then ADOPT the measurement-based estimator as an additional information model. Keep the current predictor and its results. Do not tune smoothing to favour LT.
- **Locator (section / equation / table / page):** Lansky Eq. (12) (Related work / Methods); Tickoo Secs. III-A, III-B, Eqs. (6),(8),(10)-(11),(22),(25)-(26), Table I, Figs. 4-6; Bianchi pp.537-541, Eqs. (7),(9)-(13), Table I; QTAR: not located.

## M5  4 Collisions and hidden terminals

- **Current problem:** Hidden-terminal collision model is ours; it has never been compared with a validated model, and collision drops are 53% of failures at r=64.
- **Current implementation:** Slot 13 us, cwMin 15, cwCapExp 6, hidden terminals by geometry, no capture, no RTS/CTS.
- **Relevant research paper:** [Broch et al. 1998](https://doi.org/10.1145/288235.288256); [Wang & Garcia-Luna-Aceves 2002](https://doi.org/10.1109/icnp.2002.1181387); [Bianchi 2000](https://doi.org/10.1109/49.840210); [Tickoo & Sikdar 2008](https://doi.org/10.1109/tnet.2007.904010); [Eckhoff et al. 2012](https://doi.org/10.1109/VETECS.2012.6240064) (not read in full)
- **Published solution:** Broch et al. model capture (a packet survives if >= 10 dB stronger), carrier sense and RTS/CTS+ACK for unicast; broadcasts have none. Wang & Garcia-Luna-Aceves give a Markov model with hidden area B(r) = pi R^2 - 2R^2 q(r/2R), q(t) = arccos(t) - t sqrt(1-t^2), validated against GloMoSim. Bianchi and Tickoo exclude hidden terminals.
- **Mathematical model:** Wang Eq. (2): pi_s = P_ws / (2 - (1-p')e^{-p'N}); P_ws = P1 P2 P3 P4(r), P3 = e^{-p'N}, P4(r) = e^{-p' lambda B(r)(2 l_rts + 1)}. Eq. (3) throughput.
- **Parameter values:** Broch: 250 m range, capture threshold 10 dB. Wang: 2 Mbps, 1460 B data, tau 21 us, RTS 272 us, CTS/ACK 248 us, N = 3, 5, 8, 50 topologies.
- **Available source code:** ns-2 CMU wireless extensions (Broch); GloMoSim (Wang); ns-3 and INET have hidden-node examples.
- **Required adaptation:** Add an optional capture threshold only if a published value is adopted; otherwise keep 'no capture' and say so. Compare our hidden-terminal collision probability with Wang Eq. (2) in a regular topology.
- **Validation procedure:** Reproduce Wang's N = 3, 5, 8 ring topology in netsim with RTS/CTS on and off and compare success probability; replicate in ns-3 (M15).
- **Limitations:** Wang model is saturated and approximate for 802.11 (its own 'not rigorous' Eq. (4) with a measured factor beta; Fig. 8 beta values disagree with Table 3). Eckhoff et al.: generic 802.11b models deviate in dense scenarios (abstract only).
- **Recommended decision:** ADOPT Wang et al. as the analytic cross-check and Broch as the descriptive reference; keep our collision model. Decision D3 on capture.
- **Locator (section / equation / table / page):** Broch Secs. 2.1-2.2, 6.3; Wang Secs. 2, 4, Eqs. (1)-(4), Tables 1-3, Figs. 6-8; Bianchi p.537-539; Tickoo Sec. III (hidden node 'not considered').

## M6  4 ACKs, retransmissions, RTS/CTS

- **Current problem:** No ACK frames; retry limit 3 (4 attempts/hop) is [IMPL]; RTS/CTS and channel error untested.
- **Current implementation:** Stop-and-wait CSMA/CA, retryLimit 3, no ACK airtime, no RTS/CTS.
- **Relevant research paper:** [Broch et al. 1998](https://doi.org/10.1145/288235.288256); [Karp & Kung 2000](https://doi.org/10.1145/345910.345953); [Bianchi 2000](https://doi.org/10.1109/49.840210); [Tickoo & Sikdar 2008](https://doi.org/10.1109/tnet.2007.904010); [ns-3 wifi-hidden-terminal example](https://www.nsnam.org/docs/release/3.42/doxygen/d0/dd0/wifi-hidden-terminal_8cc_source.html) (software example); [INET hidden-node showcase](https://inet.omnetpp.org/docs/showcases/wireless/hiddennode/doc) and [INET Aodv module](https://doc.omnetpp.org/inet/api-4.2.0/neddoc/inet.routing.aodv.Aodv.html) (software documentation)
- **Published solution:** Broch: unicast = RTS/CTS + data + ACK; retry exhaustion = link failure. GPSR: an 802.11 retry-exceeded failure is treated as the neighbour having left range, and queued packets for it are re-forwarded. Default retry limit 7 appears only in a secondary paper (arXiv 1604.05255); the standard text was not read. ns-3 enables RTS/CTS by lowering RtsCtsThreshold (100 vs 2200 in the hidden-terminal example).
- **Mathematical model:** Bianchi: backoff stages 0..m, W_i = 2^i W capped at 2^m W (Eq. 1); retry drop not modelled.
- **Parameter values:** Retry limit 7 [secondary source only]; Bianchi m = 6 in Figs. 9-10; ns-3 RtsCtsThreshold 100 / 2200.
- **Available source code:** ns-3 wifi module and example; INET showcase (links above).
- **Required adaptation:** Add ACK airtime (SIFS + ACK) and make retry limit a parameter with 7 as the reference value; run RTS/CTS on/off as a sensitivity, not as a default.
- **Validation procedure:** Hidden-terminal micro-scenario in ns-3 (3 nodes, 3 Mbps CBR, RTS/CTS on/off): compare throughput and drops with netsim in the same topology.
- **Limitations:** IEEE 802.11 standard text not read; retry limit and ACK timing values need confirmation from it.
- **Recommended decision:** OBTAIN the 802.11 text (or an authoritative secondary), then ADOPT retry limit 7 and ACK airtime as the reference configuration; keep retry 3 results as a sensitivity row.
- **Locator (section / equation / table / page):** Broch Secs. 2.2, 6.3; GPSR Secs. 2.1, 2.5; Bianchi Eq. (1), pp.538-539; ns-3 example experiment(); arXiv 1604.05255 Sec. B (secondary).

## M7  5 Position prediction and stale information

- **Current problem:** Positions seen by a node are stale between Hello messages; our predictor uses tabled information.
- **Current implementation:** Gossip Hello tables, QTAR-style interval tau*L_HT with tau = 0.5; information models ideal/delayed/local/table/none.
- **Relevant research paper:** [Cui et al. 2022](https://doi.org/10.1109/jiot.2022.3162849); [Rosati et al. 2016](https://doi.org/10.1109/TVT.2015.2414819); [Karp & Kung 2000](https://doi.org/10.1145/345910.345953); [Bohacek et al. 2005](https://doi.org/10.1109/wiopt.2005.34); [Su et al. 2001](https://doi.org/10.1002/nem.386) (not read in full)
- **Published solution:** TARRAQ: Kalman filter for position/velocity (state model Eq. 35, predict/update Eqs. 36-40); total link duration T^wl = (2R/v)|sin psi sin beta cos(theta-alpha) + cos psi cos beta| (Eq. 11); residual link duration = total - elapsed (Eqs. 41-42); neighbour deleted when residual duration reaches zero. P-OLSR: GPS position in Hello (+8 B), GPS error injected in emulation. GPSR: positions piggybacked on data packets. Bohacek: link lifetimes only 'moderately' predictable.
- **Mathematical model:** TARRAQ Eqs. (11), (35)-(42). Link expiration time (Su et al.; formula only seen second-hand in arXiv 1412.8103) D = [-(ab+cd) + sqrt((a^2+c^2) r^2 - (ad-bc)^2)] / (a^2+c^2).
- **Parameter values:** TARRAQ: 40 UAVs, 5-60 m/s. P-OLSR Hello +8 B. GPSR piggyback 12 B per data packet. Bohacek: relative MSE; all factors together cut error variance by about 60%.
- **Available source code:** None located for TARRAQ; P-OLSR daemon is open source (OLSRd fork, SMAVNET project).
- **Required adaptation:** Inject GPS error (P-OLSR) and optionally piggyback position on data packets (GPSR) as separate switches; use residual-duration test (TARRAQ Eq. 41) as one candidate backup-path lifetime estimate.
- **Validation procedure:** Measure predicted vs actual link lifetime error in netsim (bias, RMSE) on calibration seeds; compare with the Bohacek-style relative MSE.
- **Limitations:** Su et al. and the LET formula were not read in primary form. Bohacek does not analyse error vs prediction horizon and uses pedestrian/urban mobility, not UAVs.
- **Recommended decision:** ADOPT TARRAQ Eqs. (11),(41)-(42) as the link-lifetime model to compare with our current one; GPS error as a sensitivity.
- **Locator (section / equation / table / page):** TARRAQ Sec. IV-A2, Sec. V-B1/B2, Eqs. (11),(35)-(42); P-OLSR Sec. III-B, Sec. VI-A; GPSR Sec. 2.1; Bohacek Secs. 3, 5, 7, Tables 2-6.

## M8  6 Hello intervals and neighbour timeouts

- **Current problem:** Hello interval and timeout values are ours; unexplained Hello count (4574 on channel vs 2981 analytic).
- **Current implementation:** Interval tau*L_HT (tau = 0.5), gossip entries 12 B + 36 B/entry, overhead 0.56% air time per node.
- **Relevant research paper:** [RFC 3561](https://doi.org/10.17487/RFC3561); [Karp & Kung 2000](https://doi.org/10.1145/345910.345953); [Cui et al. 2022](https://doi.org/10.1109/jiot.2022.3162849); [Rosati et al. 2016](https://doi.org/10.1109/TVT.2015.2414819); [Mahmud & Cho 2019](https://doi.org/10.1109/ACCESS.2019.2917075) (not read in full); [Lansky et al. 2022](https://doi.org/10.1038/s41598-022-20353-x)
- **Published solution:** RFC 3561: HELLO_INTERVAL 1000 ms, ALLOWED_HELLO_LOSS 2, hello is optional and sent only if no broadcast in the last interval (Sec. 6.9). GPSR: beacon every B s, jittered uniformly in [0.5B, 1.5B], neighbour dropped after 4.5B (three times the maximum jittered interval), B = 1.0/1.5/3.0 s. TARRAQ: adaptive sensing interval from expected sensing delay E_SD = T_S/(1-e^{-eta T_S}) - 1/eta <= delta T_S, delta 0.55/0.65; MPVR baseline SI = 1000 ms, jitter [0.5SI,1.5SI], ET = 3x max. P-OLSR: HI 0.5 s in field test.
- **Mathematical model:** TARRAQ Eq. (34) and Algorithm 1 line 8; RFC lifetime = ALLOWED_HELLO_LOSS x HELLO_INTERVAL.
- **Parameter values:** RFC 1 s / 2 losses (timeout 2 s). GPSR B=1.5 s -> timeout 6.75 s. MPVR SI 1 s -> ET 4.5 s. P-OLSR 0.5 s. Q-FANET-style entry expiry 300 ms (arXiv 2408.09109, not primary for QTAR).
- **Available source code:** ns-3 AODV (HelloInterval default 1 s) and OLSR; INET Aodv.
- **Required adaptation:** Check that our Hello is jittered over [0.5,1.5]x; add RFC and GPSR timeouts as named configurations; resolve the 4574 vs 2981 discrepancy first (it may be unjittered synchronous Hellos colliding).
- **Validation procedure:** Hello count and delivery ratio vs interval B in {0.5, 1, 1.5, 3} s on calibration seeds; compare with GPSR Fig. 9-10 trend (longer B lowers delivery slightly).
- **Limitations:** TARRAQ and QTAR adaptive formulas need link-lifetime estimates; the QTAR interval formula was not read.
- **Recommended decision:** ADOPT GPSR/RFC defaults (B = 1-1.5 s, jitter, 3-4.5x timeout) as the reference; keep tau*L_HT as the QTAR-style variant and report both.
- **Locator (section / equation / table / page):** RFC 3561 Secs. 6.9-6.10, 10; GPSR Sec. 2.1, Figs. 9-10; TARRAQ Secs. V-A2, VI-B3, Eq. (34); P-OLSR Sec. V-B.

## M9  6 Topology information dissemination

- **Current problem:** Two-hop (gossip) tables add overhead; no published check that our entry size and gossip rule are reasonable.
- **Current implementation:** Gossip tables in Hello, 36 B per entry.
- **Relevant research paper:** [Arafat & Moh 2022](https://doi.org/10.1109/JIOT.2021.3089759) (not read in full); [Rosati et al. 2016](https://doi.org/10.1109/TVT.2015.2414819); [Karp & Kung 2000](https://doi.org/10.1145/345910.345953)
- **Published solution:** QTAR builds a two-hop neighbour table from Hello contents (neighbour ID, position, velocity, link holding time; ResearchGate abstract fragment only). P-OLSR adds 8 B per Hello and relative speed per neighbour entry. GPSR sends only ID + position, two 4-byte floats (one-hop).
- **Mathematical model:** None.
- **Parameter values:** P-OLSR: Hello +8 B; GPSR beacon: ID + 2x4 B. Survey notes QTAR 'provides a higher control overhead than others' (Electronics 11(7):1099).
- **Available source code:** P-OLSR open-source daemon.
- **Required adaptation:** Report control overhead as % air time per node next to these designs; consider one-hop-only variant as a sensitivity.
- **Validation procedure:** Overhead (% air time) vs delivery ratio for one-hop vs two-hop Hello.
- **Limitations:** QTAR's Hello format not read in full.
- **Recommended decision:** KEEP current gossip design; add a one-hop (GPSR-style) sensitivity. No new mechanism.
- **Locator (section / equation / table / page):** P-OLSR Sec. III-B, Figs. 2 and 4; GPSR Sec. 2.1.

## M10  7 Route discovery

- **Current problem:** RREQ constants are ours (rreqWait 20 ms, rreqTimeout 0.5 s); RREQ discovery collapses under background load (primary TDR 58.7% vs 87.7% after discovery).
- **Current implementation:** JarmRout-style RREQ/RREP flood, rreqWait 20 ms, rreqTimeout 0.5 s [IMPL].
- **Relevant research paper:** [RFC 3561](https://doi.org/10.17487/RFC3561); [ns-3 AODV model documentation](https://www.nsnam.org/docs/models/html/aodv.html) and [aodv-routing-protocol.cc](https://www.nsnam.org/docs/release/3.37/doxygen/da/d22/aodv-routing-protocol_8cc_source.html) (software documentation, not peer reviewed); [Broch et al. 1998](https://doi.org/10.1145/288235.288256)
- **Published solution:** AODV: expanding ring search, TTL_START 1, TTL_INCREMENT 2, TTL_THRESHOLD 7, RING_TRAVERSAL_TIME = 2 x NODE_TRAVERSAL_TIME x (TTL + TIMEOUT_BUFFER), RREQ_RETRIES 2, binary exponential backoff on retries (Sec. 6.3), RREQ_RATELIMIT 10/s. Broch: routing packets go at the head of the interface queue (Sec. 3). ns-3 uses the same constants.
- **Mathematical model:** NET_TRAVERSAL_TIME = 2 x NODE_TRAVERSAL_TIME x NET_DIAMETER; PATH_DISCOVERY_TIME = 2 x NET_TRAVERSAL_TIME.
- **Parameter values:** NODE_TRAVERSAL_TIME 40 ms, NET_DIAMETER 35, so NET_TRAVERSAL_TIME = 2.8 s and PATH_DISCOVERY_TIME = 5.6 s (computed from the RFC constants); ring waits 0.24/0.40/0.56/0.72 s for TTL 1/3/5/7; retry waits 2.8, 5.6, 11.2 s. A published ns-3 study used NET_DIAMETER 5 (0.4 s).
- **Available source code:** ns-3 src/aodv; INET Aodv; ns-2 AODV.
- **Required adaptation:** Make RFC defaults a named configuration. Note that with NET_DIAMETER 35 a full-network retry already exceeds our 2 s deadline, so a diameter appropriate to 15 nodes (5) must be justified and reported. Give RREQ/RREP priority at the queue head (Broch).
- **Validation procedure:** Discovery latency and success vs load in netsim vs ns-3 AODV with matched constants (M15).
- **Limitations:** RFC constants are for general ad hoc networks, not 15-UAV networks; Sec. 6.4 ring-search detail was not extracted.
- **Recommended decision:** ADOPT RFC 3561 constants (with NET_DIAMETER stated) as the reference discovery; keep 20 ms / 0.5 s as a labelled variant.
- **Locator (section / equation / table / page):** RFC 3561 Sec. 6.3, Sec. 10 (table pp.31-32); ns-3 aodv-routing-protocol.cc constructor; Broch Sec. 3.

## M11  7 No-route handling

- **Current problem:** What to do when no route exists was our choice: wait recovers 23-54% of no-route messages vs fail.
- **Current implementation:** Modes 'wait' and 'fail' (diagnostic).
- **Relevant research paper:** [RFC 3561](https://doi.org/10.17487/RFC3561); [ns-3 AODV model documentation](https://www.nsnam.org/docs/models/html/aodv.html) and [aodv-routing-protocol.cc](https://www.nsnam.org/docs/release/3.37/doxygen/da/d22/aodv-routing-protocol_8cc_source.html) (software documentation, not peer reviewed); [Broch et al. 1998](https://doi.org/10.1145/288235.288256)
- **Published solution:** RFC 3561 Sec. 6.3: waiting packets SHOULD be buffered FIFO; after RREQ_RETRIES attempts at maximum TTL they SHOULD be dropped and Destination Unreachable reported. ns-3 buffers all packets during discovery (queue length 64). Broch: 50-packet buffer per on-demand protocol in addition to a 50-packet interface queue.
- **Mathematical model:** None.
- **Parameter values:** Buffer 50 (Broch), 64 (ns-3), FIFO.
- **Available source code:** ns-3, ns-2.
- **Required adaptation:** Make 'wait' with FIFO buffer, retry schedule from M10 and drop after retries the default; 'fail' becomes a diagnostic.
- **Validation procedure:** Delivery ratio of no-route messages: netsim wait vs ns-3 AODV buffering.
- **Limitations:** Buffer time limit not extracted.
- **Recommended decision:** ADOPT 'wait' as default (it matches the RFC).
- **Locator (section / equation / table / page):** RFC 3561 Sec. 6.3; Broch Sec. 2.4; ns-3 AODV model description.

## M12  7 Route maintenance

- **Current problem:** Behaviour on link break (MAC retry exhaustion) is ours.
- **Current implementation:** Retry exhaustion drops the packet (4 attempts/hop).
- **Relevant research paper:** [Karp & Kung 2000](https://doi.org/10.1145/345910.345953); [RFC 3561](https://doi.org/10.17487/RFC3561)
- **Published solution:** GPSR: retry-exceeded is treated like a beacon timeout, neighbour removed, queued packets re-forwarded; the authors say this virtually eliminated what looked like MAC contention loss under high mobility. RFC 3561 Sec. 6.10: link-layer failure notification preferred; otherwise passive acknowledgement or probing.
- **Mathematical model:** None.
- **Parameter values:** GPSR timeout 4.5B; RFC ALLOWED_HELLO_LOSS 2.
- **Available source code:** ns-2 GPSR (Karp site), ns-3 AODV.
- **Required adaptation:** Add 're-forward on MAC failure' as an option and report its effect.
- **Validation procedure:** Delivery ratio with and without re-forwarding on calibration seeds.
- **Limitations:** GPSR code availability not confirmed.
- **Recommended decision:** ADOPT as an option; test before making it default.
- **Locator (section / equation / table / page):** GPSR Secs. 2.1, 2.5; RFC 3561 Sec. 6.10, 6.11.

## M13  9 Selective duplication budget

- **Current problem:** At most one extra copy; copy count not justified by a published rule.
- **Current implementation:** Risk-triggered second copy (trigger fires on about 2% of messages); LT uses about 40% fewer copies than ND/SS in forced trigger.
- **Relevant research paper:** [Spyropoulos et al. 2008](https://doi.org/10.1109/TNET.2007.897964); [Tsirigos & Haas 2001](https://doi.org/10.1109/35.965371), [2004a](https://doi.org/10.1109/twc.2003.821207), [2004b](https://doi.org/10.1109/twc.2004.825355) (none read in full); [Marina & Das 2006](https://doi.org/10.1002/wcm.432) (not read in full); [Pearlman et al. 2000](https://doi.org/10.1109/mobhoc.2000.869207) (not read in full)
- **Published solution:** Spray and Wait: L copies in a spray phase, binary spraying halves the copies at each handover; L chosen from a target expected delay. Tsirigos & Haas: split packets over disjoint paths with diversity coding (abstracts only). None of these triggers duplication from a predicted risk of missing a deadline.
- **Mathematical model:** Spyropoulos Lemma 4.2 Eq. (2) (source spray upper bound with harmonic number H_L), Lemma 5.1 (minimum L for delay <= a E_D depends on a and N only), Theorem 4.1.
- **Parameter values:** Binary S&W copies about 10-15% of N in simulations.
- **Available source code:** No repository for Spray and Wait was located or checked in this review.
- **Required adaptation:** Vary the extra-copy budget k = 1, 2 as an ablation; do not claim S&W theory applies (it assumes infinite bandwidth and no contention, Sec. VII).
- **Validation procedure:** Copies per delivered message and delivery ratio vs k.
- **Limitations:** Spray and Wait validated with about 20% error under contention (Fig. 2). Tsirigos-Haas and AOMDV not read in full.
- **Recommended decision:** KEEP the 1-copy budget as the main design; add k = 2 ablation. Honest statement: no published precedent was found for risk-triggered single duplication.
- **Locator (section / equation / table / page):** Spyropoulos Sec. III-A Def. 3.1, Sec. IV-A Def. 4.1, Thm 4.1, Lemmas 4.2, 5.1, Fig. 2, Sec. VII.

## M14  9 Backup-path selection

- **Current problem:** Backup pool does not require node-disjointness; ND and SS definitions are ours.
- **Current implementation:** ND = no shared relays; SS = spatial separation; LT = lifetime rule; BR = better single path.
- **Relevant research paper:** [Meghanathan 2010](https://doi.org/10.5121/ijwmn.2010.2402); [Marina & Das 2006](https://doi.org/10.1002/wcm.432) (not read in full); [Pearlman et al. 2000](https://doi.org/10.1109/mobhoc.2000.869207) (not read in full); [Tsirigos & Haas 2001](https://doi.org/10.1109/35.965371), [2004a](https://doi.org/10.1109/twc.2003.821207), [2004b](https://doi.org/10.1109/twc.2004.825355) (none read in full)
- **Published solution:** Meghanathan defines link-disjoint, node-disjoint and zone-disjoint (intermediate nodes of one path are not neighbours of those of another) and measures them on mobility traces. AOMDV computes link-disjoint loop-free paths using advertised hop counts (abstract only).
- **Mathematical model:** Definitions in Meghanathan Sec. 1; iterative removal in Sec. 3, Figs. 1-3.
- **Parameter values:** 1000x1000 m, 50/100/150 nodes, 250 m, RWP v_max 10/30/50 m/s, 1000 s, 15 pairs, 10 traces. Paths per set: 4-6 (low density), about 18-21 (high). Zone-disjoint at most 2. Node-disjoint sets last 80-120% longer than single path at low density.
- **Available source code:** None located.
- **Required adaptation:** Align ND with 'node-disjoint' and SS with 'zone-disjoint' as defined there, or state the difference. Record how often each exists in our 15-node scenario.
- **Validation procedure:** Count per message how many node-disjoint/zone-disjoint backups exist; report the fraction without one.
- **Limitations:** Topology-only study (no MAC contention); Pearlman not read.
- **Recommended decision:** ADOPT the published definitions for naming and counting; keep our strategies.
- **Locator (section / equation / table / page):** Meghanathan Secs. 1, 3, 4.3-4.5, Table 1, Figs. 4-9.

## M15  Simulator cross-validation

- **Current problem:** No independent check of netsim.
- **Current implementation:** Unit tests (26/13/9) and regression T0; no external reference.
- **Relevant research paper:** [ns-3 wifi-hidden-terminal example](https://www.nsnam.org/docs/release/3.42/doxygen/d0/dd0/wifi-hidden-terminal_8cc_source.html) (software example); [ns-3 AODV model documentation](https://www.nsnam.org/docs/models/html/aodv.html) and [aodv-routing-protocol.cc](https://www.nsnam.org/docs/release/3.37/doxygen/da/d22/aodv-routing-protocol_8cc_source.html) (software documentation, not peer reviewed); [INET hidden-node showcase](https://inet.omnetpp.org/docs/showcases/wireless/hiddennode/doc) and [INET Aodv module](https://doc.omnetpp.org/inet/api-4.2.0/neddoc/inet.routing.aodv.Aodv.html) (software documentation); [Broch et al. 1998](https://doi.org/10.1145/288235.288256)
- **Published solution:** Broch validated ns-2 by checking no data collisions with all nodes in range, independent implementations of AODV/DSDV, and under 0.01% unaccounted packets. ns-3 provides a hidden-terminal example, AODV (RFC 3561) and OLSR modules; INET provides AODV, an 802.11 model and a hidden-node showcase.
- **Mathematical model:** None.
- **Parameter values:** ns-3 example: 3 nodes, 50 dB links, 200 dB default loss, 802.11b, ConstantRateWifiManager, 3 Mbps OnOff, 10 s runs, RtsCtsThreshold 100/2200.
- **Available source code:** ns-3 and INET open source; installation not yet tested in this workspace.
- **Required adaptation:** Three micro-scenarios, same topology and traffic in both: (1) hidden terminals, RTS/CTS off/on; (2) 2-hop chain delay vs load; (3) AODV discovery latency with matched constants. Compare collision counts, delivery ratio and delay distributions.
- **Validation procedure:** Agreement within a pre-stated tolerance on calibration seeds only; never on 1001-1030.
- **Limitations:** ns-3 and netsim differ in PHY (SNR-based vs geometry); exact agreement is not expected. A shared-assumption error would not be detected.
- **Recommended decision:** ADOPT as the validation route, after decisions D2-D4; do not replace netsim.
- **Locator (section / equation / table / page):** Broch Secs. 4.4-4.5; ns-3 example experiment(); ns-3 AODV constructor; INET showcase page.

