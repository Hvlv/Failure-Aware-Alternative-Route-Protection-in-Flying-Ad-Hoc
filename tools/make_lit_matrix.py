"""Builds docs/12_literature_to_implementation_matrix.csv and .md from the rows below.
Literature review only: this script reads nothing from the simulator and changes nothing in it."""
import csv, os, sys

D = "https://doi.org/"
L = {
 "QTAR": "[Arafat & Moh 2022](%s10.1109/JIOT.2021.3089759) (not read in full)" % D,
 "TARRAQ": "[Cui et al. 2022](%s10.1109/jiot.2022.3162849)" % D,
 "POLSR": "[Rosati et al. 2016](%s10.1109/TVT.2015.2414819)" % D,
 "BUJARI": "[Bujari et al. 2017](%s10.1177/1550147717738192)" % D,
 "BIANCHI": "[Bianchi 2000](%s10.1109/49.840210)" % D,
 "TICKOO": "[Tickoo & Sikdar 2008](%s10.1109/tnet.2007.904010)" % D,
 "WANG": "[Wang & Garcia-Luna-Aceves 2002](%s10.1109/icnp.2002.1181387)" % D,
 "ECKHOFF": "[Eckhoff et al. 2012](%s10.1109/VETECS.2012.6240064) (not read in full)" % D,
 "GPSR": "[Karp & Kung 2000](%s10.1145/345910.345953)" % D,
 "BROCH": "[Broch et al. 1998](%s10.1145/288235.288256)" % D,
 "RFC3561": "[RFC 3561](%s10.17487/RFC3561)" % D,
 "SPRAY": "[Spyropoulos et al. 2008](%s10.1109/TNET.2007.897964)" % D,
 "AOMDV": "[Marina & Das 2006](%s10.1002/wcm.432) (not read in full)" % D,
 "MEGH": "[Meghanathan 2010](%s10.5121/ijwmn.2010.2402)" % D,
 "TSIRIGOS": "[Tsirigos & Haas 2001](%s10.1109/35.965371), [2004a](%s10.1109/twc.2003.821207), [2004b](%s10.1109/twc.2004.825355) (none read in full)" % (D, D, D),
 "PEARLMAN": "[Pearlman et al. 2000](%s10.1109/mobhoc.2000.869207) (not read in full)" % D,
 "SULEE": "[Su et al. 2001](%s10.1002/nem.386) (not read in full)" % D,
 "BOHACEK": "[Bohacek et al. 2005](%s10.1109/wiopt.2005.34)" % D,
 "QFAN": "[Lansky et al. 2022](%s10.1038/s41598-022-20353-x)" % D,
 "GORCZAK": "[Gorczak et al. 2019](https://arxiv.org/abs/1907.12307) (preprint; no DOI)",
 "KALEEM": "[Kaleem et al. 2019](%s10.1109/mnet.2019.1800431)" % D,
 "HELLO": "[Mahmud & Cho 2019](%s10.1109/ACCESS.2019.2917075) (not read in full)" % D,
 "TS22179": "[3GPP TS 22.179 V13.3.0](https://www.etsi.org/deliver/etsi_ts/122100_122199/122179/13.03.00_60/ts_122179v130300p.pdf) (standard; no DOI)",
 "TS22282": "[3GPP TS 22.282 V18.0.1](https://etsi.org/deliver/etsi_ts/122200_122299/122282/18.00.01_60/ts_122282v180001p.pdf) (standard; no DOI)",
 "NSFPAR": "[NSF PAR 10482394](https://par.nsf.gov/servlets/purl/10482394) (Hurricane Ian drone-network study; title/authors not confirmed; no DOI)",
 "NS3AODV": "[ns-3 AODV model documentation](https://www.nsnam.org/docs/models/html/aodv.html) and [aodv-routing-protocol.cc](https://www.nsnam.org/docs/release/3.37/doxygen/da/d22/aodv-routing-protocol_8cc_source.html) (software documentation, not peer reviewed)",
 "NS3HID": "[ns-3 wifi-hidden-terminal example](https://www.nsnam.org/docs/release/3.42/doxygen/d0/dd0/wifi-hidden-terminal_8cc_source.html) (software example)",
 "INETHID": "[INET hidden-node showcase](https://inet.omnetpp.org/docs/showcases/wireless/hiddennode/doc) and [INET Aodv module](https://doc.omnetpp.org/inet/api-4.2.0/neddoc/inet.routing.aodv.Aodv.html) (software documentation)",
}

COLS = ["ID", "Topic", "Current problem", "Current implementation", "Relevant research paper",
        "Published solution", "Mathematical model", "Parameter values", "Available source code",
        "Required adaptation", "Validation procedure", "Limitations", "Recommended decision",
        "Locator (section / equation / table / page)"]

