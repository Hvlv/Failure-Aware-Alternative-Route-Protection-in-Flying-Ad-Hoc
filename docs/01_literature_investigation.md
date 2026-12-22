# Literature investigation: packet replication and information exchange in FANET routing

Supervisor items 1 and 2. Status: first pass, 2026-12-12. Papers marked "(not read in full)" are cited from an abstract or search snippet only and must not carry a number into the thesis until read.

## Summary

Published FANET and ad hoc work treats a second packet copy as a real extra transmission that is paid for in airtime, energy and queueing, and reports modest gains. The closest published work to our method, Predictive-Q-Dual, copies a packet at most once and only when the next hop looks unreliable. It reports a 3% to 5% delivery gain at an energy overhead of 0% to 29% depending on the test ([Dong 2026](https://doi.org/10.32604/cmc.2026.084301)). JarmRout, the protocol the supervisor named, is a reactive DSR-style protocol that discovers two node-disjoint paths. It has no periodic beacons and does not say whether packets are duplicated or split across the two paths ([Pu 2018](https://doi.org/10.1109/ACCESS.2018.2879758)). Realistic information exchange in FANET routing means periodic Hello beacons carrying position and velocity ([Arafat 2022](https://doi.org/10.1109/JIOT.2021.3089759)) or route-request packets that collect positions during discovery ([Pu 2018](https://doi.org/10.1109/ACCESS.2018.2879758)). Neither yields a fixed information age, so the manual age grid in our earlier plan is replaced by emergent ages from an explicit exchange model.

## Packet replication

### Unconditional duplication over two paths

Sending every packet on two paths doubles the offered traffic and needs no probing. In an Internet overlay study, 2-redundant mesh routing cut loss from 0.42% to 0.26% (about 40%), while best-path reactive routing cut it to 0.33% ([Andersen 2003](https://doi.org/10.1145/948205.948218)). Two findings of that paper matter here even though it is not a wireless study. The independence assumption failed: when the direct packet was lost, the copy through a random intermediate node was also lost more than half the time (62% in one data set, 50% in the other). In the worst hour-long periods, probe-based reactive routing matched or beat mesh routing. For us this means that the gain of a second copy is capped by how correlated the failures of the two routes are, and that this must be measured and not assumed. The MANET literature says the same about overhead: multipath maintenance multiplies overhead ([Tran 2006](https://doi.org/10.1109/tpds.2006.151)) (not read in full), and "blind" multipath duplication adds overhead that an adaptive scheme can avoid ([Oommen 2009](https://doi.org/10.1007/s11235-009-9215-4)) (not read in full).

### Conditional second copy in UAV networks

Predictive-Q-Dual copies a packet only when the primary next hop's recent delivery ratio is below 0.75 and the second-best Q-value is at least half of the best. It splits each packet at most once, so there are at most two branches. Each branch carries a TTL and a per-node visit limit, the backup branch can stop itself, and the destination keeps the successful branch with the lowest delay ([Dong 2026](https://doi.org/10.32604/cmc.2026.084301)). Energy is counted over all replicas. The reported energy overhead of dual-path over single-path is 0% to 12% (interference test), 24% falling to 3% (density test) and 13% to 29% (mobility test); the delivery gain is 3% to 5%. The conclusion of that paper quotes 5% to 15%, which disagrees with its own figures, so the numbers need checking in the PDF. Its link-lifetime predictor is the same constant-relative-motion quadratic that we use, capped at 30 s, and the paper itself says this holds only over short horizons. Three differences from our method matter for the novelty claim: the trigger is a delivery-ratio and Q-value rule and not predicted lifetime against the deadline, the split can happen at any hop and not at the source, and the paper does not say how duplicates are discarded at the destination. This paper is the nearest published competitor and has to be cited and compared against in the thesis.

### Multipath protocols for FANETs

SMURF is a centralized, software-defined scheme in which a control centre gathers location updates over a separate low-rate link and computes several routes, and three routes are reported to come close to an oracle ([Deshpande 2020](https://doi.org/10.1109/medcomnet49392.2020.9191526)) (not read in full). It is mmWave-based and not comparable in radio assumptions. JarmRout sends data on two node-disjoint paths and reports no extra communication overhead, but that overhead metric counts control packets, so it is not evidence about the cost of duplicated data ([Pu 2018](https://doi.org/10.1109/ACCESS.2018.2879758)).

### Quota replication in delay-tolerant networks

Spray and Wait gives each message a fixed number of copies and then waits for direct delivery ([Spyropoulos 2005](https://doi.org/10.1145/1080139.1080143), read in full on 2026-12-20: L copies are sprayed to distinct relays, then each copy waits for direct delivery; the analysis assumes independent random-walk or IID mobility and a delay-tolerant network with no end-to-end path). Quota schemes need care in resource-limited settings, where more copies raise congestion and delay ([Hasan 2023](https://doi.org/10.3390/s23020922)) (not read in full). These assume intermittent connectivity and no deadline-feasible end-to-end route, so they are background, not comparators.

### What this means for the simulation

- A second copy must be sent through the same MAC, queues and retry model as every other packet, and its data and acknowledgement transmissions must be counted. This is already how `netSim` works. No background congestion may be added that only the second copy experiences.
- Offered load is a predeclared sweep, identical for all six strategies. The base value is justified from the traffic of the two protocol papers (JarmRout: constant bit rate of 1 to 3 packets per second per flow, 512 B; QTAR: 2 Mbps constant bit rate), which differ by orders of magnitude, so the sweep must span both.
- "Always copy" is our own construct, in the role that blind mesh duplication plays in the overlay study. It must not be described as JarmRout's behaviour.
- Correlated failure of the two routes is a measured quantity (the share of cases where both copies fail given that one fails), reported for every strategy.
- The comparison with Predictive-Q-Dual's trigger is added as a seventh strategy only if the supervisor agrees, because it needs a delivery-ratio estimator that our model does not have yet.

## Information exchange

### What JarmRout does

Each drone knows its own position and motion from GPS, inertial sensing and a digital map. A source floods a route request that carries a route record and the positions of the nodes on it, the worst link quality and the highest traffic load. Intermediate nodes may not answer from cache. The destination collects requests for a wait time, keeps node-disjoint paths and picks the pair with the best priority value (weights 0.2, 0.2, 0.6), then replies on both. Link breaks are found by a missing acknowledgement, reported with a route-error packet, and a new discovery starts only when both paths are invalid. There are no periodic Hello beacons, and velocity is not carried. The model is 2D at constant altitude with a 300 m range and no energy limit ([Pu 2018](https://doi.org/10.1109/ACCESS.2018.2879758)).

### What QTAR does

Each UAV broadcasts Hello messages with its position, velocity, neighbour link-holding timers and energy, including two-hop neighbour information. The Hello interval is the product of a factor τ and the shortest link duration among neighbours, with τ = 0.5 by default (Eqs. 13 and 14 of the paper), and the link duration comes from the trend of the relative distance between two Hello messages. The paper uses 3D Gauss-Markov mobility, 10 to 40 m/s, a 250 m range, a 2000 × 2000 × 300 m volume and a 2 Mbps constant bit rate ([Arafat 2022](https://doi.org/10.1109/JIOT.2021.3089759)).

### Information models to implement

| Model | Source of information | Age of information | Needs from outside the papers |
|---|---|---|---|
| A. Oracle | exact current state | zero | nothing; upper bound only |
| B. Hello beacons (QTAR style) | periodic broadcasts with position and velocity, subject to loss and contention | time since the last received Hello from each neighbour, plus multi-hop propagation delay | Hello size [IMPL], loss from the shared channel, interval rule τ·L_HT |
| C. Route-request collection (JarmRout style) | positions recorded while a request travels the path | time since the discovery; velocity must be added as an [IMPL] extension because JarmRout does not carry it | wait time t_wait, request size [IMPL] |

Model B is the default primary model because our predictor needs velocity and only Hello beacons carry it in the surveyed protocols. Model C is the secondary model, and A is the upper bound. The earlier fixed-age sweep is kept only as a diagnostic that isolates the effect of age, not as the information model. All three models are `[IMPL]` choices that follow the cited mechanisms. This default is flagged for the supervisor because it fixes how information age arises.

## Open points

- Predictive-Q-Dual, Table 4 (simulation constants) is an image in the page that was read, so the communication range, MAC and traffic rate are unknown; read the PDF before comparing.
- JarmRout does not state whether data are duplicated or split across the two paths; the supervisor may know from the authors' follow-up work.
- Papers still to read in full if they will be cited for a number: Tran 2006, Oommen 2009, Deshpande 2020, Hasan 2023 (Spyropoulos 2005 was read in full on 2026-12-20).

Coverage: JarmRout and QTAR were read in full from the PDFs supplied. Dong 2026 and Andersen 2003 came through an automatic summary of their full-text pages, so check an exact number against the paper before reusing it; Spyropoulos 2005, Hasan 2023, Tran 2006, Oommen 2009 and Deshpande 2020 were read from abstracts or snippets only. Preprints from the last few weeks may be missing.
