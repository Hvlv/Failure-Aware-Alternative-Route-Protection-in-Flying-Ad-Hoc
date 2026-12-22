from ns import ns
for name in ["ns3::WifiMac","ns3::Txop","ns3::QosTxop","ns3::FrameExchangeManager","ns3::WifiMacQueue","ns3::WifiNetDevice","ns3::aodv::RoutingProtocol","ns3::Ipv4L3Protocol","ns3::GaussMarkovMobilityModel"]:
    try:
        t=ns.TypeId.LookupByName(name)
        print(name,"traces:",[str(t.GetTraceSource(i).name) for i in range(t.GetTraceSourceCount())])
        print("   attrs:",[str(t.GetAttribute(i).name) for i in range(t.GetAttributeCount())])
    except Exception as e: print(name,"ERR",e)
