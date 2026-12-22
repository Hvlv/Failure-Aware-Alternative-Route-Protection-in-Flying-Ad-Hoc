// C++ helpers JIT-compiled through cppyy.  NO global objects with constructors (cppyy does not run them) -> function-local statics only.
#include "ns3/core-module.h"
#include "ns3/network-module.h"
#include "ns3/wifi-module.h"
#include "ns3/internet-module.h"
#include "ns3/mobility-module.h"
#include "ns3/aodv-module.h"
#include "ns3/udp-header.h"
#include "ns3/ipv4-header.h"
#include "ns3/llc-snap-header.h"
#include <vector>
#include <sstream>
#include <cstring>
#define SR_ETH ((uint16_t)0x88B5)
static std::vector<ns3::Ptr<ns3::NetDevice>>& DEV() { static std::vector<ns3::Ptr<ns3::NetDevice>> v; return v; }
static std::vector<ns3::Mac48Address>& MAC() { static std::vector<ns3::Mac48Address> v; return v; }
static std::vector<ns3::Ptr<ns3::Socket>>& TXS() { static std::vector<ns3::Ptr<ns3::Socket>> v; return v; }
static ns3::Ptr<ns3::Socket>& RXS() { static ns3::Ptr<ns3::Socket> s; return s; }
static ns3::NodeContainer& NODES() { static ns3::NodeContainer n; return n; }
static std::ostringstream& LOGS() { static std::ostringstream s; return s; }
static uint32_t& GW() { static uint32_t g = 0; return g; }
static bool& LOGIPTX() { static bool b = false; return b; }
static std::vector<uint64_t>& CNT() { static std::vector<uint64_t> v(64, 0); return v; }   // [0..7] aodv pkts by kind, [8..15] bytes, [16..] mac drops
// packet layout (both IP and raw): msg u32 @0, copy u8 @4, nhops u8 @5, idx u8 @6, path u8[12] @8, gen double @20
static void SR_Tx(uint32_t me, std::vector<uint8_t>& buf) {
  uint32_t msg; std::memcpy(&msg, buf.data(), 4);
  uint32_t nxt = buf[8 + buf[6] + 1];
  ns3::Ptr<ns3::Packet> p = ns3::Create<ns3::Packet>(buf.data(), buf.size());
  LOGS() << "TX," << ns3::Simulator::Now().GetSeconds() << "," << me << "," << msg << "," << (int)buf[4] << "," << nxt << "\n";
  DEV()[me]->Send(p, MAC()[nxt], SR_ETH);
}
static void SR_Recv(ns3::Ptr<ns3::NetDevice> dev, ns3::Ptr<const ns3::Packet> pkt, uint16_t, const ns3::Address&, const ns3::Address&, ns3::NetDevice::PacketType) {
  uint32_t me = dev->GetNode()->GetId(); uint32_t size = pkt->GetSize();
  std::vector<uint8_t> buf(size); pkt->CopyData(buf.data(), size);
  uint32_t msg; std::memcpy(&msg, buf.data(), 4);
  uint8_t nh = buf[5]; uint8_t idx = buf[6] + 1; buf[6] = idx;
  LOGS() << "RX," << ns3::Simulator::Now().GetSeconds() << "," << me << "," << msg << "," << (int)buf[4] << ",-1\n";
  if (idx == nh - 1) { LOGS() << "RAWDELIVER," << ns3::Simulator::Now().GetSeconds() << "," << me << "," << msg << "," << (int)buf[4] << ",-1\n"; return; }
  SR_Tx(me, buf);
}
static void SR_SendImpl(uint32_t msg, uint32_t copy, std::vector<uint32_t> path, uint32_t size) {
  std::vector<uint8_t> buf(size, 0);
  std::memcpy(buf.data(), &msg, 4); buf[4] = copy; buf[5] = path.size(); buf[6] = 0;
  for (size_t i = 0; i < path.size() && i < 12; ++i) buf[8 + i] = path[i];
  double gen = ns3::Simulator::Now().GetSeconds(); std::memcpy(buf.data() + 20, &gen, 8);
  LOGS() << "GEN," << gen << "," << path[0] << "," << msg << "," << copy << ",-1\n";
  SR_Tx(path[0], buf);
}
static void SR_Schedule(double t, uint32_t msg, uint32_t copy, std::vector<uint32_t> path, uint32_t size) {
  ns3::Simulator::Schedule(ns3::Seconds(t), &SR_SendImpl, msg, copy, path, size);
}
// ---- MAC drop trace (retry limit etc.) ----
static void OnDrop(uint32_t node, ns3::WifiMacDropReason r, ns3::Ptr<const ns3::WifiMpdu> mpdu) {
  CNT()[16 + (int)r]++;
  ns3::Ptr<ns3::Packet> q = mpdu->GetPacket()->Copy();
  ns3::LlcSnapHeader llc; uint16_t et = 0; int msg = -1, copy = -1;
  if (q->GetSize() >= 8) { q->RemoveHeader(llc); et = llc.GetType();
    if (et == SR_ETH && q->GetSize() >= 5) { uint8_t b[8]; q->CopyData(b, 8); uint32_t m; std::memcpy(&m, b, 4); msg = m; copy = b[4]; }
    else if (et == 0x0800 && q->GetSize() >= 36) { ns3::Ipv4Header ih; q->RemoveHeader(ih); if (ih.GetProtocol() == 17) { ns3::UdpHeader uh; q->RemoveHeader(uh); if (uh.GetDestinationPort() == 9 && q->GetSize() >= 5) { uint8_t b[8]; q->CopyData(b, 8); uint32_t m; std::memcpy(&m, b, 4); msg = m; copy = b[4]; } } } }
  int rxn = -1; ns3::Mac48Address a1 = mpdu->GetHeader().GetAddr1(); for (uint32_t k = 0; k < MAC().size(); ++k) if (MAC()[k] == a1) rxn = k;
  LOGS() << "MACDROP," << ns3::Simulator::Now().GetSeconds() << "," << node << "," << msg << "," << copy << "," << (int)r << "," << rxn << "\n";
  if (et == SR_ETH) CNT()[24 + (int)r]++; else if (et == 0x0800) CNT()[28 + (int)r]++;
}
static void SR_Init(ns3::NodeContainer nodes, ns3::NetDeviceContainer devs) {
  DEV().clear(); MAC().clear(); NODES() = nodes;
  for (uint32_t i = 0; i < nodes.GetN(); ++i) {
    DEV().push_back(devs.Get(i));
    MAC().push_back(ns3::Mac48Address::ConvertFrom(devs.Get(i)->GetAddress()));
    nodes.Get(i)->RegisterProtocolHandler(ns3::MakeCallback(&SR_Recv), SR_ETH, devs.Get(i), false);
    ns3::Ptr<ns3::WifiNetDevice> wd = ns3::DynamicCast<ns3::WifiNetDevice>(devs.Get(i));
    wd->GetMac()->TraceConnectWithoutContext("DroppedMpdu", ns3::MakeBoundCallback(&OnDrop, i));
  }
}
// ---- IP/UDP foreground traffic over the routing protocol (stock AODV) ----
static void IP_Recv(ns3::Ptr<ns3::Socket> s) {
  ns3::Ptr<ns3::Packet> p;
  while ((p = s->Recv())) {
    std::vector<uint8_t> b(p->GetSize()); p->CopyData(b.data(), b.size());
    uint32_t msg; std::memcpy(&msg, b.data(), 4);
    LOGS() << "IPDELIVER," << ns3::Simulator::Now().GetSeconds() << "," << s->GetNode()->GetId() << "," << msg << "," << (int)b[4] << ",-1\n";
  }
}
static void IP_Init(ns3::NodeContainer nodes, ns3::Ipv4InterfaceContainer ifc, uint32_t dst) {
  TXS().clear(); GW() = dst;
  for (uint32_t i = 0; i < nodes.GetN(); ++i) {
    ns3::Ptr<ns3::Socket> s = ns3::Socket::CreateSocket(nodes.Get(i), ns3::UdpSocketFactory::GetTypeId());
    s->Bind();
    if (i != dst) s->Connect(ns3::InetSocketAddress(ifc.GetAddress(dst), 9));
    TXS().push_back(s);
  }
  RXS() = ns3::Socket::CreateSocket(nodes.Get(dst), ns3::UdpSocketFactory::GetTypeId());
  RXS()->Bind(ns3::InetSocketAddress(ns3::Ipv4Address::GetAny(), 9));
  RXS()->SetRecvCallback(ns3::MakeCallback(&IP_Recv));
}
static void IP_SendImpl(uint32_t msg, uint32_t src, uint32_t size) {
  std::vector<uint8_t> buf(size, 0);
  std::memcpy(buf.data(), &msg, 4); buf[4] = 0;
  double gen = ns3::Simulator::Now().GetSeconds(); std::memcpy(buf.data() + 20, &gen, 8);
  LOGS() << "GEN," << gen << "," << src << "," << msg << ",0,-1\n";
  TXS()[src]->Send(ns3::Create<ns3::Packet>(buf.data(), size));
}
static void IP_Schedule(double t, uint32_t msg, uint32_t src, uint32_t size) { ns3::Simulator::Schedule(ns3::Seconds(t), &IP_SendImpl, msg, src, size); }
// ---- AODV control-plane counters (RFC 3561 message types; hello = RREP with dst==origin) ----
static void L3Tx(uint32_t node, ns3::Ptr<const ns3::Packet> p, ns3::Ptr<ns3::Ipv4>, uint32_t) {
  ns3::Ptr<ns3::Packet> q = p->Copy(); ns3::Ipv4Header h; q->RemoveHeader(h);
  if (h.GetProtocol() != 17) return;
  ns3::UdpHeader u; q->RemoveHeader(u);
  if (u.GetDestinationPort() == 9 && q->GetSize() >= 5) { uint8_t b9[8]; q->CopyData(b9, 8); uint32_t m9; std::memcpy(&m9, b9, 4);
    if (LOGIPTX()) LOGS() << "IPTX," << ns3::Simulator::Now().GetSeconds() << "," << node << "," << m9 << ",0,-1\n"; return; }
  if (u.GetDestinationPort() != 654 || q->GetSize() < 1) return;
  uint8_t b[24] = {0}; q->CopyData(b, std::min<uint32_t>(q->GetSize(), 24));
  int kind = b[0];                       // 1 RREQ 2 RREP 3 RERR 4 RREP-ACK
  if (kind == 2 && q->GetSize() >= 16 && std::memcmp(b + 4, b + 12, 4) == 0) kind = 5;   // Hello
  if (kind > 7) kind = 7;
  CNT()[kind]++; CNT()[8 + kind] += p->GetSize();
}
static void L3_Trace(ns3::NodeContainer nodes) {
  for (uint32_t i = 0; i < nodes.GetN(); ++i) {
    ns3::Ptr<ns3::Ipv4L3Protocol> l3 = nodes.Get(i)->GetObject<ns3::Ipv4L3Protocol>();
    l3->TraceConnectWithoutContext("Tx", ns3::MakeBoundCallback(&L3Tx, i));
  }
}
// ---- positions and routing tables (read-only) ----
static void PosLogImpl(double period, double until) {
  double t = ns3::Simulator::Now().GetSeconds();
  for (uint32_t i = 0; i < NODES().GetN(); ++i) {
    ns3::Vector v = NODES().Get(i)->GetObject<ns3::MobilityModel>()->GetPosition();
    LOGS() << "POS," << t << "," << i << "," << v.x << "," << v.y << "," << v.z << "\n";
  }
  if (t + period <= until) ns3::Simulator::Schedule(ns3::Seconds(period), &PosLogImpl, period, until);
}
static void PosLog(double period, double until) { ns3::Simulator::Schedule(ns3::Seconds(0), &PosLogImpl, period, until); }
static std::string AodvTable(uint32_t node) {
  std::ostringstream oss; ns3::Ptr<ns3::OutputStreamWrapper> w = ns3::Create<ns3::OutputStreamWrapper>(&oss);
  NODES().Get(node)->GetObject<ns3::Ipv4>()->GetRoutingProtocol()->PrintRoutingTable(w, ns3::Time::S);
  return oss.str();
}

