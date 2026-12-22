import cppyy, fanet_ns3 as F
from ns import ns
F.load_cpp()
for assign in (False, True):
    nodes=ns.NodeContainer(); nodes.Create(2)
    wifi=ns.WifiHelper(); wifi.SetStandard(ns.WIFI_STANDARD_80211b)
    wifi.SetRemoteStationManager("ns3::ConstantRateWifiManager","DataMode",ns.StringValue("DsssRate2Mbps"),"ControlMode",ns.StringValue("DsssRate1Mbps"))
    mac=ns.WifiMacHelper(); mac.SetType("ns3::AdhocWifiMac")
    ch=ns.YansWifiChannelHelper.Default(); phy=ns.YansWifiPhyHelper(); phy.SetChannel(ch.Create())
    dev=wifi.Install(phy,mac,nodes)
    if assign: ns.WifiHelper.AssignStreams(dev,100000)
    wd=ns.cppyy.bind_object(dev.Get(0).__deref__(),"ns3::WifiNetDevice") if False else None
    tx=cppyy.gbl.ns3.DynamicCast[cppyy.gbl.ns3.WifiNetDevice](dev.Get(0)).GetMac().GetTxop()
    print("assign",assign,"MinCw",tx.GetMinCw(),"MaxCw",tx.GetMaxCw(),"Aifsn",tx.GetAifsn())
    ns.Simulator.Destroy()