R = []
def row(**k): R.append([k.get(c, "") for c in ["id","topic","problem","impl","paper","solution","model","params","code","adapt","valid","limits","decision","locator"]])

row(id="M1", topic="1 Simulation environment",
 problem="Scenario (15 UAVs, 700x700x150 m, 300 m range, 120 s) was chosen by us; no published justification for size, density or mobility.",
 impl="Custom Python netsim; 15 UAVs; one foreground message every 2 s; 61 messages per run; ranges and area tagged [IMPL]/[CAL].",
 paper=f"{L['BUJARI']}; {L['TARRAQ']}; {L['POLSR']}; {L['BROCH']}; {L['GPSR']}",
 solution="Published FANET studies use 3-D boxes with 40-50 nodes, 802.11b/n MAC, free-space or Nakagami propagation; for search and rescue Bujari et al. recommend randomized-search or connectivity-preserving models (BSA, GM, ST, SDPC) and call pure random models 'too unrealistic'.",
 model="None (descriptive). TARRAQ Table III gives the setting; Bujari Table 3 maps scenario to mobility model.",
 params="TARRAQ: 40 UAVs, 600x600x150 m, 3-D random waypoint, 5-60 m/s, 802.11b, 300 s, 50 runs, 90% CI. QFAN (NS-2.35): 20-100 UAVs, 2000x2000x300 m, 10-40 m/s, 3-D Gauss-Markov, 802.11n, r=250 m. P-OLSR: 3 real eBee UAVs, about 57 km/h cruise. Broch: 50 nodes, 1500x300 m, 250 m, 20 m/s max, 900 s.",
 code="No repository located for TARRAQ (MATLAB) or QTAR. ns-2 mobility extensions (Broch) and ns-3/INET mobility models exist.",
 adapt="Keep our scenario as one point; add a published-style point (e.g. 40 UAVs / 600x600x150 / 802.11b-class MAC) as a sensitivity row. State mobility model and why (Bujari Table 3) in the methodology.",
 valid="Report network graph statistics (mean degree, partition rate, link lifetime) for our scenario and compare to the published settings; no simulator-vs-simulator claim needed.",
 limits="No published emergency-response FANET benchmark with a 2 s message deadline exists in the sources read. Bujari is a survey; page numbers are approximate.",
 decision="ADOPT as framing, DO NOT claim 'validated realistic'. Describe our scenario as a stress scenario in the span of the published settings. Add the 40-UAV sensitivity point (decision D1).",
 locator="Bujari: 'Application scenarios' pp.3-4, Table 1 p.12, Table 3 p.14, conclusion p.16. TARRAQ: Sec. VI-B, Table III. QFAN: Simulation section, Table 2.")

row(id="M2", topic="2 Traffic and load",
 problem="Foreground (1 msg / 2 s, 512 B) and background loads were set by us; nothing ties them to published loads or to emergency traffic.",
 impl="Foreground 61 messages/run; background load levels up to r=64 (see 11_results_round2.md); radio 2 Mbit/s; 512 B [LIT JarmRout Table IV].",
 paper=f"{L['BROCH']}; {L['GPSR']}; {L['TARRAQ']}; {L['GORCZAK']}; {L['NSFPAR']}; {L['TICKOO']}",
 solution="Published loads are CBR flows: Broch 4 pkt/s x 10/20/30 sources, 64 B; GPSR 2 kbps x 30 flows, 64 B; TARRAQ Poisson with 1 s mean interval, 1 Mbps CBR; Tickoo UDP 1000 B with Bernoulli arrivals. Emergency traffic is described, not generated: telemetry 47 msg/s at 10-40 B (Gorczak); bulk uploads and bursts (Hurricane Ian).",
 model="Tickoo Eq. (32): Bernoulli arrival model. No emergency traffic generator found.",
 params="Broch: 40/80/120 pkt/s total, 64 B. GPSR: 30 flows x 2 kbps, 64 B. Gorczak: 47 msg/s, 19.5 kbps mean, 27 message types. Tickoo: 1000 B UDP, 10 and 20 nodes.",
 code="Traffic scripts are part of ns-2 / ns-3 distributions (cbrgen, OnOffApplication); none specific to emergencies.",
 adapt="Express our background in packets/s and kbps per node and place it on the same axis as the published loads. Keep the CBR/Poisson form; do not invent an 'emergency' generator.",
 valid="Table of aggregate offered load (pkt/s, kbps, channel utilisation) per stress level next to published values.",
 limits="Published loads are mostly light; our severe-congestion levels have no published counterpart. The user already approved deliberate severe congestion (12 Dec).",
 decision="ADOPT the reporting convention; label stress levels 'stress' not 'realistic'. No new generator.",
 locator="Broch Sec. 4.2; GPSR Sec. 3.1, Table 2; TARRAQ Table III; Gorczak Sec. V; NSF PAR Secs. III, V-VI; Tickoo Eq. (32), Table I.")

