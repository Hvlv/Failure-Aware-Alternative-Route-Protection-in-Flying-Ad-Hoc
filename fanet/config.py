"""Configuration with a provenance registry.

Every parameter carries a tag:
  LIT   value taken from a cited paper (source and location given)
  CAL   calibration or sensitivity parameter, NOT frozen
  IMPL  implementation choice made by us, not from a paper
The registry below is the single source for docs/04_parameter_register.csv.
"""
from dataclasses import dataclass, asdict, field
import json

# name: (tag, unit, source, justification)
PARAM_REGISTRY = {
 "numUAVs": ("CAL", "count", "Kim et al. tested 5-30 (not PDF-verified); literature protocols use 50-100 (Pu 2018; Arafat 2022; Dong 2026)",
             "15-UAV base case; BELOW the 50-100 range of the surveyed protocol papers, so a density sweep is mandatory"),
 "areaX": ("CAL", "m", "none (JarmRout 1000 m 2D; QTAR 2000 m; Dong 2026 1000 m)", "scaled for 15 UAVs; swept with density"),
 "areaY": ("CAL", "m", "none (as areaX)", "scaled for 15 UAVs; swept with density"),
 "areaZ": ("CAL", "m", "none (QTAR altitude band 100-300 m = 200 m; Dong 2026 50 m)", "150 m band chosen; not from a paper"),
 "communicationRange": ("LIT", "m", "Pu 2018 (JarmRout), p.4: 300 m; QTAR Table II uses 250 m", "disc model d<=R; 250 m run as sensitivity"),
 "simTime": ("IMPL", "s", "none (JarmRout 3000 s; Dong 2026 50 s)", "traffic window; trace is extended beyond it"),
 "dt": ("IMPL", "s", "none (Dong 2026 uses 1 s)", "mobility sample step; positions interpolated linearly between samples"),
 "speedMin": ("LIT", "m/s", "Arafat 2022 (QTAR) Table II: 10-40 m/s", "Dong 2026 uses 20-70 m/s (sensitivity)"),
 "speedMax": ("LIT", "m/s", "Arafat 2022 (QTAR) Table II: 10-40 m/s", "see speedMin"),
 "speedStd": ("IMPL", "m/s", "none", "random term of the speed process"),
 "gmAlpha": ("IMPL", "1/s lag", "none; Dong 2026 uses correlation 0.5 (1 s step)", "defined for a 1 s lag; per-step alpha = gmAlpha**dt"),
 "headingStd": ("IMPL", "rad", "none", "0.4 gave tight loops, 0.15 kept"),
 "pitchStd": ("IMPL", "rad", "none", "keeps altitude change small"),
 "pitchMean": ("IMPL", "rad", "none", "level flight"),
 "perHopDelay": ("CAL", "s", "none; NOT literature-derived", "legacy fixed hop delay used only by the T0 baseline and as a sensitivity grid value"),
 "mobilityThreshold": ("CAL", "s", "none; pilot value", "theta_M, swept; not frozen"),
 "messageIntervalSec": ("IMPL", "s", "JarmRout CBR 1-3 pkt/s per flow (below this range on purpose)", "offered-load sweep variable"),
 "destinationUAV": ("IMPL", "index", "none", "single gateway destination = last UAV"),
 "messageDeadline": ("CAL", "s", "none", "predeclared deadline grid, identical for all strategies"),
 "maxExtraCopies": ("LIT", "count", "Dong 2026 (Predictive-Q-Dual): a packet splits at most once", "one extra copy"),
 "txTime": ("LIT", "s", "Pu 2018 (JarmRout) Table IV: 512 B at 2 Mbps = 2.048 ms; transmission time only", "no PHY header or MAC overhead"),
 "macAccessMax": ("CAL", "s", "none (placeholder)", "first-attempt backoff window; swept"),
 "retryLimit": ("IMPL", "count", "none", "retransmissions after first attempt"),
 "carrierSenseRange": ("IMPL", "m", "none", "equal to communication range; no hidden terminals or collisions"),
 "backoffCapExp": ("IMPL", "exp", "none", "backoff window doubles per retry up to 2**3"),
 "collisions": ("IMPL", "bool", "none", "switch: False = T0 baseline (no collisions); True = interference model of netsim.py (STRESS and sensitivity runs)"),
 "slotTime": ("LIT", "s", "802.11p 10 MHz: slot 13 us, SIFS 32 us, DIFS 58 us (arXiv:1612.03449 Table 1; consistent with Eckhoff & Sommer 2012 Table I); IEEE 802.11-2020 text itself NOT read; JarmRout does not state it (it names 802.11 with RTS/CTS)", "backoff slot and carrier-sense vulnerable window; used only when collisions=True"),
 "cwMin": ("LIT", "slots", "802.11p aCWmin = 15 (Eckhoff & Sommer 2012 Tables I/II, secondary source quoting the standard; standard text not read)", "contention window; doubles per retry up to 2**backoffCapExp; used only when collisions=True"),
 "interferenceRange": ("IMPL", "m", "none", "a transmitter within this distance of a receiver corrupts reception; equal to communicationRange"),
 "cwCapExp": ("LIT", "exp", "802.11p aCWmax = 1023 (Eckhoff & Sommer 2012); (15+1) x 2**6 = 1024 = aCWmax+1, so 6 doublings; standard text not read", "contention window doubles up to 2**cwCapExp; used only when collisions=True"),
 "infoModel": ("IMPL", "enum", "A oracle; B Hello beacons (QTAR Eqs.13-14 interval rule, Arafat 2022 p.7); C RREQ position collection (JarmRout, Pu 2018, velocity added by us)", "how the source learns node states; replaces manually assigned information ages"),
 "helloTau": ("LIT", "-", "Arafat 2022 (QTAR) Table II: tau = 0.5", "Hello interval = tau x L_HT"),
 "linkCap": ("LIT", "s", "Dong 2026 (Predictive-Q-Dual): link lifetime capped at 30 s (read via a fetch tool's account, not the text)", "caps L_HT and zero-relative-speed links"),
 "helloMin": ("IMPL", "s", "none", "lower bound of the Hello interval (= one mobility step)"),
 "delayModel": ("IMPL", "enum", "none", "'unloaded': hop = txTime + mean access; 'backlog': adds sender backlog x (txTime + mean access), backlog read from the simulator (idealised queue knowledge)"),
 "primaryPolicy": ("IMPL", "enum", "none", "'shortest' = min-hop primary (T0); 'feasible_first' = shortest among routes that pass the hop-survival and deadline checks, else shortest"),
 "noRoutePolicy": ("IMPL", "enum", "none", "'fail' = no primary route -> message fails at once; 'wait' = re-select every pollInterval until the deadline"),
 "pollInterval": ("IMPL", "s", "none", "re-selection period of the wait policy"),
 "extraBudget": ("IMPL", "hops", "none", "per-run cap on extra copy hops (planned route hops); -1 = unlimited; used by the budget-matched runs"),
 "tieBreak": ("IMPL", "enum", "none", "order of packets that become ready at exactly the same instant at one node: 'bg_first' = job-creation order with background added first (legacy T0 order), 'fg_first' = foreground added before same-instant background, 'random' = fixed random key per (message, copy type); a stress-design confound found by the burstiness experiment"),
 "traceSlack": ("IMPL", "s", "none", "extra trace so late packets can finish"),
 "radioRate": ("LIT", "bit/s", "Pu 2018 (JarmRout) Table IV: radio data rate 2 Mbps (NB: below the 3 Mbit/s minimum rate of 802.11p 10 MHz channels; Eckhoff & Sommer 2012 Table I lists 3-27 Mbit/s)", "air time of control packets = phyOverhead + 8*bytes/radioRate; consistent with txTime (512 B at 2 Mbps)"),
 "phyOverhead": ("IMPL", "s", "802.11p OFDM 10 MHz preamble 32 us + SIGNAL 8 us = 40 us (secondary sources only, not read in the standard)", "default 0 so that txTime stays the JarmRout value; 40 us used in the MAC sensitivity run"),
 "helloBase": ("IMPL", "bytes", "none", "Hello header: sender id, sequence number, interval, entry count"),
 "helloEntry": ("IMPL", "bytes", "none (QTAR lists the fields: position, velocity, energy, mobility model, queuing delay; no byte sizes)", "one table entry = node id 4 + position 3x4 + velocity 3x4 + queue length 4 + timestamp 4 = 36 B"),
 "helloMode": ("IMPL", "enum", "QTAR (Arafat 2022) sends Hello to two-hop neighbours; full-table gossip is our extension so that multi-hop state reaches the source", "'gossip': each Hello carries the sender's whole table (newest entry wins); 'self': own entry only (one-hop knowledge)"),
 "helloExpireK": ("IMPL", "x interval", "OLSR convention: neighbour hold time = 3 x Hello interval (RFC 3626; recalled, not re-read)", "a neighbour is dropped from the table after 3 intervals without a Hello"),
 "helloIsolated": ("IMPL", "s", "none", "Hello interval of a node that has no neighbour"),
 "helloJitter": ("IMPL", "fraction", "OLSR uses a jitter of interval/4 (RFC 3626; recalled, not re-read)", "+/-10% uniform jitter on the Hello interval avoids synchronised beacons"),
 "warmStart": ("IMPL", "bool", "none", "tables start converged at t=0 (steady-state start); first Hello intervals are optimistic"),
 "rreqBase": ("LIT", "bytes", "Pu 2018 (JarmRout) Fig. 2: S_id 4, D_id 4, pkt_seq 2, C_hop 1, L_qt 4, T_ld 4 = 19 B fixed part", "route request / reply fixed part"),
 "rreqNode": ("IMPL", "bytes", "JarmRout Fig. 2: 4 B per node in H_route and 4 B per node in P_coord (2D); we add 3D position, velocity and queue length", "per recorded node: id 4 + position 12 + velocity 12 + queue 4 + timestamp 4 = 36 B"),
 "rreqJitter": ("IMPL", "s", "none", "random delay before a node rebroadcasts a route request (avoids synchronised rebroadcasts)"),
 "rreqWait": ("IMPL", "s", "JarmRout defines t_wait but the text read here gives no value", "destination waits this long after the first RREQ copy before it replies"),
 "rrepPaths": ("LIT", "count", "Pu 2018 (JarmRout) p.6: number of paths limited to two", "paths returned in the reply; JarmRout sends one reply per path, we send ONE reply carrying both [IMPL deviation]"),
 "rreqDupMax": ("IMPL", "count", "JarmRout rebroadcasts a duplicate RREQ only if its hop count is not larger than the cached one; the cap is ours", "at most this many rebroadcasts per node and request"),
 "rreqTimeout": ("IMPL", "s", "none", "a discovery without reply after this time has failed"),
 "rreqRetry": ("IMPL", "s", "none", "wait policy: a failed discovery is repeated after this time while the deadline allows"),
 "queueInfo": ("IMPL", "enum", "QTAR (Arafat 2022) keeps neighbour queuing delay in its neighbour table via Hello; MAC delay from ACK timing (EWMA)", "'ideal' true queues now; 'delayed' true queues queueAge ago; 'local' own queue exact, others unloaded; 'table' own exact, others from the view (Hello/RREP entries); 'none' all unloaded"),
 "queueAge": ("IMPL", "s", "none", "age of the queue lengths in 'delayed'"),
 "ctrlPriority": ("IMPL", "enum", "802.11p EDCA gives management/safety traffic higher access categories (Eckhoff & Sommer 2012 Table II: AIFSN 2 for AC_VO vs 6 for AC_BE); the mapping of Hello/RREQ to a category is our choice", "'fifo': control packets queue with data (conservative); 'high': control packets are served before queued data"),
 "serviceScale": ("IMPL", "factor", "none (diagnostic only; 1.0 = methodology)", "multiplies the sender-backlog term of the predicted hop delay: h*(1+serviceScale*q); used ONLY in the controlled side experiment that tests whether under-predicted service time explains missed failures; never tuned for the comparison"),
 "backupFeasibility": ("IMPL", "enum", "whole-route alternative: minimum link expiration time of the route must cover the route's delivery time (Su, Lee & Gerla 2001; route lifetime = min link lifetime)", "docs/19 ablation ONLY. 'perhop' (methodology): link i must survive until the cumulative end of hop i; 'wholeroute': every link must survive until the end of the LAST hop, i.e. min link lifetime >= predicted delivery time T; 'wholeroute_deadline': min link lifetime >= the remaining deadline. Applies to the backup candidates' feasibility test; the risk trigger (primary per-hop test) is unchanged"),
 "forceTrigger": ("IMPL", "bool", "none (diagnostic only; False = methodology)", "treats every primary as at risk for the four trigger-based strategies, so that the quality of each strategy's BACKUP SELECTION can be compared on all messages instead of on the few that the trigger flags; never used for the strategy comparison itself"),
 "injectCtrl": ("IMPL", "enum", "none", "'hello': run the Hello exchange on the channel (load only) while the decision uses another information model; isolates the overhead effect of control traffic from the information-quality effect"),
 "ifs": ("IMPL", "s", "802.11p DIFS = SIFS + 2 slots = 58 us; AIFS[AC_BE] = SIFS + 6 slots = 110 us (Eckhoff & Sommer 2012 Table I/II; arXiv:1612.03449 Table 1)", "idle time a sender waits before its backoff starts (collisions=True only); default 0 = legacy behaviour, 58 us in the MAC sensitivity run"),
 "replicaTiming": ("IMPL", "enum", "none", "'prebuilt': legacy table-driven replicas at generation time; 'at_gen': replicas injected at generation (independent background traffic); 'after_discovery': injected when the foreground message has its route (replicas that need discovery)"),
 "seed": ("IMPL", "int", "protocol", "calibration seeds 1-10; final evaluation 30 NEW seeds, untouched"),
}