// ---- per-hop MAC success (ACKed MPDU) and L3 drops, only when LOGIPTX (cause-attribution runs) ----
static void ParseMsg(ns3::Ptr<const ns3::WifiMpdu> mpdu, int& msg, int& copy) {
  msg = -1; copy = -1; ns3::Ptr<ns3::Packet> q = mpdu->GetPacket()->Copy(); ns3::LlcSnapHeader llc;
  if (q->GetSize() < 8) return; q->RemoveHeader(llc); uint16_t et = llc.GetType();
  if (et == SR_ETH && q->GetSize() >= 5) { uint8_t b[8]; q->CopyData(b, 8); uint32_t m; std::memcpy(&m, b, 4); msg = m; copy = b[4]; }
  else if (et == 0x0800 && q->GetSize() >= 36) { ns3::Ipv4Header ih; q->RemoveHeader(ih); if (ih.GetProtocol() == 17) { ns3::UdpHeader uh; q->RemoveHeader(uh); if (uh.GetDestinationPort() == 9 && q->GetSize() >= 5) { uint8_t b[8]; q->CopyData(b, 8); uint32_t m; std::memcpy(&m, b, 4); msg = m; copy = b[4]; } } }
}
static void AodvEntry(uint32_t node, std::string& nh, std::string& st) {
  nh = "-"; st = "-"; std::string tab = AodvTable(node); std::istringstream is(tab); std::string ln; std::string key = "10.1.0." + std::to_string(GW() + 1);
  while (std::getline(is, ln)) { std::istringstream ls(ln); std::vector<std::string> t; std::string w; while (ls >> w) t.push_back(w);
    if (t.size() >= 6 && t[0] == key) { nh = t[1]; st = t[3]; } }
}
static void OnAcked(uint32_t node, ns3::Ptr<const ns3::WifiMpdu> mpdu) {
  if (!LOGIPTX()) return; int msg, copy; ParseMsg(mpdu, msg, copy); if (msg < 0) return;
  int rxn = -1; ns3::Mac48Address a1 = mpdu->GetHeader().GetAddr1(); for (uint32_t k = 0; k < MAC().size(); ++k) if (MAC()[k] == a1) rxn = k;
  std::string nh = "-", st = "-"; if (copy == 0 && rxn >= 0 && (uint32_t)rxn != GW()) AodvEntry(rxn, nh, st);      // IP packet handed to a relay: what does the relay's AODV table say right now?
  LOGS() << "ACKED," << ns3::Simulator::Now().GetSeconds() << "," << node << "," << msg << "," << copy << "," << rxn << "," << nh << "," << st << "\n";
}
static void AckInit(ns3::NetDeviceContainer devs) {
  for (uint32_t i = 0; i < devs.GetN(); ++i) { ns3::Ptr<ns3::WifiNetDevice> wd = ns3::DynamicCast<ns3::WifiNetDevice>(devs.Get(i));
    wd->GetMac()->TraceConnectWithoutContext("AckedMpdu", ns3::MakeBoundCallback(&OnAcked, i)); }
}
static std::string AodvTable(uint32_t node);
static void L3Drop(uint32_t node, const ns3::Ipv4Header& h, ns3::Ptr<const ns3::Packet> p, ns3::Ipv4L3Protocol::DropReason r, ns3::Ptr<ns3::Ipv4>, uint32_t) {
  if (!LOGIPTX() || h.GetProtocol() != 17) return;
  ns3::Ptr<ns3::Packet> q = p->Copy(); ns3::UdpHeader u; if (q->GetSize() < 8 + 5) return; q->RemoveHeader(u);
  if (u.GetDestinationPort() != 9) return;
  uint8_t b[8]; q->CopyData(b, 8); uint32_t m; std::memcpy(&m, b, 4);
  std::string nh, st; AodvEntry(node, nh, st);
  LOGS() << "L3DROP," << ns3::Simulator::Now().GetSeconds() << "," << node << "," << m << ",0," << (int)r << "," << nh << "," << st << "\n";
}
static void L3DropInit(ns3::NodeContainer nodes) {
  for (uint32_t i = 0; i < nodes.GetN(); ++i) { ns3::Ptr<ns3::Ipv4L3Protocol> l3 = nodes.Get(i)->GetObject<ns3::Ipv4L3Protocol>(); l3->TraceConnectWithoutContext("Drop", ns3::MakeBoundCallback(&L3Drop, i)); }
}
static std::string SR_Dump() { return LOGS().str(); }
static std::vector<uint64_t> Counters() { return CNT(); }
// ---- read-only state access for strategy decisions ----
static uint32_t QLen(uint32_t node) {
  ns3::Ptr<ns3::WifiNetDevice> wd = ns3::DynamicCast<ns3::WifiNetDevice>(DEV()[node]);
  return wd->GetMac()->GetTxop()->GetWifiMacQueue()->GetNPackets();
}
static std::vector<double> State() {          // x,y,z,vx,vy,vz per node (true state)
  std::vector<double> v;
  for (uint32_t i = 0; i < NODES().GetN(); ++i) {
    ns3::Ptr<ns3::MobilityModel> m = NODES().Get(i)->GetObject<ns3::MobilityModel>();
    ns3::Vector p = m->GetPosition(), q = m->GetVelocity();
    v.push_back(p.x); v.push_back(p.y); v.push_back(p.z); v.push_back(q.x); v.push_back(q.y); v.push_back(q.z);
  }
  return v;
}

