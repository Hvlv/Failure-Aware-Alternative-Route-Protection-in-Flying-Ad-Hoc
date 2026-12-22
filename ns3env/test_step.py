import numpy as np, fanet_ns3 as F
from ns import ns
env=F.build(1); g=env['g']
for t in (5.0,10.0,20.0):
    ns.Simulator.Stop(ns.Seconds(t-ns.Simulator.Now().GetSeconds())); ns.Simulator.Run()
    now=ns.Simulator.Now().GetSeconds()
    st=np.array(list(g.State())).reshape(-1,6)
    print("now",now,"pos0",st[0,:3].round(1),"vel0",st[0,3:].round(2),"speed0",np.linalg.norm(st[0,3:]).round(2),"q",[g.QLen(i) for i in range(3)])
print(str(g.AodvTable(0))[:400])
