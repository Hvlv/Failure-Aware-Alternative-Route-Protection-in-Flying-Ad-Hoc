import fanet_ns3 as F, ns3strat as S
from ns import ns
for label,call in (("no table reads",False),("with table reads",True)):
    env=F.build(1); g=env['g']
    for t in range(6,60,2):
        ns.Simulator.Stop(ns.Seconds(t-ns.Simulator.Now().GetSeconds())); ns.Simulator.Run()
        if call: S.aodv_path(g,0,14,15)
    log,cnt=F.finish(env,60.0)
    print(label,"hello",cnt[5],"rreq",cnt[1],"rrep",cnt[2])
