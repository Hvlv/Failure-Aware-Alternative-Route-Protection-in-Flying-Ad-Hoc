import sys, json
from ns import ns
import fanet_ns3 as F
F.load_cpp()
import cppyy
cppyy.cppdef('''#include "ns3/address.h"
#include "ns3/ipv4-address.h"
ns3::Address addrFromIp(ns3::Ipv4Address ip){return ns3::Address(ip);}''')
def run(d, txp):
    nodes = ns.NodeContainer(); nodes.Create(2)
    wifi = ns.WifiHelper(); wifi.SetStandard(ns.WIFI_STANDARD_80211b)
    wifi.SetRemoteStationManager("ns3::ConstantRateWifiManager","DataMode",ns.StringValue("DsssRate2Mbps"),"ControlMode",ns.StringValue("DsssRate1Mbps"))
    mac = ns.WifiMacHelper(); mac.SetType("ns3::AdhocWifiMac")
    ch = ns.YansWifiChannelHelper.Default(); phy = ns.YansWifiPhyHelper(); phy.SetChannel(ch.Create())
    phy.Set("TxPowerStart", ns.DoubleValue(txp)); phy.Set("TxPowerEnd", ns.DoubleValue(txp))
    dev = wifi.Install(phy, mac, nodes)
    ns.WifiHelper.AssignStreams(dev, 100000)
    mob = ns.MobilityHelper()
    mob.SetPositionAllocator("ns3::GridPositionAllocator","MinX",ns.DoubleValue(0),"MinY",ns.DoubleValue(0),"DeltaX",ns.DoubleValue(d),"DeltaY",ns.DoubleValue(50),"GridWidth",ns.UintegerValue(2),"LayoutType",ns.StringValue("RowFirst"))
    mob.SetMobilityModel("ns3::ConstantPositionMobilityModel"); mob.Install(nodes)
    ns.InternetStackHelper().Install(nodes); cppyy.gbl.AssignArpStreams(nodes, 400000)
    addr = ns.Ipv4AddressHelper(); addr.SetBase(ns.Ipv4Address("10.1.0.0"), ns.Ipv4Mask("255.255.0.0")); ifc = addr.Assign(dev)
    srv = ns.UdpServerHelper(9); sa = srv.Install(nodes.Get(1)); sa.Start(ns.Seconds(0)); sa.Stop(ns.Seconds(30))
    cl = ns.UdpClientHelper(cppyy.gbl.addrFromIp(ifc.GetAddress(1)), 9)
    cl.SetAttribute("MaxPackets", ns.UintegerValue(100)); cl.SetAttribute("Interval", ns.TimeValue(ns.Seconds(0.1))); cl.SetAttribute("PacketSize", ns.UintegerValue(512))
    ca = cl.Install(nodes.Get(0)); ca.Start(ns.Seconds(1)); ca.Stop(ns.Seconds(30))
    ns.Simulator.Stop(ns.Seconds(30)); ns.Simulator.Run()
    r = sa.Get(0).__deref__().GetReceived()
    ns.Simulator.Destroy()
    return r
out=[]
for txp,ds in ((16.0206,[40,50,52,54,55,60,80]),(39.0,[250,290,300,302,304,305,310,320]),(38.0,[280,300,320]),(40.0,[300,320])):
    for d in ds:
        n=run(d,txp); out.append(dict(txPowerDbm=txp,distance_m=d,received=n,sent=100)); print(out[-1],flush=True)
json.dump(out,open("val_range.json","w"),indent=1)
