import sys, cppyy
cppyy.cppdef('#include "ns3/aodv-module.h"')
from ns import ns

cppyy.cppdef('''#include "ns3/address.h"
#include "ns3/ipv4-address.h"
ns3::Address addrFromIp2(ns3::Ipv4Address ip){return ns3::Address(ip);}''')
def run(stream, runno, T=20):
    ns.RngSeedManager.SetSeed(1); ns.RngSeedManager.SetRun(runno)
    nodes=ns.NodeContainer(); nodes.Create(2)
    wifi=ns.WifiHelper(); wifi.SetStandard(ns.WIFI_STANDARD_80211b)
    wifi.SetRemoteStationManager("ns3::ConstantRateWifiManager","DataMode",ns.StringValue("DsssRate2Mbps"),"ControlMode",ns.StringValue("DsssRate1Mbps"))
    mac=ns.WifiMacHelper(); mac.SetType("ns3::AdhocWifiMac")
    ch=ns.YansWifiChannelHelper.Default(); phy=ns.YansWifiPhyHelper(); phy.SetChannel(ch.Create())
    phy.Set("TxPowerStart",ns.DoubleValue(39.0)); phy.Set("TxPowerEnd",ns.DoubleValue(39.0))
    dev=wifi.Install(phy,mac,nodes)
    if stream is not None: ns.WifiHelper.AssignStreams(dev,stream)
    pos=ns.CreateObject[ns.ListPositionAllocator](); pos.Add(ns.Vector(0,0,50)); pos.Add(ns.Vector(100,0,50))
    mob=ns.MobilityHelper(); mob.SetPositionAllocator(pos); mob.SetMobilityModel("ns3::ConstantPositionMobilityModel"); mob.Install(nodes)
    ns.InternetStackHelper().Install(nodes)
    a=ns.Ipv4AddressHelper(); a.SetBase(ns.Ipv4Address("10.1.0.0"),ns.Ipv4Mask("255.255.0.0")); ifc=a.Assign(dev)
    s=ns.UdpServerHelper(9); sa=s.Install(nodes.Get(1)); sa.Start(ns.Seconds(0)); sa.Stop(ns.Seconds(T+2))
    c=ns.UdpClientHelper(cppyy.gbl.addrFromIp2(ifc.GetAddress(1)),9)
    c.SetAttribute("MaxPackets",ns.UintegerValue(4294967295)); c.SetAttribute("Interval",ns.TimeValue(ns.Seconds(0.0005))); c.SetAttribute("PacketSize",ns.UintegerValue(512))
    ca=c.Install(nodes.Get(0)); ca.Start(ns.Seconds(1)); ca.Stop(ns.Seconds(T+1))
    ns.Simulator.Stop(ns.Seconds(T+3)); ns.Simulator.Run(); r=sa.Get(0).__deref__().GetReceived(); ns.Simulator.Destroy()
    return r*512*8/T/1e6
for stream in (None,):
    print("stream",stream,[round(run(stream,k),4) for k in (1,2,3)],flush=True)
