import cppyy, collections
from ns import ns
cppyy.cppdef('''
#include "ns3/core-module.h"
#include "ns3/network-module.h"
#include "ns3/wifi-module.h"
#include <vector>
static std::vector<uint32_t>& BOV(){ static std::vector<uint32_t> v; return v; }
static std::vector<uint32_t>& CWV(){ static std::vector<uint32_t> v; return v; }
static void BO(uint32_t v, uint8_t){ BOV().push_back(v); }
static void CW(uint32_t v, uint8_t){ CWV().push_back(v); }
static void Hook(ns3::Ptr<ns3::NetDevice> d){ auto t=ns3::DynamicCast<ns3::WifiNetDevice>(d)->GetMac()->GetTxop(); t->TraceConnectWithoutContext("BackoffTrace", ns3::MakeCallback(&BO)); t->TraceConnectWithoutContext("CwTrace", ns3::MakeCallback(&CW)); }
static std::vector<uint32_t> GetBO(){ return BOV(); }
static std::vector<uint32_t> GetCW(){ return CWV(); }
''')
cppyy.cppdef('''#include "ns3/address.h"
#include "ns3/ipv4-address.h"
ns3::Address addrFromIp3(ns3::Ipv4Address ip){return ns3::Address(ip);}''')
ns.RngSeedManager.SetSeed(1); ns.RngSeedManager.SetRun(1)
nodes=ns.NodeContainer(); nodes.Create(2)
wifi=ns.WifiHelper(); wifi.SetStandard(ns.WIFI_STANDARD_80211b)
wifi.SetRemoteStationManager("ns3::ConstantRateWifiManager","DataMode",ns.StringValue("DsssRate2Mbps"),"ControlMode",ns.StringValue("DsssRate1Mbps"))
mac=ns.WifiMacHelper(); mac.SetType("ns3::AdhocWifiMac")
ch=ns.YansWifiChannelHelper.Default(); phy=ns.YansWifiPhyHelper(); phy.SetChannel(ch.Create())
phy.Set("TxPowerStart",ns.DoubleValue(39.0)); phy.Set("TxPowerEnd",ns.DoubleValue(39.0))
dev=wifi.Install(phy,mac,nodes)
cppyy.gbl.Hook(dev.Get(0))
pos=ns.CreateObject[ns.ListPositionAllocator](); pos.Add(ns.Vector(0,0,50)); pos.Add(ns.Vector(100,0,50))
mob=ns.MobilityHelper(); mob.SetPositionAllocator(pos); mob.SetMobilityModel("ns3::ConstantPositionMobilityModel"); mob.Install(nodes)
ns.InternetStackHelper().Install(nodes)
a=ns.Ipv4AddressHelper(); a.SetBase(ns.Ipv4Address("10.1.0.0"),ns.Ipv4Mask("255.255.0.0")); ifc=a.Assign(dev)
s=ns.UdpServerHelper(9); sa=s.Install(nodes.Get(1)); sa.Start(ns.Seconds(0)); sa.Stop(ns.Seconds(12))
c=ns.UdpClientHelper(cppyy.gbl.addrFromIp3(ifc.GetAddress(1)),9)
c.SetAttribute("MaxPackets",ns.UintegerValue(4294967295)); c.SetAttribute("Interval",ns.TimeValue(ns.Seconds(0.0005))); c.SetAttribute("PacketSize",ns.UintegerValue(512))
ca=c.Install(nodes.Get(0)); ca.Start(ns.Seconds(1)); ca.Stop(ns.Seconds(11))
ns.Simulator.Stop(ns.Seconds(13)); ns.Simulator.Run(); r=sa.Get(0).__deref__().GetReceived()
bo=list(cppyy.gbl.GetBO()); cw=list(cppyy.gbl.GetCW())
import numpy as np
print("received",r,"goodput",r*512*8/10/1e6)
print("backoff draws n=%d mean %.2f max %d | cw values:"%(len(bo),np.mean(bo),max(bo)), collections.Counter(cw).most_common(5))