@dataclass
class Config:
    numUAVs: int = 15
    areaX: float = 700.0
    areaY: float = 700.0
    areaZ: float = 150.0
    communicationRange: float = 300.0
    simTime: float = 120.0
    dt: float = 0.1
    speedMin: float = 10.0
    speedMax: float = 40.0
    speedStd: float = 4.0
    gmAlpha: float = 0.75
    headingStd: float = 0.15
    pitchStd: float = 0.08
    pitchMean: float = 0.0
    perHopDelay: float = 0.35
    mobilityThreshold: float = 1.0
    messageIntervalSec: float = 2.0
    destinationUAV: int = -1          # -1 means "last UAV" (0-based index numUAVs-1)
    messageDeadline: float = 2.0
    maxExtraCopies: int = 1
    txTime: float = 512 * 8 / 2e6
    macAccessMax: float = 2e-3
    retryLimit: int = 3
    carrierSenseRange: float = -1.0   # -1 means "= communicationRange"
    backoffCapExp: int = 3
    collisions: bool = False
    slotTime: float = 13e-6
    cwMin: int = 15
    cwCapExp: int = 6
    interferenceRange: float = -1.0   # -1 means "= communicationRange"
    infoModel: str = "oracle"
    helloTau: float = 0.5
    linkCap: float = 30.0
    helloMin: float = 0.1
    delayModel: str = "backlog"
    primaryPolicy: str = "shortest"
    noRoutePolicy: str = "fail"
    pollInterval: float = 0.1
    extraBudget: int = -1
    tieBreak: str = "bg_first"
    traceSlack: float = 5.0
    radioRate: float = 2e6
    phyOverhead: float = 0.0
    helloBase: int = 12
    helloEntry: int = 36
    helloMode: str = "gossip"
    helloExpireK: float = 3.0
    helloIsolated: float = 1.0
    helloJitter: float = 0.1
    warmStart: bool = True
    rreqBase: int = 19
    rreqNode: int = 36
    rreqJitter: float = 1e-3
    rreqWait: float = 0.02
    rrepPaths: int = 2
    rreqDupMax: int = 3
    rreqTimeout: float = 0.5
    rreqRetry: float = 0.25
    queueInfo: str = "ideal"
    queueAge: float = 0.5
    replicaTiming: str = "prebuilt"
    ctrlPriority: str = "fifo"
    serviceScale: float = 1.0
    forceTrigger: bool = False
    backupFeasibility: str = "perhop"
    injectCtrl: str = "none"
    ifs: float = 0.0
    maxEvalDeadline: float = 0.0
    seed: int = 1

    def dest(self) -> int:
        return self.numUAVs - 1 if self.destinationUAV < 0 else self.destinationUAV

    def csRange(self) -> float:
        return self.communicationRange if self.carrierSenseRange < 0 else self.carrierSenseRange

    def hop_mean(self) -> float:
        """Mean one-hop service time without queueing: transmission + mean first-attempt access delay."""
        acc = (self.cwMin / 2.0) * self.slotTime if self.collisions else self.macAccessMax / 2.0
        return self.txTime + acc

    def airtime(self, nbytes: int) -> float:
        """Air time of a control packet: PHY overhead + payload bits / radio rate."""
        return self.phyOverhead + 8.0 * nbytes / self.radioRate

    def intRange(self) -> float:
        return self.communicationRange if self.interferenceRange < 0 else self.interferenceRange

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=1, sort_keys=True)

    def replace(self, **kw) -> "Config":
        d = asdict(self); d.update(kw); return Config(**d)
