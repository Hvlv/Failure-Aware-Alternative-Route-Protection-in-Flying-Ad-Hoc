"""ns-3 FANET environment (Phase 1).  All network mechanisms are stock ns-3 components; see docs/13.
Parameter tags: [LIT] literature, [CAL] calibrated here, [IMPL] our choice."""
import cppyy, numpy as np, os
from ns import ns
HERE = os.path.dirname(os.path.abspath(__file__))
_loaded = False
def load_cpp():
    global _loaded
    if not _loaded:
        cppyy.cppdef(open(os.path.join(HERE, 'fanet_ns3.hpp')).read()); _loaded = True
    return cppyy.gbl
DEFAULT = dict(
    N=15, areaX=700.0, areaY=700.0, areaZ=150.0,          # [CAL] netsim base case (not from a paper)
    speedMin=10.0, speedMax=40.0,                          # [LIT] QTAR Table II 10-40 m/s
    speedStd=4.0, headingStd=0.15, pitchStd=0.08,           # [IMPL] same GM process as netsim
    gmPerSecondAlpha=0.75, gmStep=0.5,                      # [IMPL] netsim: alpha 0.75 per 1 s lag -> 0.75**0.5 per 0.5 s step
    txPowerDbm=39.0,                                        # [CAL] gives ~300 m decode range under ns-3 Yans log-distance (measured, val_range)
    dataRate='DsssRate2Mbps', ctrlRate='DsssRate1Mbps',     # [LIT] Pu 2018 Table IV: 2 Mbps; control at 1 Mbps = 802.11b basic rate
    rtsCts=False,                                           # [IMPL] stock default (RTS/CTS off); JarmRout names RTS/CTS -> sensitivity
    aodv={},                                                # RFC 3561 / ns-3 defaults unless overridden
    pktSize=512,                                            # [LIT] Pu 2018 Table IV
    macQueueDelay=None,                                     # None = stock ns-3 WifiMacQueue MaxDelay (500 ms)
    dest=None)                                              # None -> last node (as netsim)