// ---- airtime accounting: every PHY transmission attempt (data, retransmissions, ACK/RTS/CTS), classified ----
// class: 0 MAC control (ACK/RTS/CTS), 1 primary IP/UDP data, 2 AODV, 3 ARP, 4 raw copy (copy byte 1: foreground copy), 5 raw background (copy byte 2), 6 info reports, 7 other
static std::vector<double>& AIRS() { static std::vector<double> v(16, 0.0); return v; }
static std::vector<double>& ATTS() { static std::vector<double> v(16, 0.0); return v; }
#define BCN_ETH ((uint16_t)0x88B6)
static void OnPhyTx(uint32_t node, ns3::WifiConstPsduMap psduMap, ns3::WifiTxVector txVector, double) {
  ns3::Ptr<ns3::WifiNetDevice> wd = ns3::DynamicCast<ns3::WifiNetDevice>(DEV()[node]);
  double d = ns3::WifiPhy::CalculateTxDuration(psduMap, txVector, wd->GetPhy()->GetPhyBand()).GetSeconds();
  ns3::Ptr<const ns3::WifiPsdu> psdu = psduMap.begin()->second; int cls = 7;
  const ns3::WifiMacHeader& h = psdu->GetHeader(0);
  if (h.IsAck() || h.IsRts() || h.IsCts()) cls = 0;
  else if (h.IsData()) {
    ns3::Ptr<ns3::Packet> q = psdu->GetPayload(0)->Copy(); ns3::LlcSnapHeader llc;
    if (q->GetSize() >= 8) { q->RemoveHeader(llc); uint16_t et = llc.GetType();
      if (et == SR_ETH && q->GetSize() >= 5) { uint8_t b[8]; q->CopyData(b, 8); cls = (b[4] == 2) ? 5 : 4; }
      else if (et == BCN_ETH) cls = 6;
      else if (et == 0x0806) cls = 3;
      else if (et == 0x0800 && q->GetSize() >= 28) { ns3::Ipv4Header ih; q->RemoveHeader(ih); if (ih.GetProtocol() == 17) { ns3::UdpHeader uh; q->RemoveHeader(uh); cls = (uh.GetDestinationPort() == 654) ? 2 : 1; } } }
  }
  AIRS()[cls] += d; ATTS()[cls] += 1;
}
static void AirInit(ns3::NetDeviceContainer devs) {
  for (uint32_t i = 0; i < devs.GetN(); ++i) { ns3::Ptr<ns3::WifiNetDevice> wd = ns3::DynamicCast<ns3::WifiNetDevice>(devs.Get(i));
    wd->GetPhy()->TraceConnectWithoutContext("PhyTxPsduBegin", ns3::MakeBoundCallback(&OnPhyTx, i)); }
}
static std::vector<double> Airtime() { std::vector<double> v = AIRS(); v.insert(v.end(), ATTS().begin(), ATTS().end()); return v; }
// ---- information exchange: every node floods a state report (pos, vel, queue length) every `period` s; each node rebroadcasts each report once.
// Real broadcast frames on the shared channel (basic rate, no ACK) -> their airtime and their effect on congestion are in the simulation.
// ---- docs/23: delay-estimator state carried in the FREE bytes 40..47 of the 48-B report (no change of frame size or airtime). Only active when EST_ON (mp runs).
static bool& EST_ON() { static bool b = false; return b; }
static const double EWB[3] = {0.1, 0.1, 0.3};            // EWMA weights beta (EED eq. 2). Estimate 0 = EED as published (service time of every unicast MPDU incl. retry-limit drops); estimates 1,2 = successful (ACKed) unicast MPDUs only [IMPL, motivated by FIT5]
static std::vector<std::array<double, 3>>& EWS() { static std::vector<std::array<double, 3>> v; return v; }   // per node: EWMA of unicast MAC service time (HOL to ACK/drop), seconds
static std::vector<double>& QBAR() { static std::vector<double> v; return v; }                              // per node: EWMA (beta 0.1 per 0.1 s tick) of the MAC queue length (EED eq. 16)
static std::vector<double>& CBRV() { static std::vector<double> v; return v; }                              // per node: EWMA (beta 0.1 per 0.1 s tick) of the PHY busy fraction
struct Rep { double rx; float x, y, z, vx, vy, vz; uint16_t q; uint32_t seq; uint8_t valid; uint8_t gwup; float gwexp; uint16_t ea, eb, ec; uint8_t qb, cb; };   // docs/22: gwup/gwexp = reported AODV state of the origin's entry for the gateway
static std::vector<std::vector<Rep>>& REP() { static std::vector<std::vector<Rep>> v; return v; }
static ns3::Ptr<ns3::UniformRandomVariable>& JIT() { static ns3::Ptr<ns3::UniformRandomVariable> p; return p; }
static uint32_t& BSIZE() { static uint32_t s = 48; return s; }
static void BcnTx(uint32_t me, std::vector<uint8_t> buf) {
  DEV()[me]->Send(ns3::Create<ns3::Packet>(buf.data(), buf.size()), ns3::Mac48Address::GetBroadcast(), BCN_ETH);
}
static void BcnRecv(ns3::Ptr<ns3::NetDevice> dev, ns3::Ptr<const ns3::Packet> pkt, uint16_t, const ns3::Address&, const ns3::Address&, ns3::NetDevice::PacketType) {
  uint32_t me = dev->GetNode()->GetId(); std::vector<uint8_t> b(pkt->GetSize()); pkt->CopyData(b.data(), b.size());
  uint32_t origin = b[0]; uint32_t seq; std::memcpy(&seq, b.data() + 4, 4);
  if (origin >= REP().size() || origin == me) return;
  Rep& r = REP()[me][origin];
  if (r.valid && seq <= r.seq) return;
  r.valid = 1; r.seq = seq; r.rx = ns3::Simulator::Now().GetSeconds();
  float f[6]; std::memcpy(f, b.data() + 8, 24); r.x = f[0]; r.y = f[1]; r.z = f[2]; r.vx = f[3]; r.vy = f[4]; r.vz = f[5]; std::memcpy(&r.q, b.data() + 32, 2);
  if (b.size() >= 40) { r.gwup = b[34]; std::memcpy(&r.gwexp, b.data() + 36, 4); }
  if (b.size() >= 48) { std::memcpy(&r.ea, b.data() + 40, 2); std::memcpy(&r.eb, b.data() + 42, 2); std::memcpy(&r.ec, b.data() + 44, 2); r.qb = b[46]; r.cb = b[47]; }
  CNT()[41]++;                                                                   // rebroadcasts
  ns3::Simulator::Schedule(ns3::Seconds(JIT()->GetValue(0.0, 0.01)), &BcnTx, me, b);
}
static uint32_t QLen(uint32_t node);
static void BcnOriginate(uint32_t me, double period, double until, uint32_t seq) {
  double t = ns3::Simulator::Now().GetSeconds();
  ns3::Ptr<ns3::MobilityModel> m = NODES().Get(me)->GetObject<ns3::MobilityModel>(); ns3::Vector p = m->GetPosition(), q = m->GetVelocity();
  std::vector<uint8_t> b(BSIZE(), 0); b[0] = me; std::memcpy(b.data() + 4, &seq, 4);
  float f[6] = {(float)p.x, (float)p.y, (float)p.z, (float)q.x, (float)q.y, (float)q.z}; std::memcpy(b.data() + 8, f, 24);
  uint16_t ql = QLen(me); std::memcpy(b.data() + 32, &ql, 2);
  { uint8_t up = 0; float ex = 0; if (me == GW()) { up = 1; ex = 1e9f; } else { std::string tab = AodvTable(me); std::istringstream is(tab); std::string ln; std::string key = "10.1.0." + std::to_string(GW() + 1);
      while (std::getline(is, ln)) { std::istringstream ls(ln); std::vector<std::string> t; std::string w; while (ls >> w) t.push_back(w);
        if (t.size() >= 6 && t[0] == key) { up = (t[3] == "UP"); try { std::string e = t[4]; if (!e.empty() && e[0] == '+') e = e.substr(1); if (!e.empty() && e.back() == 's') e.pop_back(); ex = std::stof(e); } catch (...) { ex = 0; } } } }
    b[34] = up; std::memcpy(b.data() + 36, &ex, 4); }
  if (EST_ON() && b.size() >= 48 && me < EWS().size()) { uint16_t e[3]; for (int k = 0; k < 3; ++k) e[k] = (uint16_t)std::min(65535.0, EWS()[me][k] / 20e-6); std::memcpy(b.data() + 40, e, 6);
    b[46] = (uint8_t)std::min(255.0, QBAR()[me] * 4.0); b[47] = (uint8_t)std::min(255.0, CBRV()[me] * 255.0); }
  Rep& r = REP()[me][me]; r.valid = 1; r.seq = seq; r.rx = t; r.x = f[0]; r.y = f[1]; r.z = f[2]; r.vx = f[3]; r.vy = f[4]; r.vz = f[5]; r.q = ql; r.gwup = b[34]; std::memcpy(&r.gwexp, b.data() + 36, 4); std::memcpy(&r.ea, b.data() + 40, 2); std::memcpy(&r.eb, b.data() + 42, 2); std::memcpy(&r.ec, b.data() + 44, 2); r.qb = b[46]; r.cb = b[47];
  CNT()[40]++; BcnTx(me, b);
  if (t + period <= until) ns3::Simulator::Schedule(ns3::Seconds(period), &BcnOriginate, me, period, until, seq + 1);
}
static void BcnInit(ns3::NodeContainer nodes, ns3::NetDeviceContainer devs, double period, double until, uint32_t size, int64_t stream) {
  JIT() = ns3::CreateObject<ns3::UniformRandomVariable>(); JIT()->SetStream(stream); BSIZE() = size;
  REP().assign(nodes.GetN(), std::vector<Rep>(nodes.GetN(), Rep{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0}));
  for (uint32_t i = 0; i < nodes.GetN(); ++i) {
    nodes.Get(i)->RegisterProtocolHandler(ns3::MakeCallback(&BcnRecv), BCN_ETH, devs.Get(i), false);
    ns3::Simulator::Schedule(ns3::Seconds(JIT()->GetValue(0.0, period)), &BcnOriginate, i, period, until, (uint32_t)1);
  }
}
static std::vector<double> RepTable(uint32_t me) {          // per origin: valid, rx_time, x,y,z, vx,vy,vz, q   (9 numbers)
  std::vector<double> v; for (auto& r : REP()[me]) { v.push_back(r.valid); v.push_back(r.rx); v.push_back(r.x); v.push_back(r.y); v.push_back(r.z); v.push_back(r.vx); v.push_back(r.vy); v.push_back(r.vz); v.push_back(r.q); }
  return v;
}
static std::vector<double> RepAodv(uint32_t me) { std::vector<double> v; for (auto& r : REP()[me]) { v.push_back(r.gwup); v.push_back(r.gwexp); } return v; }   // per origin: reported gw-route UP flag, remaining lifetime
static void SetLogIpTx(bool b) { LOGIPTX() = b; }
static void AssignArpStreams(ns3::NodeContainer nodes, int64_t base) {
  for (uint32_t i = 0; i < nodes.GetN(); ++i) { ns3::Ptr<ns3::ArpL3Protocol> a = nodes.Get(i)->GetObject<ns3::ArpL3Protocol>(); if (a) a->AssignStreams(base + i); }
}

