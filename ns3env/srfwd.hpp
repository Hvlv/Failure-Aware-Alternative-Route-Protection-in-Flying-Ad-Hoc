// Source-routed raw-802.11 forwarder (EtherType 0x88B5). Uses the stock ns-3 MAC (queue, DCF, ACK, retries).
// Path is carried in the packet; each hop unicasts to the next MAC. No IP/AODV involvement.
#include "ns3/core-module.h"
#include "ns3/network-module.h"
#include "ns3/wifi-module.h"
#include <vector>
#include <sstream>
#include <cstring>
// NOTE: cppyy does not run static initializers of JIT-ed globals -> use function-local statics.
static std::vector<ns3::Ptr<ns3::NetDevice>>& DEV() { static std::vector<ns3::Ptr<ns3::NetDevice>> v; return v; }
static std::vector<ns3::Mac48Address>& MAC() { static std::vector<ns3::Mac48Address> v; return v; }
static std::ostringstream& LOGS() { static std::ostringstream s; return s; }
#define SR_ETH ((uint16_t)0x88B5)

static void SR_Tx(uint32_t me, uint8_t* buf, uint32_t size) {
  uint8_t nh = buf[5], idx = buf[6];
  uint32_t msg; std::memcpy(&msg, buf, 4);
  ns3::Ptr<ns3::Packet> p = ns3::Create<ns3::Packet>(buf, size);
  uint32_t nxt = buf[8 + idx + 1];
  LOGS() << "TX," << ns3::Simulator::Now().GetSeconds() << "," << me << "," << msg << "," << (int)buf[4] << "," << nxt << "\n";
  DEV()[me]->Send(p, MAC()[nxt], SR_ETH);
}
static void SR_Recv(ns3::Ptr<ns3::NetDevice> dev, ns3::Ptr<const ns3::Packet> pkt, uint16_t, const ns3::Address&, const ns3::Address&, ns3::NetDevice::PacketType) {
  uint32_t me = dev->GetNode()->GetId();
  uint32_t size = pkt->GetSize();
  std::vector<uint8_t> buf(size);
  pkt->CopyData(buf.data(), size);
  uint32_t msg; std::memcpy(&msg, buf.data(), 4);
  uint8_t nh = buf[5]; uint8_t idx = buf[6] + 1; buf[6] = idx;
  LOGS() << "RX," << ns3::Simulator::Now().GetSeconds() << "," << me << "," << msg << "," << (int)buf[4] << ",-1\n";
  if (idx == nh - 1) { LOGS() << "DELIVER," << ns3::Simulator::Now().GetSeconds() << "," << me << "," << msg << "," << (int)buf[4] << ",-1\n"; return; }
  SR_Tx(me, buf.data(), size);
}
static void SR_Init(ns3::NodeContainer nodes, ns3::NetDeviceContainer devs) {
  DEV().clear(); MAC().clear();
  for (uint32_t i = 0; i < nodes.GetN(); ++i) {
    DEV().push_back(devs.Get(i));
    MAC().push_back(ns3::Mac48Address::ConvertFrom(devs.Get(i)->GetAddress()));
    nodes.Get(i)->RegisterProtocolHandler(ns3::MakeCallback(&SR_Recv), SR_ETH, devs.Get(i), false);
  }
}
static void SR_SendImpl(uint32_t msg, uint32_t copy, std::vector<uint32_t> path, uint32_t size) {
  std::vector<uint8_t> buf(size, 0);
  std::memcpy(buf.data(), &msg, 4); buf[4] = copy; buf[5] = path.size(); buf[6] = 0;
  for (size_t i = 0; i < path.size() && i < 12; ++i) buf[8 + i] = path[i];
  double gen = ns3::Simulator::Now().GetSeconds(); std::memcpy(buf.data() + 20, &gen, 8);
  LOGS() << "GEN," << gen << "," << path[0] << "," << msg << "," << copy << ",-1\n";
  SR_Tx(path[0], buf.data(), size);
}
static void SR_Schedule(double t, uint32_t msg, uint32_t copy, std::vector<uint32_t> path, uint32_t size) {
  ns3::Simulator::Schedule(ns3::Seconds(t), &SR_SendImpl, msg, copy, path, size);
}
static std::string SR_Dump() { return LOGS().str(); }
static void SR_Reset() { DEV().clear(); MAC().clear(); LOGS().str(""); }
static uint32_t SR_NDev() { return DEV().size(); }
