from ns import ns
import cppyy
cppyy.cppdef('''#include "ns3/address.h"
#include "ns3/ipv4-address.h"
ns3::Address addrFromIp(ns3::Ipv4Address ip){return ns3::Address(ip);}''')
nodes = ns.NodeContainer(); nodes.Create(15)
wifi = ns.WifiHelper(); wifi.SetStandard(ns.WIFI_STANDARD_80211b)
wifi.SetRemoteStationManager("ns3::ConstantRateWifiManager","DataMode",ns.StringValue("DsssRate2Mbps"),"ControlMode",ns.StringValue("DsssRate1Mbps"))
mac = ns.WifiMacHelper(); mac.SetType("ns3::AdhocWifiMac")
ch = ns.YansWifiChannelHelper.Default(); phy = ns.YansWifiPhyHelper(); phy.SetChannel(ch.Create())
dev = wifi.Install(phy, mac, nodes)
mob = ns.MobilityHelper()
mob.SetPositionAllocator("ns3::GridPositionAllocator","MinX",ns.DoubleValue(0),"MinY",ns.DoubleValue(0),"DeltaX",ns.DoubleValue(60),"DeltaY",ns.DoubleValue(50),"GridWidth",ns.UintegerValue(15),"LayoutType",ns.StringValue("RowFirst"))
mob.SetMobilityModel("ns3::ConstantPositionMobilityModel"); mob.Install(nodes)
aodv = ns.AodvHelper(); inet = ns.InternetStackHelper(); inet.SetRoutingHelper(aodv); inet.Install(nodes)
addr = ns.Ipv4AddressHelper(); addr.SetBase(ns.Ipv4Address("10.1.0.0"), ns.Ipv4Mask("255.255.0.0")); ifc = addr.Assign(dev)
print("addr1", ifc.GetAddress(14))
srv = ns.UdpServerHelper(9); sa = srv.Install(nodes.Get(14)); sa.Start(ns.Seconds(0)); sa.Stop(ns.Seconds(10))
cl = ns.UdpClientHelper(cppyy.gbl.addrFromIp(ifc.GetAddress(14)), 9)
cl.SetAttribute("MaxPackets", ns.UintegerValue(10)); cl.SetAttribute("Interval", ns.TimeValue(ns.Seconds(0.5))); cl.SetAttribute("PacketSize", ns.UintegerValue(512))
ca = cl.Install(nodes.Get(0)); ca.Start(ns.Seconds(1)); ca.Stop(ns.Seconds(10))
ns.Simulator.Stop(ns.Seconds(10)); ns.Simulator.Run()
print("received", ns.cppyy.bind_object(sa.Get(0).__deref__(),"ns3::UdpServer").GetReceived() if False else sa.Get(0).__deref__().GetReceived())
ns.Simulator.Destroy()