// ---- docs/18: AODV control-plane observation at each node (READ-ONLY: no effect on the simulation) ----
// RERR packets received by a node: [time, mentions_gateway(0/1), n_unreachable]
static std::vector<std::vector<double>>& RERRS() { static std::vector<std::vector<double>> v; return v; }
static void OnRxRerr(uint32_t node, ns3::Ptr<const ns3::Packet> p, ns3::Ptr<ns3::Ipv4>, uint32_t) {
  ns3::Ptr<ns3::Packet> q = p->Copy(); ns3::Ipv4Header ih; if (q->GetSize() < 20) return; q->PeekHeader(ih);
  if (ih.GetProtocol() != 17) return; q->RemoveHeader(ih); ns3::UdpHeader uh; if (q->GetSize() < 8) return; q->RemoveHeader(uh);
  if (uh.GetDestinationPort() != 654 || q->GetSize() < 4) return;
  std::vector<uint8_t> b(q->GetSize()); q->CopyData(b.data(), b.size());
  if (b[0] != 3) return;                                    // AODV type 3 = RERR; layout: type(1) flag(1) reserved(1) destCount(1) then (addr 4, seq 4)*
  uint32_t n = b[3]; double gw = 0; uint32_t gwip = 0x0a010000u + GW() + 1;
  for (uint32_t k = 0; k < n && 4 + 8 * (k + 1) <= b.size(); ++k) { uint32_t a = (uint32_t(b[4 + 8 * k]) << 24) | (uint32_t(b[5 + 8 * k]) << 16) | (uint32_t(b[6 + 8 * k]) << 8) | uint32_t(b[7 + 8 * k]); if (a == gwip) gw = 1; }
  if (RERRS().size() <= node) RERRS().resize(node + 1);
  RERRS()[node].push_back(ns3::Simulator::Now().GetSeconds()); RERRS()[node].push_back(gw); RERRS()[node].push_back(n);
}
static void RerrInit(ns3::NodeContainer nodes) {
  RERRS().assign(nodes.GetN(), std::vector<double>());
  for (uint32_t i = 0; i < nodes.GetN(); ++i) { ns3::Ptr<ns3::Ipv4L3Protocol> l3 = nodes.Get(i)->GetObject<ns3::Ipv4L3Protocol>(); l3->TraceConnectWithoutContext("Rx", ns3::MakeBoundCallback(&OnRxRerr, i)); }
}
static std::vector<double> RerrLog(uint32_t node) { if (node < RERRS().size()) return RERRS()[node]; return std::vector<double>(); }

