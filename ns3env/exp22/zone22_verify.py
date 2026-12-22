"""docs/22: verify that the zone scenario creates congestion IN the intended part of the network.
Runs (trace on) primary_only on the single-stream workload with r background packets per message, mode 'zone' vs 'flows' (random pairs), and reports where MAC congestion drops (queue expiry / full queue) occur.
 python3 zone22_verify.py <seeds> <r>"""
import sys, os, json, gzip, collections
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, '..'))
import strat22 as S, causes as C
seeds = [int(x) for x in sys.argv[1].split(',')]; r = int(sys.argv[2])
if len(sys.argv) > 3: S.ZONE.update(center=tuple(float(x) for x in sys.argv[3].split(',')), radius=float(sys.argv[4]))
MODES = sys.argv[5].split(',') if len(sys.argv) > 5 else ['zone', 'flows']
ctr = np.array(S.ZONE['center']); RAD = 300.0
out = collections.defaultdict(list)
for mode in MODES:
    for sd in seeds:
        d = os.path.join(H, '..', '..', 'runs', 'ns3_22_zone'); os.makedirs(d, exist_ok=True)
        summ, rows = S.run_one(sd, 'primary_only', r=r, bg_mode=mode, trace=True, logdir=d, tag=f'zone_{mode}_r{r}_{int(S.ZONE["radius"])}', air=True)
        lg = os.path.join(d, f'zone_{mode}_r{r}_{int(S.ZONE["radius"])}_s{sd}_primary_only.log.gz')
        P = {}; drops = []
        pos = collections.defaultdict(list)
        for ln in gzip.open(lg, 'rt'):
            f = ln.split(',')
            if f[0] == 'POS': pos[int(f[2])].append((float(f[1]), float(f[3]), float(f[4]), float(f[5])))
            elif f[0] == 'MACDROP': drops.append((float(f[1]), int(f[2]), int(f[5])))
        P = {k: np.array(v) for k, v in pos.items()}
        cong = [(t, n) for t, n, rs in drops if rs in (0, 1)]
        near = [np.linalg.norm(C.where(P, n, t) - ctr) <= RAD for t, n in cong]
        # share of node-time inside the radius (what a uniform spread would give)
        ts = np.arange(6.0, 60.0, 0.5); share = np.mean([np.linalg.norm(C.where(P, n, t) - ctr) <= RAD for t in ts for n in range(15)])
        fg_ok = np.mean([x['timely_2s'] for x in rows])
        out[mode].append((len(cong), float(np.mean(near)) if near else float('nan'), share, fg_ok, summ['mac_drop_expired_raw'] + summ['mac_drop_expired_ip'], nbg_ := summ['bg_packets']))
        print(mode, sd, 'congestion_drops', len(cong), 'share_near_zone %.3f' % (np.mean(near) if near else float('nan')), 'node-time share within 300 m of zone centre %.3f' % share, 'fg on-time %.3f' % fg_ok, 'bg packets', summ['bg_packets'], flush=True)
for mode, v in out.items():
    a = np.array(v, float); print(mode, 'mean drops %.1f, share of drops within 300 m of zone %.3f vs %.3f expected if uniform, fg on-time %.3f' % (a[:, 0].mean(), np.nanmean(a[:, 1]), a[:, 2].mean(), a[:, 3].mean()))
