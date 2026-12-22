import cppyy, fanet_ns3 as F
from ns import ns
g=F.load_cpp()
cppyy.cppdef('''
static std::ostringstream& PL(){ static std::ostringstream s; return s; }
static void PhyB(uint32_t n, ns3::Ptr<const ns3::Packet> p, double pw){ PL()<<"B,"<<n<<","<<ns3::Simulator::Now().GetNanoSeconds()<<","<<p->GetSize()<<"\\n"; }
static void PhyE(uint32_t n, ns3::Ptr<const ns3::Packet> p){ PL()<<"E,"<<n<<","<<ns3::Simulator::Now().GetNanoSeconds()<<","<<p->GetSize()<<"\\n"; }
static void PhyHook(ns3::NodeContainer nodes){ for(uint32_t i=0;i<nodes.GetN();++i){ auto wd=ns3::DynamicCast<ns3::WifiNetDevice>(nodes.Get(i)->GetDevice(0)); wd->GetPhy()->TraceConnectWithoutContext("PhyTxBegin", ns3::MakeBoundCallback(&PhyB,i)); wd->GetPhy()->TraceConnectWithoutContext("PhyTxEnd", ns3::MakeBoundCallback(&PhyE,i)); } }
static std::string PhyDump(){ return PL().str(); }
''')
env=F.build(1,N=4,positions=[(0,0,50),(250,0,50),(500,0,50),(750,0,50)]); gg=env['g']
cppyy.gbl.PhyHook(env['nodes'])
for k in range(3): gg.IP_Schedule(5.0+k*1.0, k+1, 0, 512)
F.finish(env,10.0)
rows=[l.split(',') for l in str(cppyy.gbl.PhyDump()).splitlines()]
# print the last packet's transmissions (after route is established): all B/E events in [7.0,7.1]
ev=[(int(r[2]),r[0],int(r[1]),int(r[3])) for r in rows if 7.0e9<=int(r[2])<=7.1e9]
t0=ev[0][0]
import json
json.dump([dict(t_us=(t-t0)/1e3,kind=k,node=n,size=sz) for t,k,n,sz in ev],open("val_phytrace.json","w"),indent=1)
for t,k,n,sz in ev: print(f"{(t-t0)/1e3:9.1f} us  {k} node{n} size{sz}")