// ================= docs/23: per-MPDU MAC service-time / queue / channel-busy instrumentation (READ-ONLY, no effect on the simulation) =================
#include <map>
#include <array>
struct MpRec { double tenq; double tfirst; int cls; int msg; int copy; int ntx; };
static std::vector<std::map<uint64_t, MpRec>>& MPS() { static std::vector<std::map<uint64_t, MpRec>> v; return v; }
static std::vector<double>& LASTDONE() { static std::vector<double> v; return v; }
static std::vector<double>& BUSYC() { static std::vector<double> v; return v; }     // cumulative non-idle PHY time per node (CCA busy + RX + TX), counted when the state period is logged
static std::vector<double>& TXC() { static std::vector<double> v; return v; }       // cumulative own transmit time
static std::ostringstream& MPLOGS() { static std::ostringstream s; return s; }
static bool& MPON() { static bool b = false; return b; }
static void ClassifyMpdu(ns3::Ptr<const ns3::Packet> pk, int& cls, int& msg, int& copy) {
  cls = 7; msg = -1; copy = -1; ns3::Ptr<ns3::Packet> q = pk->Copy(); ns3::LlcSnapHeader llc;
  if (q->GetSize() < 8) return; q->RemoveHeader(llc); uint16_t et = llc.GetType();
  if (et == SR_ETH && q->GetSize() >= 5) { uint8_t b[8]; q->CopyData(b, 8); uint32_t m; std::memcpy(&m, b, 4); msg = m; copy = b[4]; cls = (b[4] == 2) ? 5 : 4; }
  else if (et == BCN_ETH) cls = 6;
  else if (et == 0x0806) cls = 3;
  else if (et == 0x0800 && q->GetSize() >= 28) { ns3::Ipv4Header ih; q->RemoveHeader(ih);
    if (ih.GetProtocol() == 17) { ns3::UdpHeader uh; q->RemoveHeader(uh);
      if (uh.GetDestinationPort() == 654) cls = 2;
      else { cls = 1; if (uh.GetDestinationPort() == 9 && q->GetSize() >= 5) { uint8_t b[8]; q->CopyData(b, 8); uint32_t m; std::memcpy(&m, b, 4); msg = m; copy = b[4]; } } } }
}
static void MpFinish(uint32_t node, uint64_t uid, int kind, double tdone, int rxn) {
  if (node >= MPS().size()) return; auto it = MPS()[node].find(uid); if (it == MPS()[node].end()) return;
  MpRec r = it->second; MPS()[node].erase(it);
  double thol = -1;
  if (kind <= 2) { thol = std::max(r.tenq, LASTDONE()[node]); LASTDONE()[node] = tdone; }
  if (EST_ON() && kind <= 1 && node < EWS().size()) { double sv = tdone - thol; for (int k = 0; k < 3; ++k) if (k == 0 || kind == 0) EWS()[node][k] = (1.0 - EWB[k]) * EWS()[node][k] + EWB[k] * sv; }
  MPLOGS() << "MP," << node << "," << r.cls << "," << r.msg << "," << r.copy << "," << r.tenq << "," << thol << "," << r.tfirst << "," << tdone << "," << kind << "," << r.ntx << "," << rxn << "\n";
}
static int RxnOf(ns3::Ptr<const ns3::WifiMpdu> mpdu) { int rxn = -1; ns3::Mac48Address a1 = mpdu->GetHeader().GetAddr1(); for (uint32_t k = 0; k < MAC().size(); ++k) if (MAC()[k] == a1) rxn = k; return rxn; }
static void OnQEnq(uint32_t node, ns3::Ptr<const ns3::WifiMpdu> mpdu) {
  MpRec r; r.tenq = ns3::Simulator::Now().GetSeconds(); r.tfirst = -1; r.ntx = 0; ClassifyMpdu(mpdu->GetPacket(), r.cls, r.msg, r.copy);
  MPS()[node][mpdu->GetPacket()->GetUid()] = r;
}
static void OnMpAcked(uint32_t node, ns3::Ptr<const ns3::WifiMpdu> mpdu) { MpFinish(node, mpdu->GetPacket()->GetUid(), 0, ns3::Simulator::Now().GetSeconds(), RxnOf(mpdu)); }
static void OnMpDropped(uint32_t node, ns3::WifiMacDropReason r, ns3::Ptr<const ns3::WifiMpdu> mpdu) {
  int kind = 5; if (r == ns3::WIFI_MAC_DROP_REACHED_RETRY_LIMIT) kind = 1; else if (r == ns3::WIFI_MAC_DROP_EXPIRED_LIFETIME) kind = 3; else if (r == ns3::WIFI_MAC_DROP_FAILED_ENQUEUE) kind = 4;
  if (kind == 4) { MpRec rr; rr.tenq = ns3::Simulator::Now().GetSeconds(); rr.tfirst = -1; rr.ntx = 0; ClassifyMpdu(mpdu->GetPacket(), rr.cls, rr.msg, rr.copy); MPS()[node][mpdu->GetPacket()->GetUid()] = rr; }
  MpFinish(node, mpdu->GetPacket()->GetUid(), kind, ns3::Simulator::Now().GetSeconds(), RxnOf(mpdu));
}
static void OnMpPhyTx(uint32_t node, ns3::WifiConstPsduMap psduMap, ns3::WifiTxVector txVector, double) {
  ns3::Ptr<const ns3::WifiPsdu> psdu = psduMap.begin()->second; const ns3::WifiMacHeader& h = psdu->GetHeader(0);
  if (!h.IsData()) return;
  uint64_t uid = psdu->GetPayload(0)->GetUid(); if (node >= MPS().size()) return; auto it = MPS()[node].find(uid); if (it == MPS()[node].end()) return;
  double now = ns3::Simulator::Now().GetSeconds(); it->second.ntx++; if (it->second.tfirst < 0) it->second.tfirst = now;
  if (h.GetAddr1().IsGroup()) { ns3::Ptr<ns3::WifiNetDevice> wd = ns3::DynamicCast<ns3::WifiNetDevice>(DEV()[node]);
    double d = ns3::WifiPhy::CalculateTxDuration(psduMap, txVector, wd->GetPhy()->GetPhyBand()).GetSeconds(); MpFinish(node, uid, 2, now + d, -1); }
}
static void OnPhyState(uint32_t node, ns3::Time start, ns3::Time dur, ns3::WifiPhyState st) {
  if (st == ns3::WifiPhyState::IDLE) return; BUSYC()[node] += dur.GetSeconds(); if (st == ns3::WifiPhyState::TX) TXC()[node] += dur.GetSeconds();
}
static void MpInit(ns3::NetDeviceContainer devs) {
  MPON() = true; EST_ON() = true; uint32_t n = devs.GetN(); EWS().assign(n, std::array<double, 3>{2.81e-3, 2.81e-3, 2.81e-3}); QBAR().assign(n, 0.0); CBRV().assign(n, 0.0); MPS().assign(n, std::map<uint64_t, MpRec>()); LASTDONE().assign(n, 0.0); BUSYC().assign(n, 0.0); TXC().assign(n, 0.0); MPLOGS().str("");
  for (uint32_t i = 0; i < n; ++i) { ns3::Ptr<ns3::WifiNetDevice> wd = ns3::DynamicCast<ns3::WifiNetDevice>(devs.Get(i));
    wd->GetMac()->GetTxop()->GetWifiMacQueue()->TraceConnectWithoutContext("Enqueue", ns3::MakeBoundCallback(&OnQEnq, i));
    wd->GetMac()->TraceConnectWithoutContext("AckedMpdu", ns3::MakeBoundCallback(&OnMpAcked, i));
    wd->GetMac()->TraceConnectWithoutContext("DroppedMpdu", ns3::MakeBoundCallback(&OnMpDropped, i));
    wd->GetPhy()->TraceConnectWithoutContext("PhyTxPsduBegin", ns3::MakeBoundCallback(&OnMpPhyTx, i));
    wd->GetPhy()->GetState()->TraceConnectWithoutContext("State", ns3::MakeBoundCallback(&OnPhyState, i)); }
}
static void NodeSnapImpl(double period, double until) {
  double t = ns3::Simulator::Now().GetSeconds();
  { static std::vector<double> lastb; if (lastb.size() != NODES().GetN()) lastb.assign(NODES().GetN(), 0.0);
    for (uint32_t i = 0; i < NODES().GetN(); ++i) { double fb = (BUSYC()[i] - lastb[i]) / period; lastb[i] = BUSYC()[i]; if (t > 0) { CBRV()[i] = 0.9 * CBRV()[i] + 0.1 * std::min(1.0, fb); QBAR()[i] = 0.9 * QBAR()[i] + 0.1 * (double)QLen(i); } } }
  for (uint32_t i = 0; i < NODES().GetN(); ++i) MPLOGS() << "NS," << t << "," << i << "," << QLen(i) << "," << BUSYC()[i] << "," << TXC()[i] << "\n";
  if (t + period <= until) ns3::Simulator::Schedule(ns3::Seconds(period), &NodeSnapImpl, period, until);
}
static void NodeSnapStart(double period, double until) { ns3::Simulator::Schedule(ns3::Seconds(0), &NodeSnapImpl, period, until); }
static std::string MpDump() { return MPLOGS().str(); }
static std::vector<double> RepEst(uint32_t me) {          // per origin: ea, eb, ec (s), qbar (pkts), cbr   [own entry = live exact values]
  std::vector<double> v; for (uint32_t o = 0; o < REP()[me].size(); ++o) { auto& r = REP()[me][o];
    if (o == me) { v.push_back(EWS()[o][0]); v.push_back(EWS()[o][1]); v.push_back(EWS()[o][2]); v.push_back(QBAR()[o]); v.push_back(CBRV()[o]); }
    else { v.push_back(r.ea * 20e-6); v.push_back(r.eb * 20e-6); v.push_back(r.ec * 20e-6); v.push_back(r.qb / 4.0); v.push_back(r.cb / 255.0); } }
  return v;
}

static void SR_Reset() { MPON() = false; EST_ON() = false; MPS().clear(); LASTDONE().clear(); BUSYC().clear(); TXC().clear(); for (auto& a : AIRS()) a = 0; for (auto& a : ATTS()) a = 0; REP().clear(); RERRS().clear(); DEV().clear(); MAC().clear(); TXS().clear(); RXS() = 0; LOGS().str(""); for (auto& c : CNT()) c = 0; }
