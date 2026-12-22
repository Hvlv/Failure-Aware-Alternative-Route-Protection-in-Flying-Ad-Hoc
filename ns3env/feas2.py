import sys, cppyy
from ns import ns
cppyy.cppdef(open('srfwd.hpp').read())
g = cppyy.gbl
nodes = ns.NodeContainer(); nodes.Create(4)
wifi = ns.WifiHelper(); wifi.SetStandard(ns.WIFI_STANDARD_80211b)
wifi.SetRemoteStationManager("ns3::ConstantRateWifiManager","DataMode",ns.StringValue("DsssRate2Mbps"),"ControlMode",ns.StringValue("DsssRate1Mbps"))
mac = ns.WifiMacHelper(); mac.SetType("ns3::AdhocWifiMac")
ch = ns.YansWifiChannelHelper.Default(); phy = ns.YansWifiPhyHelper(); phy.SetChannel(ch.Create())
phy.Set("TxPowerStart", ns.DoubleValue(39.0)); phy.Set("TxPowerEnd", ns.DoubleValue(39.0))
dev = wifi.Install(phy, mac, nodes)
pos = ns.CreateObject[ns.ListPositionAllocator]()
for p in [(0,0,50),(250,120,50),(250,-120,50),(500,0,50)]:
    pos.Add(ns.Vector(*p))
mob = ns.MobilityHelper(); mob.SetPositionAllocator(pos); mob.SetMobilityModel("ns3::ConstantPositionMobilityModel"); mob.Install(nodes)
aodv = ns.AodvHelper(); inet = ns.InternetStackHelper(); inet.SetRoutingHelper(aodv); inet.Install(nodes)
g.SR_Init(nodes, dev)
V = g.std.vector['unsigned int']
for m in range(20):
    t = 2.0 + m*0.5
    g.SR_Schedule(t, m, 0, V([0,1,3]), 512)   # primary path via node 1
    g.SR_Schedule(t, m, 1, V([0,2,3]), 512)   # extra copy via node 2
print("ndev",g.SR_NDev()); print("events pending", ns.Simulator.GetEventCount()); ns.Simulator.Stop(ns.Seconds(20)); ns.Simulator.Run(); print("events run", ns.Simulator.GetEventCount()); print(str(g.SR_Dump())[:300]); g.SR_Reset(); ns.Simulator.Destroy()
print("done")