def build(seed, rep=0, **kw):
    P = dict(DEFAULT); P.update(kw); N = P['N']; g = load_cpp()
    ns.RngSeedManager.SetSeed(int(seed)); ns.RngSeedManager.SetRun(1)
    g.SR_Reset()
    if P['macQueueDelay'] is not None: ns.Config.SetDefault('ns3::WifiMacQueue::MaxDelay', ns.TimeValue(ns.Seconds(P['macQueueDelay'])))
    nodes = ns.NodeContainer(); nodes.Create(N)
    wifi = ns.WifiHelper(); wifi.SetStandard(ns.WIFI_STANDARD_80211b)
    a = ["ns3::ConstantRateWifiManager", "DataMode", ns.StringValue(P['dataRate']), "ControlMode", ns.StringValue(P['ctrlRate'])]
    if P['rtsCts']: a += ["RtsCtsThreshold", ns.UintegerValue(0)]
    wifi.SetRemoteStationManager(*a)
    mac = ns.WifiMacHelper(); mac.SetType("ns3::AdhocWifiMac")
    ch = ns.YansWifiChannelHelper.Default(); phy = ns.YansWifiPhyHelper(); phy.SetChannel(ch.Create())
    phy.Set("TxPowerStart", ns.DoubleValue(P['txPowerDbm'])); phy.Set("TxPowerEnd", ns.DoubleValue(P['txPowerDbm']))
    dev = wifi.Install(phy, mac, nodes)
    ns.WifiHelper.AssignStreams(dev, 100000 + 100000 * rep)
    mob = ns.MobilityHelper()
    pa = ns.CreateObject[ns.RandomBoxPositionAllocator]()
    pa.SetAttribute("X", ns.StringValue(f"ns3::UniformRandomVariable[Min=0|Max={P['areaX']}]"))
    pa.SetAttribute("Y", ns.StringValue(f"ns3::UniformRandomVariable[Min=0|Max={P['areaY']}]"))
    pa.SetAttribute("Z", ns.StringValue(f"ns3::UniformRandomVariable[Min=0|Max={P['areaZ']}]"))
    pa.AssignStreams(100)          # BEFORE mob.Install(): initial positions are drawn at install time
    mob.SetPositionAllocator(pa)
    if P.get('positions'):                                  # static topology for micro-validation
        lp = ns.CreateObject[ns.ListPositionAllocator]()
        for p in P['positions']: lp.Add(ns.Vector(*p))
        mob.SetPositionAllocator(lp); mob.SetMobilityModel("ns3::ConstantPositionMobilityModel")
    alpha = P['gmPerSecondAlpha'] ** P['gmStep']
    nrm = lambda sd, b: f"ns3::NormalRandomVariable[Mean=0.0|Variance={sd*sd}|Bound={b}]"
    if not P.get('positions'): mob.SetMobilityModel("ns3::GaussMarkovMobilityModel",
        "Bounds", ns.BoxValue(ns.Box(0, P['areaX'], 0, P['areaY'], 0, P['areaZ'])),
        "TimeStep", ns.TimeValue(ns.Seconds(P['gmStep'])), "Alpha", ns.DoubleValue(alpha),
        "MeanVelocity", ns.StringValue(f"ns3::UniformRandomVariable[Min={P['speedMin']}|Max={P['speedMax']}]"),
        "MeanDirection", ns.StringValue("ns3::UniformRandomVariable[Min=0|Max=6.283185307]"),
        "MeanPitch", ns.StringValue("ns3::ConstantRandomVariable[Constant=0.0]"),
        "NormalVelocity", ns.StringValue(nrm(P['speedStd'], 4 * P['speedStd'])),
        "NormalDirection", ns.StringValue(nrm(P['headingStd'], 4 * P['headingStd'])),
        "NormalPitch", ns.StringValue(nrm(P['pitchStd'], 4 * P['pitchStd'])))
    mob.Install(nodes)
    # --- explicit RNG streams: ns-3 otherwise numbers streams from a process-wide counter, so a 2nd build in one process would get
    #     DIFFERENT trajectories for the same seed.  Mobility depends on `seed` only; MAC/AODV/ARP noise on (seed, rep).
    mob.AssignStreams(nodes, 200)
    aodv = ns.AodvHelper()
    for k, v in P['aodv'].items(): aodv.Set(k, v)
    inet = ns.InternetStackHelper(); inet.SetRoutingHelper(aodv); inet.Install(nodes)
    aodv.AssignStreams(nodes, 300000 + 100000 * rep); g.AssignArpStreams(nodes, 400000 + 100000 * rep)
    ad = ns.Ipv4AddressHelper(); ad.SetBase(ns.Ipv4Address("10.1.0.0"), ns.Ipv4Mask("255.255.0.0")); ifc = ad.Assign(dev)
    dst = N - 1 if P['dest'] is None else P['dest']
    g.SR_Init(nodes, dev); g.IP_Init(nodes, ifc, dst); g.L3_Trace(nodes)
    return dict(P=P, nodes=nodes, dev=dev, ifc=ifc, dst=dst, g=g)
def messages(seed, N, simTime=120.0, interval=2.0, dst=None):
    """Same traffic definition as netsim (fanet/mobility.generate_messages): source uniform over non-gateway nodes, one message per interval."""
    dst = N - 1 if dst is None else dst
    rng = np.random.default_rng([seed, 2]); n = int(np.floor(simTime / interval + 1e-9)) + 1
    cand = [i for i in range(N) if i != dst]
    return [dict(id=m, src=int(cand[rng.integers(len(cand))]), dst=dst, gen=(m - 1) * interval) for m in range(1, n + 1)]
def finish(env, T):
    g = env['g']; ns.Simulator.Stop(ns.Seconds(max(T - ns.Simulator.Now().GetSeconds(), 0.0))); ns.Simulator.Run()   # T is ABSOLUTE simulation time
    log = str(g.SR_Dump()); cnt = list(g.Counters()); env['air'] = list(g.Airtime()); g.SR_Reset(); ns.Simulator.Destroy()
    return log, cnt
def parse(log):
    ev = {}
    for l in log.splitlines():
        f = l.split(','); ev.setdefault(f[0], []).append(f[1:])
    return ev

def messages_mf(seed, N, T, rate, flows, dst=None):
    """Multi-flow workload (docs/17): `flows` fixed source UAVs (drawn per seed among the non-gateway nodes), each sending periodic messages
    (period flows/rate s, random phase) to the gateway; aggregate `rate` messages/s for T seconds. [IMPL]"""
    dst = N - 1 if dst is None else dst
    rng = np.random.default_rng([seed, 3]); cand = [i for i in range(N) if i != dst]
    srcs = [int(x) for x in rng.choice(cand, size=min(flows, len(cand)), replace=False)]
    per = flows / rate; out = []
    for s_ in srcs:
        t = rng.random() * per
        while t < T - 1e-9: out.append((t, s_)); t += per
    out.sort()
    return [dict(id=i + 1, src=s_, dst=dst, gen=t) for i, (t, s_) in enumerate(out)]