row(id="M3", topic="8 Deadlines",
 problem="Deadline 2 s was our choice; no source for it.",
 impl="Deadline 2 s [IMPL]; theta_M = 1 s pilot value.",
 paper=f"{L['TS22179']}; {L['TS22282']}; {L['GORCZAK']}; {L['KALEEM']}; {L['NSFPAR']}",
 solution="No standard states a 2 s end-to-end deadline for multi-hop FANET messages. Nearest anchors: MCPTT end-to-end access time < 1000 ms (R-6.15.3.2-014); access time < 300 ms for 95% (R-6.15.3.2-012; 99% for emergency calls R-6.15.3.2-013); mouth-to-ear < 300 ms for 95% (R-6.15.3.2-015); MCData data-streaming setup < 1 s immediate and < 3 s normal (R-5.4.2-009); robot control 50 ms aerial (R-6.1.2.1.2-003). Short Data Service and file distribution have no numeric latency. Off-network MCPTT values are 'FFS' (7.11.1). Public warning notification 'within 4 seconds' (Kaleem, uncited there).",
 model="None.",
 params="1 s, 3 s, 300 ms, 50 ms as listed; reliability 95% / 99% / 99.9% (Gorczak, citing 3GPP TR 36.777).",
 code="Not applicable.",
 adapt="Report delivery ratio at deadlines 1 s, 2 s and 3 s from the same runs (no new runs needed if arrival times are stored). Keep 2 s as primary, tagged [CAL], bracketed by R-6.15.3.2-014 and R-5.4.2-009.",
 valid="Re-score stored arrival times at the three deadlines; show whether strategy ranking is stable.",
 limits="300 ms KPIs are single-hop LTE voice; applying them to ad hoc store-and-forward messages is an analogy. TS 22.179 V13.3.0 is an old release; 22.282 is Release 18.",
 decision="ADOPT the bracket 1 s / 3 s as sensitivity; keep 2 s primary. Do not cite 300 ms as a requirement for our messages.",
 locator="TS 22.179: 6.15.3.2, 7.11.1, 7.16. TS 22.282: R-5.4.2-009, R-6.1.2.1.2-003. Gorczak Sec. I, V.A. Kaleem Sec. IV-E. NSF PAR Sec. VI(4).")

row(id="M4", topic="3 MAC delay estimation",
 problem="Delay predictor under-predicts: hop_mean x (1 + serviceScale*q) misses contention and collision drops; trigger fires on only about 2% of messages and collision drops are invisible to it.",
 impl="Predicted hop delay = (txTime + mean access 2.1 ms) x (1 + serviceScale*q), q = queue length (ideal/delayed/local/table/none information models). serviceScale x4 raised recall 14->56% but cut precision 46->39%.",
 paper=f"{L['QTAR']}; QMR as quoted by {L['QFAN']}; {L['TICKOO']}; {L['BIANCHI']}; {L['WANG']}",
 solution="(a) Measurement-based: link delay t = D_que + D_mac, with D_mac taken from the time until the next hop's ACK (QMR, quoted by Lansky et al.; QTAR uses MAC and queuing delay in its reward). (b) Analytic: Tickoo-Sikdar derive the service-time pgf B(z) = Y(z)L(z) for unsaturated 802.11 DCF and mean system time of a G/G/1 queue. (c) Bianchi gives saturation collision probability p and tau.",
 model="Lansky Eq. (12): t(i,i+1) = D_que + D_mac. Tickoo Eqs. (22) B(z)=Y(z)L(z), (25) mean system time V = 1 - F + B'(1) + [A'(1)^2 B''(1) + A''(1)B'(1)] / (2A'(1)[1 - A'(1)B'(1)]), (26) Q = A'(1)V, collision probability Eq. (6), fixed point Eqs. (8),(10),(11). Bianchi Eqs. (7) and (9) (bodies not in the extracted text).",
 params="Tickoo Table I: 2 Mbps, slot 20 us, SIFS 10 us, DIFS 50 us, RTS 44 B, CTS 38 B; CWmin/CWmax/ACK size not given. QTAR smoothing factor and measurement window: NOT OBTAINED (full text not read).",
 code="None located for QTAR/QMR. Tickoo has no code. ns-3/INET can generate measured delays.",
 adapt="Measured model: each node keeps a per-neighbour EWMA of (ACK time - handoff time) and shares it in Hello; this needs ACK frames in netsim (see M6). Analytic model: needs hidden-terminal and retry-limit extensions that Tickoo and Bianchi explicitly omit.",
 valid="Compare predicted vs realised hop delay (bias, RMSE, recall/precision of the trigger) on calibration seeds 1-10 only; cross-check realised delay distribution against ns-3 in micro-scenarios (M15).",
 limits="QTAR's own estimator equation was not read; QTAR/QMR are routing protocols whose reward, not their estimator, was validated against delay and PDR. Tickoo: no hidden terminal, retries neglected, Bernoulli arrivals. Bianchi: saturation, ideal channel.",
 decision="OBTAIN the QTAR (and QMR) PDF, then ADOPT the measurement-based estimator as an additional information model. Keep the current predictor and its results. Do not tune smoothing to favour LT.",
 locator="Lansky Eq. (12) (Related work / Methods); Tickoo Secs. III-A, III-B, Eqs. (6),(8),(10)-(11),(22),(25)-(26), Table I, Figs. 4-6; Bianchi pp.537-541, Eqs. (7),(9)-(13), Table I; QTAR: not located.")

