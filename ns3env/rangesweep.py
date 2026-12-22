import sys
from ns import ns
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
    mob = ns.MobilityHelper()
    mob.SetPositionAllocator("ns3::GridPositionAllocator","MinX",ns.DoubleValue(0),"MinY",ns.DoubleValue(0),"DeltaX",ns.DoubleValue(d),"DeltaY",ns.DoubleValue(50),"GridWidth",ns.UintegerValue(2),"LayoutType",ns.StringValue("RowFirst"))
    mob.SetMobilityModel("ns3::ConstantPositionMobilityModel"); mob.Install(nodes)
    ns.InternetStackHelper().Install(nodes)
    addr = ns.Ipv4AddressHelper(); addr.SetBase(ns.Ipv4Address("10.1.0.0"), ns.Ipv4Mask("255.255.0.0")); ifc = addr.Assign(dev)
    srv = ns.UdpServerHelper(9); sa = srv.Install(nodes.Get(1)); sa.Start(ns.Seconds(0)); sa.Stop(ns.Seconds(30))
    cl = ns.UdpClientHelper(cppyy.gbl.addrFromIp(ifc.GetAddress(1)), 9)
    cl.SetAttribute("MaxPackets", ns.UintegerValue(100)); cl.SetAttribute("Interval", ns.TimeValue(ns.Seconds(0.1))); cl.SetAttribute("PacketSize", ns.UintegerValue(512))
    ca = cl.Install(nodes.Get(0)); ca.Start(ns.Seconds(1)); ca.Stop(ns.Seconds(30))
    ns.Simulator.Stop(ns.Seconds(30)); ns.Simulator.Run()
    r = sa.Get(0).__deref__().GetReceived()
    ns.Simulator.Destroy()
    return r
txp = float(sys.argv[1])
for d in [float(x) for x in sys.argv[2:]]:
    print(f"txp={txp} d={d}: {run(d,txp)}/100", flush=True)
