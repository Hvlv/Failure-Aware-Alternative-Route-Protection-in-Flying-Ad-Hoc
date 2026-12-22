import sys
from ns import ns
import cppyy
cppyy.cppdef('''#include "ns3/address.h"
#include "ns3/ipv4-address.h"
ns3::Address addrFromIp(ns3::Ipv4Address ip){return ns3::Address(ip);}''')
seed=int(sys.argv[1]); N=15
ns.RngSeedManager.SetSeed(1); ns.RngSeedManager.SetRun(seed)
nodes = ns.NodeContainer(); nodes.Create(N)
wifi = ns.WifiHelper(); wifi.SetStandard(ns.WIFI_STANDARD_80211b)
wifi.SetRemoteStationManager("ns3::ConstantRateWifiManager","DataMode",ns.StringValue("DsssRate2Mbps"),"ControlMode",ns.StringValue("DsssRate1Mbps"))
mac = ns.WifiMacHelper(); mac.SetType("ns3::AdhocWifiMac")
ch = ns.YansWifiChannelHelper.Default(); phy = ns.YansWifiPhyHelper(); phy.SetChannel(ch.Create())
phy.Set("TxPowerStart", ns.DoubleValue(39.0)); phy.Set("TxPowerEnd", ns.DoubleValue(39.0))
dev = wifi.Install(phy, mac, nodes)
mob = ns.MobilityHelper()
pa = ns.CreateObject[ns.RandomBoxPositionAllocator]()
pa.SetAttribute("X", ns.StringValue("ns3::UniformRandomVariable[Min=0|Max=700]"))
pa.SetAttribute("Y", ns.StringValue("ns3::UniformRandomVariable[Min=0|Max=700]"))
pa.SetAttribute("Z", ns.StringValue("ns3::UniformRandomVariable[Min=0|Max=150]"))
mob.SetPositionAllocator(pa)
mob.SetMobilityModel("ns3::GaussMarkovMobilityModel","Bounds",ns.BoxValue(ns.Box(0,700,0,700,0,150)),
  "TimeStep",ns.TimeValue(ns.Seconds(0.5)),"Alpha",ns.DoubleValue(0.85),
  "MeanVelocity",ns.StringValue("ns3::UniformRandomVariable[Min=10|Max=15]"),
  "MeanDirection",ns.StringValue("ns3::UniformRandomVariable[Min=0|Max=6.283185307]"),
  "MeanPitch",ns.StringValue("ns3::UniformRandomVariable[Min=0|Max=0.05]"),
  "NormalVelocity",ns.StringValue("ns3::NormalRandomVariable[Mean=0.0|Variance=0.0|Bound=0.0]"),
  "NormalDirection",ns.StringValue("ns3::NormalRandomVariable[Mean=0.0|Variance=0.2|Bound=0.4]"),
  "NormalPitch",ns.StringValue("ns3::NormalRandomVariable[Mean=0.0|Variance=0.02|Bound=0.04]"))
mob.Install(nodes)
aodv = ns.AodvHelper(); inet = ns.InternetStackHelper(); inet.SetRoutingHelper(aodv); inet.Install(nodes)
addr = ns.Ipv4AddressHelper(); addr.SetBase(ns.Ipv4Address("10.1.0.0"), ns.Ipv4Mask("255.255.0.0")); ifc = addr.Assign(dev)
srv = ns.UdpServerHelper(9); sa = srv.Install(nodes.Get(N-1)); sa.Start(ns.Seconds(0)); sa.Stop(ns.Seconds(40))
cl = ns.UdpClientHelper(cppyy.gbl.addrFromIp(ifc.GetAddress(N-1)), 9)
cl.SetAttribute("MaxPackets", ns.UintegerValue(30)); cl.SetAttribute("Interval", ns.TimeValue(ns.Seconds(1))); cl.SetAttribute("PacketSize", ns.UintegerValue(512))
ca = cl.Install(nodes.Get(0)); ca.Start(ns.Seconds(5)); ca.Stop(ns.Seconds(40))
ns.Simulator.Stop(ns.Seconds(40)); ns.Simulator.Run()
print("seed",seed,"received", sa.Get(0).__deref__().GetReceived(),"/30")
ns.Simulator.Destroy()
