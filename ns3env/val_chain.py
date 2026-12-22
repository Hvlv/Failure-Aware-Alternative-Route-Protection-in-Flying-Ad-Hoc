"""V5: static 4-node chain (3 hops, 250 m spacing): first-packet delay (AODV discovery) and steady-state per-hop delay vs analytic 802.11b DCF."""
import json, numpy as np, fanet_ns3 as F
rows=[]
for seed in (1,2,3,4,5):
    env=F.build(seed,N=4,positions=[(0,0,50),(250,0,50),(500,0,50),(750,0,50)]); g=env['g']
    for k in range(20): g.IP_Schedule(5.0+k*1.0, k+1, 0, 512)      # 1 pkt/s, source 0 -> node 3
    log,cnt=F.finish(env,30.0); ev=F.parse(log)
    gen={int(r[2]):float(r[0]) for r in ev['GEN']}; dl={int(r[2]):float(r[0]) for r in ev['IPDELIVER']}
    d=[(dl[k]-gen[k])*1e3 for k in sorted(dl)]
    rows.append(dict(seed=seed,delivered=len(d),first_ms=d[0],steady_mean_ms=float(np.mean(d[1:])),steady_min_ms=min(d[1:]),steady_max_ms=max(d[1:]),rreq=cnt[1],rrep=cnt[2],hello=cnt[5]))
    print(rows[-1],flush=True)
# analytic: per hop = DIFS 50 + mean backoff 15.5*20 + PLCP 192 + (512+8+20+8+28)B*8/2Mbps + SIFS 10 + ACK(192+14*8) us ; first transmission of an idle source has no backoff (DIFS only) in DCF when medium idle
fr=(192+ (512+28+8+28)*8/2.0)            # us airtime of data frame (576 B)
ack=192+14*8/1.0
hop_min=50+fr+10+ack; hop_avg=hop_min+15.5*20
print("analytic per-hop us: min (no backoff) %.0f, with mean backoff %.0f -> 3 hops %.2f..%.2f ms"%(hop_min,hop_avg,3*hop_min/1e3,3*hop_avg/1e3))
json.dump(rows,open('val_chain.json','w'),indent=1)
