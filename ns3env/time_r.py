import time, ns3strat as S
for r,sp in ((8,'burst'),(32,'burst'),(64,'burst'),(64,'uniform')):
    for st in ('primary_only','lifetime_rule'):
        t=time.time(); s,_=S.run_one(1,st,r=r,spread=sp)
        print(f"r={r} {sp} {st}: timely2 {s['timely_2s']:.3f} any {s['delivered_any']:.3f} bg {s['bg_packets']} retry-drop raw {s['mac_drop_retry_raw']} ip {s['mac_drop_retry_ip']} expired raw {s['mac_drop_expired_raw']} ip {s['mac_drop_expired_ip']} rreq {s['aodv_rreq']} wall {time.time()-t:.1f}s",flush=True)
