"""Environment validation V2/V3 (independent of our method): single-link DCF saturation vs analytic; hidden terminal with/without RTS/CTS."""
import sys, json, cppyy
from ns import ns
import fanet_ns3 as F
F.load_cpp()
cppyy.cppdef('''#include "ns3/address.h"
#include "ns3/ipv4-address.h"
ns3::Address addrFromIp(ns3::Ipv4Address ip){return ns3::Address(ip);}''')
def build(positions, rts=False, seed=1, txp=39.0):
    ns.RngSeedManager.SetSeed(1); ns.RngSeedManager.SetRun(seed)
    n=len(positions); nodes=ns.NodeContainer(); nodes.Create(n)
    wifi=ns.WifiHelper(); wifi.SetStandard(ns.WIFI_STANDARD_80211b)
    args=["ns3::ConstantRateWifiManager","DataMode",ns.StringValue("DsssRate2Mbps"),"ControlMode",ns.StringValue("DsssRate1Mbps")]
    if rts: args += ["RtsCtsThreshold", ns.UintegerValue(0)]
    wifi.SetRemoteStationManager(*args)
    mac=ns.WifiMacHelper(); mac.SetType("ns3::AdhocWifiMac")
    ch=ns.YansWifiChannelHelper.Default(); phy=ns.YansWifiPhyHelper(); phy.SetChannel(ch.Create())
    phy.Set("TxPowerStart",ns.DoubleValue(txp)); phy.Set("TxPowerEnd",ns.DoubleValue(txp))
    dev=wifi.Install(phy,mac,nodes)
    ns.WifiHelper.AssignStreams(dev,100000)
    pos=ns.CreateObject[ns.ListPositionAllocator]()
    for p in positions: pos.Add(ns.Vector(*p))
    mob=ns.MobilityHelper(); mob.SetPositionAllocator(pos); mob.SetMobilityModel("ns3::ConstantPositionMobilityModel"); mob.Install(nodes)
    ns.InternetStackHelper().Install(nodes); cppyy.gbl.AssignArpStreams(nodes,400000)
    a=ns.Ipv4AddressHelper(); a.SetBase(ns.Ipv4Address("10.1.0.0"),ns.Ipv4Mask("255.255.0.0")); ifc=a.Assign(dev)
    return nodes,ifc
def flow(nodes,ifc,src,dst,port,interval,T,pkt=512,start=1,maxp=4294967295):
    s=ns.UdpServerHelper(port); sa=s.Install(nodes.Get(dst)); sa.Start(ns.Seconds(0)); sa.Stop(ns.Seconds(T+start))   # same stop as the client: queued packets draining afterwards must not be counted
    c=ns.UdpClientHelper(cppyy.gbl.addrFromIp(ifc.GetAddress(dst)),port)
    c.SetAttribute("MaxPackets",ns.UintegerValue(maxp)); c.SetAttribute("Interval",ns.TimeValue(ns.Seconds(interval))); c.SetAttribute("PacketSize",ns.UintegerValue(pkt))
    ca=c.Install(nodes.Get(src)); ca.Start(ns.Seconds(start)); ca.Stop(ns.Seconds(T+start)); return sa
def run(T): ns.Simulator.Stop(ns.Seconds(T+6)); ns.Simulator.Run()
out=[]
# V2: saturated single link
T=20
for seed in (1,2,3):
    nodes,ifc=build([(0,0,50),(100,0,50)],seed=seed)
    sa=flow(nodes,ifc,0,1,9,0.0005,T); run(T); r=sa.Get(0).__deref__().GetReceived(); ns.Simulator.Destroy()
    out.append(dict(test="V2_saturation_single_link",seed=seed,rx=r,goodput_Mbps=r*512*8/T/1e6))
    print(out[-1],flush=True)
# V3: hidden terminal A(0)-B(250)-C(500); A and C saturate towards B
for rts in (False,True):  # ARP pre-resolved by single-packet warm-up flows (broadcast ARP is unprotected and would otherwise starve one sender)
    for seed in (1,2,3):
        nodes,ifc=build([(0,0,50),(250,0,50),(500,0,50)],rts=rts,seed=seed)
        flow(nodes,ifc,0,1,20,1.0,1,start=1,maxp=1); flow(nodes,ifc,2,1,21,1.0,1,start=2,maxp=1)  # ARP warm-up
        s1=flow(nodes,ifc,0,1,9,0.004,T,start=4); s2=flow(nodes,ifc,2,1,10,0.004,T,start=4); run(T)
        r1=s1.Get(0).__deref__().GetReceived(); r2=s2.Get(0).__deref__().GetReceived(); ns.Simulator.Destroy()
        sent=int(T/0.004)
        out.append(dict(test="V3_hidden_terminal",rts=rts,seed=seed,sent_each=sent,rx_AB=r1,rx_CB=r2,agg_goodput_Mbps=(r1+r2)*512*8/T/1e6,delivery_ratio=(r1+r2)/(2*sent)))
        print(out[-1],flush=True)
json.dump(out,open("val_mac.json","w"),indent=1)
