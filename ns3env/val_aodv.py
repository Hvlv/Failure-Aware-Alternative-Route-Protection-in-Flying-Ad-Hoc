"""V4: stock-AODV foreground traffic in the 15-UAV Gauss-Markov scenario, calibration seeds only.  Independent of our method."""
import sys, json, time, numpy as np
import fanet_ns3 as F
from ns import ns
import os
RTS = os.environ.get('VAL_RTS','0')=='1'; OUT = os.environ.get('VAL_OUT','val_aodv.json')
seeds = [int(s) for s in sys.argv[1:]] or list(range(1, 11))
assert all(1 <= s <= 10 or s >= 9001 for s in seeds), "final-evaluation seeds 1001-1030 are not allowed here"
T = 130.0; out = []
for seed in seeds:
    t0 = time.time(); env = F.build(seed, rtsCts=RTS); g = env['g']; P = env['P']
    msgs = F.messages(seed, P['N'], 120.0, 2.0)
    for m in msgs: g.IP_Schedule(m['gen'] + 5.0, m['id'], m['src'], P['pktSize'])   # +5 s: lets Hello discovery settle (stock AODV starts routes from first data packet)
    g.PosLog(0.5, T)
    log, cnt = F.finish(env, T); ev = F.parse(log)
    gen = {int(r[2]): float(r[0]) for r in ev['GEN']}
    dl = {int(r[2]): float(r[0]) for r in ev.get('IPDELIVER', [])}
    delays = np.array([dl[k] - gen[k] for k in dl])
    # oracle reachability at generation time from logged positions (range 300 m, same range as the PHY calibration)
    pos = {}
    for r in ev['POS']: pos.setdefault(round(float(r[0]), 1), {})[int(r[1])] = np.array(r[2:5], float)
    def reach(t, s, d, R=300.0):
        p = pos[min(pos, key=lambda x: abs(x - t))]; seen = {s}; fr = [s]
        while fr:
            u = fr.pop()
            for v in p:
                if v not in seen and np.linalg.norm(p[u] - p[v]) <= R: seen.add(v); fr.append(v)
        return d in seen
    drops = {}
    for r in ev.get('MACDROP', []):
        if int(r[2]) >= 0 and int(r[4]) == 2: drops[int(r[2])] = drops.get(int(r[2]), 0) + 1
    reach_ok = {m['id']: reach(m['gen'] + 5.0, m['src'], m['dst']) for m in msgs}
    nm = len(msgs); nr = sum(reach_ok.values())
    rec = dict(seed=seed, wall_s=round(time.time() - t0, 1), msgs=nm, delivered=len(dl), pdr=len(dl) / nm,
               oracle_reachable=nr, delivered_given_reachable=sum(1 for k in dl if reach_ok[k]) / max(nr, 1),
               on_time_2s=float(np.mean([(dl.get(m['id'], 1e9) - gen[m['id']]) <= 2.0 for m in msgs])),
               delay_mean_s=float(delays.mean()) if len(delays) else None, delay_p95_s=float(np.percentile(delays, 95)) if len(delays) else None,
               aodv_rreq=cnt[1], aodv_rrep=cnt[2], aodv_rerr=cnt[3], aodv_hello=cnt[5], aodv_bytes_total=int(sum(cnt[9:16])),
               macdrop_retry_limit_ip=cnt[28 + 2], lost_msgs_with_retry_drop=sum(1 for m in msgs if m['id'] not in dl and m['id'] in drops), lost_msgs=sum(1 for m in msgs if m['id'] not in dl), macdrop_all=cnt[16:20])
    out.append(rec); print(json.dumps(rec), flush=True)
json.dump(out, open(OUT, 'w'), indent=1)
