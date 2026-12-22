"""Dump the stock ns-3 attribute defaults that define the environment (so the parameter register states what the simulator actually uses)."""
import json
from ns import ns
out = {}
for name in ["ns3::aodv::RoutingProtocol", "ns3::WifiMacQueue", "ns3::Txop", "ns3::WifiRemoteStationManager", "ns3::ArpCache", "ns3::GaussMarkovMobilityModel", "ns3::YansWifiPhy", "ns3::LogDistancePropagationLossModel", "ns3::WifiPhy", "ns3::ChannelAccessManager", "ns3::FrameExchangeManager", "ns3::WifiMac"]:
    try:
        tid = ns.TypeId.LookupByName(name); items = {}
        n = tid.GetAttributeN()
        for i in range(n):
            info = tid.GetAttribute(i)
            items[str(info.name)] = str(info.initialValue.SerializeToString(info.checker))
        out[name] = items
    except Exception as e:
        out[name] = f"ERR {e}"
json.dump(out, open("stock_defaults.json", "w"), indent=1)
for k, v in out.items():
    if isinstance(v, dict): print(k, {a: b for a, b in v.items() if a in ("HelloInterval","ActiveRouteTimeout","NetDiameter","NodeTraversalTime","RreqRetries","AllowedHelloLoss","MaxQueueLen","MaxQueueTime","NetTraversalTime","TtlStart","TtlIncrement","TtlThreshold","RreqRateLimit","MaxSize","MaxDelay","Exponent","ReferenceLoss","Alpha","RtsCtsThreshold","FragmentationThreshold","MaxSsrc","MaxSlrc","MaxRetries","AliveTimeout","WaitReplyTimeout","TxPowerStart","RxSensitivity","CcaEdThreshold","CcaSensitivity","Aifsn","MinCw","MaxCw","EnableHello","EnableBroadcast","LocalRepair","GratuitousReply","DestinationOnly","UnicastHello")})
    else: print(k, v)
