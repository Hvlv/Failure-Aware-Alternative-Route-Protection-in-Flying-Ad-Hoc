import time, numpy as np, ns3strat as S
for sp in ('burst','uniform'):
  for r in (16,64,128,256):
    res=[]
    for seed in (1,2,3):
        t=time.time(); s,_=S.run_one(seed,'primary_only',r=r,spread=sp); res.append(s)
    f=lambda k: np.mean([x[k] for x in res])
    print(f"{sp:8s} r={r:3d}: fg timely2 {f('timely_2s'):.3f} | bg pkts {f('bg_packets'):.0f} | raw retry-drop {f('mac_drop_retry_raw'):.0f} ({f('mac_drop_retry_raw')/f('bg_packets'):.1%}) expired {f('mac_drop_expired_raw'):.0f} ({f('mac_drop_expired_raw')/f('bg_packets'):.1%}) enqueue-drop {f('mac_drop_enqueue_raw'):.0f} | ip retry {f('mac_drop_retry_ip'):.0f} | rreq {f('aodv_rreq'):.0f} wall {f('wall_s'):.1f}",flush=True)