row(id="M5", topic="4 Collisions and hidden terminals",
 problem="Hidden-terminal collision model is ours; it has never been compared with a validated model, and collision drops are 53% of failures at r=64.",
 impl="Slot 13 us, cwMin 15, cwCapExp 6, hidden terminals by geometry, no capture, no RTS/CTS.",
 paper=f"{L['BROCH']}; {L['WANG']}; {L['BIANCHI']}; {L['TICKOO']}; {L['ECKHOFF']}",
 solution="Broch et al. model capture (a packet survives if >= 10 dB stronger), carrier sense and RTS/CTS+ACK for unicast; broadcasts have none. Wang & Garcia-Luna-Aceves give a Markov model with hidden area B(r) = pi R^2 - 2R^2 q(r/2R), q(t) = arccos(t) - t sqrt(1-t^2), validated against GloMoSim. Bianchi and Tickoo exclude hidden terminals.",
 model="Wang Eq. (2): pi_s = P_ws / (2 - (1-p')e^{-p'N}); P_ws = P1 P2 P3 P4(r), P3 = e^{-p'N}, P4(r) = e^{-p' lambda B(r)(2 l_rts + 1)}. Eq. (3) throughput.",
 params="Broch: 250 m range, capture threshold 10 dB. Wang: 2 Mbps, 1460 B data, tau 21 us, RTS 272 us, CTS/ACK 248 us, N = 3, 5, 8, 50 topologies.",
 code="ns-2 CMU wireless extensions (Broch); GloMoSim (Wang); ns-3 and INET have hidden-node examples.",
 adapt="Add an optional capture threshold only if a published value is adopted; otherwise keep 'no capture' and say so. Compare our hidden-terminal collision probability with Wang Eq. (2) in a regular topology.",
 valid="Reproduce Wang's N = 3, 5, 8 ring topology in netsim with RTS/CTS on and off and compare success probability; replicate in ns-3 (M15).",
 limits="Wang model is saturated and approximate for 802.11 (its own 'not rigorous' Eq. (4) with a measured factor beta; Fig. 8 beta values disagree with Table 3). Eckhoff et al.: generic 802.11b models deviate in dense scenarios (abstract only).",
 decision="ADOPT Wang et al. as the analytic cross-check and Broch as the descriptive reference; keep our collision model. Decision D3 on capture.",
 locator="Broch Secs. 2.1-2.2, 6.3; Wang Secs. 2, 4, Eqs. (1)-(4), Tables 1-3, Figs. 6-8; Bianchi p.537-539; Tickoo Sec. III (hidden node 'not considered').")

row(id="M6", topic="4 ACKs, retransmissions, RTS/CTS",
 problem="No ACK frames; retry limit 3 (4 attempts/hop) is [IMPL]; RTS/CTS and channel error untested.",
 impl="Stop-and-wait CSMA/CA, retryLimit 3, no ACK airtime, no RTS/CTS.",
 paper=f"{L['BROCH']}; {L['GPSR']}; {L['BIANCHI']}; {L['TICKOO']}; {L['NS3HID']}; {L['INETHID']}",
 solution="Broch: unicast = RTS/CTS + data + ACK; retry exhaustion = link failure. GPSR: an 802.11 retry-exceeded failure is treated as the neighbour having left range, and queued packets for it are re-forwarded. Default retry limit 7 appears only in a secondary paper (arXiv 1604.05255); the standard text was not read. ns-3 enables RTS/CTS by lowering RtsCtsThreshold (100 vs 2200 in the hidden-terminal example).",
 model="Bianchi: backoff stages 0..m, W_i = 2^i W capped at 2^m W (Eq. 1); retry drop not modelled.",
 params="Retry limit 7 [secondary source only]; Bianchi m = 6 in Figs. 9-10; ns-3 RtsCtsThreshold 100 / 2200.",
 code="ns-3 wifi module and example; INET showcase (links above).",
 adapt="Add ACK airtime (SIFS + ACK) and make retry limit a parameter with 7 as the reference value; run RTS/CTS on/off as a sensitivity, not as a default.",
 valid="Hidden-terminal micro-scenario in ns-3 (3 nodes, 3 Mbps CBR, RTS/CTS on/off): compare throughput and drops with netsim in the same topology.",
 limits="IEEE 802.11 standard text not read; retry limit and ACK timing values need confirmation from it.",
 decision="OBTAIN the 802.11 text (or an authoritative secondary), then ADOPT retry limit 7 and ACK airtime as the reference configuration; keep retry 3 results as a sensitivity row.",
 locator="Broch Secs. 2.2, 6.3; GPSR Secs. 2.1, 2.5; Bianchi Eq. (1), pp.538-539; ns-3 example experiment(); arXiv 1604.05255 Sec. B (secondary).")

row(id="M7", topic="5 Position prediction and stale information",
 problem="Positions seen by a node are stale between Hello messages; our predictor uses tabled information.",
 impl="Gossip Hello tables, QTAR-style interval tau*L_HT with tau = 0.5; information models ideal/delayed/local/table/none.",
 paper=f"{L['TARRAQ']}; {L['POLSR']}; {L['GPSR']}; {L['BOHACEK']}; {L['SULEE']}",
 solution="TARRAQ: Kalman filter for position/velocity (state model Eq. 35, predict/update Eqs. 36-40); total link duration T^wl = (2R/v)|sin psi sin beta cos(theta-alpha) + cos psi cos beta| (Eq. 11); residual link duration = total - elapsed (Eqs. 41-42); neighbour deleted when residual duration reaches zero. P-OLSR: GPS position in Hello (+8 B), GPS error injected in emulation. GPSR: positions piggybacked on data packets. Bohacek: link lifetimes only 'moderately' predictable.",
 model="TARRAQ Eqs. (11), (35)-(42). Link expiration time (Su et al.; formula only seen second-hand in arXiv 1412.8103) D = [-(ab+cd) + sqrt((a^2+c^2) r^2 - (ad-bc)^2)] / (a^2+c^2).",
 params="TARRAQ: 40 UAVs, 5-60 m/s. P-OLSR Hello +8 B. GPSR piggyback 12 B per data packet. Bohacek: relative MSE; all factors together cut error variance by about 60%.",
 code="None located for TARRAQ; P-OLSR daemon is open source (OLSRd fork, SMAVNET project).",
 adapt="Inject GPS error (P-OLSR) and optionally piggyback position on data packets (GPSR) as separate switches; use residual-duration test (TARRAQ Eq. 41) as one candidate backup-path lifetime estimate.",
 valid="Measure predicted vs actual link lifetime error in netsim (bias, RMSE) on calibration seeds; compare with the Bohacek-style relative MSE.",
 limits="Su et al. and the LET formula were not read in primary form. Bohacek does not analyse error vs prediction horizon and uses pedestrian/urban mobility, not UAVs.",
 decision="ADOPT TARRAQ Eqs. (11),(41)-(42) as the link-lifetime model to compare with our current one; GPS error as a sensitivity.",
 locator="TARRAQ Sec. IV-A2, Sec. V-B1/B2, Eqs. (11),(35)-(42); P-OLSR Sec. III-B, Sec. VI-A; GPSR Sec. 2.1; Bohacek Secs. 3, 5, 7, Tables 2-6.")

row(id="M8", topic="6 Hello intervals and neighbour timeouts",
 problem="Hello interval and timeout values are ours; unexplained Hello count (4574 on channel vs 2981 analytic).",
 impl="Interval tau*L_HT (tau = 0.5), gossip entries 12 B + 36 B/entry, overhead 0.56% air time per node.",
 paper=f"{L['RFC3561']}; {L['GPSR']}; {L['TARRAQ']}; {L['POLSR']}; {L['HELLO']}; {L['QFAN']}",
 solution="RFC 3561: HELLO_INTERVAL 1000 ms, ALLOWED_HELLO_LOSS 2, hello is optional and sent only if no broadcast in the last interval (Sec. 6.9). GPSR: beacon every B s, jittered uniformly in [0.5B, 1.5B], neighbour dropped after 4.5B (three times the maximum jittered interval), B = 1.0/1.5/3.0 s. TARRAQ: adaptive sensing interval from expected sensing delay E_SD = T_S/(1-e^{-eta T_S}) - 1/eta <= delta T_S, delta 0.55/0.65; MPVR baseline SI = 1000 ms, jitter [0.5SI,1.5SI], ET = 3x max. P-OLSR: HI 0.5 s in field test.",
 model="TARRAQ Eq. (34) and Algorithm 1 line 8; RFC lifetime = ALLOWED_HELLO_LOSS x HELLO_INTERVAL.",
 params="RFC 1 s / 2 losses (timeout 2 s). GPSR B=1.5 s -> timeout 6.75 s. MPVR SI 1 s -> ET 4.5 s. P-OLSR 0.5 s. Q-FANET-style entry expiry 300 ms (arXiv 2408.09109, not primary for QTAR).",
 code="ns-3 AODV (HelloInterval default 1 s) and OLSR; INET Aodv.",
 adapt="Check that our Hello is jittered over [0.5,1.5]x; add RFC and GPSR timeouts as named configurations; resolve the 4574 vs 2981 discrepancy first (it may be unjittered synchronous Hellos colliding).",
 valid="Hello count and delivery ratio vs interval B in {0.5, 1, 1.5, 3} s on calibration seeds; compare with GPSR Fig. 9-10 trend (longer B lowers delivery slightly).",
 limits="TARRAQ and QTAR adaptive formulas need link-lifetime estimates; the QTAR interval formula was not read.",
 decision="ADOPT GPSR/RFC defaults (B = 1-1.5 s, jitter, 3-4.5x timeout) as the reference; keep tau*L_HT as the QTAR-style variant and report both.",
 locator="RFC 3561 Secs. 6.9-6.10, 10; GPSR Sec. 2.1, Figs. 9-10; TARRAQ Secs. V-A2, VI-B3, Eq. (34); P-OLSR Sec. V-B.")

row(id="M9", topic="6 Topology information dissemination",
 problem="Two-hop (gossip) tables add overhead; no published check that our entry size and gossip rule are reasonable.",
 impl="Gossip tables in Hello, 36 B per entry.",
 paper=f"{L['QTAR']}; {L['POLSR']}; {L['GPSR']}",
 solution="QTAR builds a two-hop neighbour table from Hello contents (neighbour ID, position, velocity, link holding time; ResearchGate abstract fragment only). P-OLSR adds 8 B per Hello and relative speed per neighbour entry. GPSR sends only ID + position, two 4-byte floats (one-hop).",
 model="None.",
 params="P-OLSR: Hello +8 B; GPSR beacon: ID + 2x4 B. Survey notes QTAR 'provides a higher control overhead than others' (Electronics 11(7):1099).",
 code="P-OLSR open-source daemon.",
 adapt="Report control overhead as % air time per node next to these designs; consider one-hop-only variant as a sensitivity.",
 valid="Overhead (% air time) vs delivery ratio for one-hop vs two-hop Hello.",
 limits="QTAR's Hello format not read in full.",
 decision="KEEP current gossip design; add a one-hop (GPSR-style) sensitivity. No new mechanism.",
 locator="P-OLSR Sec. III-B, Figs. 2 and 4; GPSR Sec. 2.1.")

row(id="M10", topic="7 Route discovery",
 problem="RREQ constants are ours (rreqWait 20 ms, rreqTimeout 0.5 s); RREQ discovery collapses under background load (primary TDR 58.7% vs 87.7% after discovery).",
 impl="JarmRout-style RREQ/RREP flood, rreqWait 20 ms, rreqTimeout 0.5 s [IMPL].",
 paper=f"{L['RFC3561']}; {L['NS3AODV']}; {L['BROCH']}",
 solution="AODV: expanding ring search, TTL_START 1, TTL_INCREMENT 2, TTL_THRESHOLD 7, RING_TRAVERSAL_TIME = 2 x NODE_TRAVERSAL_TIME x (TTL + TIMEOUT_BUFFER), RREQ_RETRIES 2, binary exponential backoff on retries (Sec. 6.3), RREQ_RATELIMIT 10/s. Broch: routing packets go at the head of the interface queue (Sec. 3). ns-3 uses the same constants.",
 model="NET_TRAVERSAL_TIME = 2 x NODE_TRAVERSAL_TIME x NET_DIAMETER; PATH_DISCOVERY_TIME = 2 x NET_TRAVERSAL_TIME.",
 params="NODE_TRAVERSAL_TIME 40 ms, NET_DIAMETER 35, so NET_TRAVERSAL_TIME = 2.8 s and PATH_DISCOVERY_TIME = 5.6 s (computed from the RFC constants); ring waits 0.24/0.40/0.56/0.72 s for TTL 1/3/5/7; retry waits 2.8, 5.6, 11.2 s. A published ns-3 study used NET_DIAMETER 5 (0.4 s).",
 code="ns-3 src/aodv; INET Aodv; ns-2 AODV.",
 adapt="Make RFC defaults a named configuration. Note that with NET_DIAMETER 35 a full-network retry already exceeds our 2 s deadline, so a diameter appropriate to 15 nodes (5) must be justified and reported. Give RREQ/RREP priority at the queue head (Broch).",
 valid="Discovery latency and success vs load in netsim vs ns-3 AODV with matched constants (M15).",
 limits="RFC constants are for general ad hoc networks, not 15-UAV networks; Sec. 6.4 ring-search detail was not extracted.",
 decision="ADOPT RFC 3561 constants (with NET_DIAMETER stated) as the reference discovery; keep 20 ms / 0.5 s as a labelled variant.",
 locator="RFC 3561 Sec. 6.3, Sec. 10 (table pp.31-32); ns-3 aodv-routing-protocol.cc constructor; Broch Sec. 3.")

row(id="M11", topic="7 No-route handling",
 problem="What to do when no route exists was our choice: wait recovers 23-54% of no-route messages vs fail.",
 impl="Modes 'wait' and 'fail' (diagnostic).",
 paper=f"{L['RFC3561']}; {L['NS3AODV']}; {L['BROCH']}",
 solution="RFC 3561 Sec. 6.3: waiting packets SHOULD be buffered FIFO; after RREQ_RETRIES attempts at maximum TTL they SHOULD be dropped and Destination Unreachable reported. ns-3 buffers all packets during discovery (queue length 64). Broch: 50-packet buffer per on-demand protocol in addition to a 50-packet interface queue.",
 model="None.",
 params="Buffer 50 (Broch), 64 (ns-3), FIFO.",
 code="ns-3, ns-2.",
 adapt="Make 'wait' with FIFO buffer, retry schedule from M10 and drop after retries the default; 'fail' becomes a diagnostic.",
 valid="Delivery ratio of no-route messages: netsim wait vs ns-3 AODV buffering.",
 limits="Buffer time limit not extracted.",
 decision="ADOPT 'wait' as default (it matches the RFC).",
 locator="RFC 3561 Sec. 6.3; Broch Sec. 2.4; ns-3 AODV model description.")

row(id="M12", topic="7 Route maintenance",
 problem="Behaviour on link break (MAC retry exhaustion) is ours.",
 impl="Retry exhaustion drops the packet (4 attempts/hop).",
 paper=f"{L['GPSR']}; {L['RFC3561']}",
 solution="GPSR: retry-exceeded is treated like a beacon timeout, neighbour removed, queued packets re-forwarded; the authors say this virtually eliminated what looked like MAC contention loss under high mobility. RFC 3561 Sec. 6.10: link-layer failure notification preferred; otherwise passive acknowledgement or probing.",
 model="None.",
 params="GPSR timeout 4.5B; RFC ALLOWED_HELLO_LOSS 2.",
 code="ns-2 GPSR (Karp site), ns-3 AODV.",
 adapt="Add 're-forward on MAC failure' as an option and report its effect.",
 valid="Delivery ratio with and without re-forwarding on calibration seeds.",
 limits="GPSR code availability not confirmed.",
 decision="ADOPT as an option; test before making it default.",
 locator="GPSR Secs. 2.1, 2.5; RFC 3561 Sec. 6.10, 6.11.")

row(id="M13", topic="9 Selective duplication budget",
 problem="At most one extra copy; copy count not justified by a published rule.",
 impl="Risk-triggered second copy (trigger fires on about 2% of messages); LT uses about 40% fewer copies than ND/SS in forced trigger.",
 paper=f"{L['SPRAY']}; {L['TSIRIGOS']}; {L['AOMDV']}; {L['PEARLMAN']}",
 solution="Spray and Wait: L copies in a spray phase, binary spraying halves the copies at each handover; L chosen from a target expected delay. Tsirigos & Haas: split packets over disjoint paths with diversity coding (abstracts only). None of these triggers duplication from a predicted risk of missing a deadline.",
 model="Spyropoulos Lemma 4.2 Eq. (2) (source spray upper bound with harmonic number H_L), Lemma 5.1 (minimum L for delay <= a E_D depends on a and N only), Theorem 4.1.",
 params="Binary S&W copies about 10-15% of N in simulations.",
 code="No repository for Spray and Wait was located or checked in this review.",
 adapt="Vary the extra-copy budget k = 1, 2 as an ablation; do not claim S&W theory applies (it assumes infinite bandwidth and no contention, Sec. VII).",
 valid="Copies per delivered message and delivery ratio vs k.",
 limits="Spray and Wait validated with about 20% error under contention (Fig. 2). Tsirigos-Haas and AOMDV not read in full.",
 decision="KEEP the 1-copy budget as the main design; add k = 2 ablation. Honest statement: no published precedent was found for risk-triggered single duplication.",
 locator="Spyropoulos Sec. III-A Def. 3.1, Sec. IV-A Def. 4.1, Thm 4.1, Lemmas 4.2, 5.1, Fig. 2, Sec. VII.")

row(id="M14", topic="9 Backup-path selection",
 problem="Backup pool does not require node-disjointness; ND and SS definitions are ours.",
 impl="ND = no shared relays; SS = spatial separation; LT = lifetime rule; BR = better single path.",
 paper=f"{L['MEGH']}; {L['AOMDV']}; {L['PEARLMAN']}; {L['TSIRIGOS']}",
 solution="Meghanathan defines link-disjoint, node-disjoint and zone-disjoint (intermediate nodes of one path are not neighbours of those of another) and measures them on mobility traces. AOMDV computes link-disjoint loop-free paths using advertised hop counts (abstract only).",
 model="Definitions in Meghanathan Sec. 1; iterative removal in Sec. 3, Figs. 1-3.",
 params="1000x1000 m, 50/100/150 nodes, 250 m, RWP v_max 10/30/50 m/s, 1000 s, 15 pairs, 10 traces. Paths per set: 4-6 (low density), about 18-21 (high). Zone-disjoint at most 2. Node-disjoint sets last 80-120% longer than single path at low density.",
 code="None located.",
 adapt="Align ND with 'node-disjoint' and SS with 'zone-disjoint' as defined there, or state the difference. Record how often each exists in our 15-node scenario.",
 valid="Count per message how many node-disjoint/zone-disjoint backups exist; report the fraction without one.",
 limits="Topology-only study (no MAC contention); Pearlman not read.",
 decision="ADOPT the published definitions for naming and counting; keep our strategies.",
 locator="Meghanathan Secs. 1, 3, 4.3-4.5, Table 1, Figs. 4-9.")

row(id="M15", topic="Simulator cross-validation",
 problem="No independent check of netsim.",
 impl="Unit tests (26/13/9) and regression T0; no external reference.",
 paper=f"{L['NS3HID']}; {L['NS3AODV']}; {L['INETHID']}; {L['BROCH']}",
 solution="Broch validated ns-2 by checking no data collisions with all nodes in range, independent implementations of AODV/DSDV, and under 0.01% unaccounted packets. ns-3 provides a hidden-terminal example, AODV (RFC 3561) and OLSR modules; INET provides AODV, an 802.11 model and a hidden-node showcase.",
 model="None.",
 params="ns-3 example: 3 nodes, 50 dB links, 200 dB default loss, 802.11b, ConstantRateWifiManager, 3 Mbps OnOff, 10 s runs, RtsCtsThreshold 100/2200.",
 code="ns-3 and INET open source; installation not yet tested in this workspace.",
 adapt="Three micro-scenarios, same topology and traffic in both: (1) hidden terminals, RTS/CTS off/on; (2) 2-hop chain delay vs load; (3) AODV discovery latency with matched constants. Compare collision counts, delivery ratio and delay distributions.",
 valid="Agreement within a pre-stated tolerance on calibration seeds only; never on 1001-1030.",
 limits="ns-3 and netsim differ in PHY (SNR-based vs geometry); exact agreement is not expected. A shared-assumption error would not be detected.",
 decision="ADOPT as the validation route, after decisions D2-D4; do not replace netsim.",
 locator="Broch Secs. 4.4-4.5; ns-3 example experiment(); ns-3 AODV constructor; INET showcase page.")

def main(out):
    csv_path = os.path.join(out, "12_literature_to_implementation_matrix.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(COLS); w.writerows(R)
    md_path = os.path.join(out, "12_literature_to_implementation_matrix.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# Literature-to-implementation matrix\n\nOne block per problem; the same rows are in `12_literature_to_implementation_matrix.csv`. Papers marked '(not read in full)' were cited from abstracts or catalogue records only. Nothing here has been implemented.\n\n")
        for r in R:
            f.write(f"## {r[0]}  {r[1]}\n\n")
            for c, v in zip(COLS[2:], r[2:]):
                f.write(f"- **{c}:** {v}\n")
            f.write("\n")
    print(csv_path, md_path, len(R), "rows")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
