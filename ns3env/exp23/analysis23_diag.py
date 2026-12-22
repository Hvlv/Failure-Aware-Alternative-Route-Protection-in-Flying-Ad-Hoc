"""docs/23 FIT5 diagnosis (exploratory, develop pool).  Writes docs/23_fit5_diagnosis.md and docs/23_fit5_diagnosis.csv"""
import os, sys, gzip, collections, numpy as np
import diag23 as D
R_DEC = 300.0; GW = 14
def read_pos(logpath):
    pos = collections.defaultdict(list)
    for ln in gzip.open(logpath, 'rt'):
        if ln.startswith('POS'):
            f = ln.split(','); pos[int(f[2])].append((float(f[1]), float(f[3]), float(f[4]), float(f[5])))
    return {k: np.array(v) for k, v in pos.items()}
def xyz(P, n, t):
    a = P[n]; return np.array([np.interp(t, a[:, 0], a[:, j]) for j in (1, 2, 3)])
def mindist_hops(P, src, t, N=15):
    X = np.array([xyz(P, n, t) for n in range(N)]); d = np.linalg.norm(X[:, None] - X[None], axis=2) <= R_DEC
    seen = {src: 0}; fr = [src]
    while fr:
        nx = []
        for u in fr:
            for v in range(N):
                if d[u, v] and v not in seen: seen[v] = seen[u] + 1; nx.append(v)
        fr = nx
    return seen.get(GW, -1)
def build(name='fit5'):
    out = []
    for r in D.load_results(name):
        s = r['summary']; base = os.path.join(D.RUN, f'ns3_23_{name}', 'raw', f"{s['tag']}_s{s['seed']}_primary_only")
        rows, ns, oth = D.message_table_path(r, base + '.mp.gz')
        P = read_pos(base + '.log.gz')
        for x in rows:
            x.update(workload=s['workload'], scenario=s['scenario'], period=s['period'], hmin=mindist_hops(P, x['src'], x['gen']))
        out += rows
    return out
def q(a, p): return float(np.nanpercentile(a, p)) if len(a) else float('nan')
def main():
    T = build(); import csv
    keys = ['workload', 'scenario', 'period', 'seed', 'msg', 'gen', 'src', 'P', 'TP', 'LP', 'delivered', 'delay', 'timely', 'npred_hops', 'nhops', 'path', 'loop', 'pre', 'pre_src', 'qwait', 'service', 'ntx', 'match_first', 'match_path', 'drop_kind', 'hmin']
    with open(os.path.join(D.H, '..', '..', 'docs', '23_fit5_diagnosis.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, keys, extrasaction='ignore'); w.writeheader(); [w.writerow(x) for x in T]
    G = collections.defaultdict(list)
    for x in T: G[(x['workload'], x['scenario'], x['period'])].append(x)
    L = ['# docs/23 FIT5 diagnosis of the ORIGINAL delay predictor (exploratory; seeds 5171-5176; primary_only; 30 s mf workloads)', '',
         'Ground truth per message from read-only MAC instrumentation (exp23/fanet_ns3.hpp). Predictor = frozen `predicted_hop_delays` as logged in the rows (`TP`, `P`, `qHat`). Ground truth is used only as the label.', '']
    L += ['## 1. Outcomes and what the predictor said', '', '| scenario (workload, report period) | msgs | timely | late | lost | lost: no MAC attempt | lost: retry-limit | lost: queue-expiry | miss with TP<2 s | mean TP | max TP |', '|---|---|---|---|---|---|---|---|---|---|---|']
    for k in sorted(G):
        X = G[k]; n = len(X); tim = sum(x['timely'] for x in X); lt = sum(x['delivered'] and not x['timely'] for x in X); lo = [x for x in X if not x['delivered']]
        miss = [x for x in X if not x['timely']]; tp = np.array([x['TP'] for x in X])
        L.append(f"| {k[0]} {k[1]} p={k[2]:g} | {n} | {tim/n:.3f} | {lt/n:.3f} | {len(lo)/n:.3f} | {sum(x['drop_kind']==0 for x in lo)/n:.3f} | {sum(x['drop_kind']==1 for x in lo)/n:.3f} | {sum(x['drop_kind'] in (3,4) for x in lo)/n:.3f} | {np.mean([(x['TP']<2.0) or np.isnan(x['TP']) for x in miss]):.3f} | {np.nanmean(tp)*1e3:.1f} ms | {np.nanmax(tp)*1e3:.0f} ms |")
    L += ['', '("miss with TP<2 s" = share of deadline misses (late or lost) that the predictor called deadline-feasible or could not price (no route).)', '']
    L += ['## 2. Where the actual delay of DELIVERED messages comes from (mean per message, ms)', '', '| scenario | n delivered | actual delay mean | median | p95 | pre-MAC wait (AODV discovery / ARP / buffering) | queue wait (enqueue to HOL) | service (HOL to ACK) | predicted TP mean | bias (TP - actual) mean | MAE | share TP < actual |', '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for k in sorted(G):
        X = [x for x in G[k] if x['delivered'] and x['TP'] == x['TP']]
        if not X: continue
        a = np.array([x['delay'] for x in X]); tp = np.array([x['TP'] for x in X]); e = tp - a
        L.append(f"| {k[0]} {k[1]} p={k[2]:g} | {len(X)} | {a.mean()*1e3:.1f} | {np.median(a)*1e3:.1f} | {q(a,95)*1e3:.0f} | {np.mean([x['pre'] for x in X])*1e3:.1f} | {np.mean([x['qwait'] for x in X])*1e3:.1f} | {np.mean([x['service'] for x in X])*1e3:.1f} | {tp.mean()*1e3:.1f} | {e.mean()*1e3:.1f} | {np.abs(e).mean()*1e3:.1f} | {np.mean(tp<a):.3f} |")
    L += ['', '## 3. Pre-MAC wait (time between IP arrival at a node and MAC enqueue, summed along the path)', '', '| scenario | share msgs pre>50 ms | share pre>500 ms | median pre-MAC (ms) | first-hop (source) pre-MAC median (ms) | pre-MAC when src-dst connected at gen (median ms) | not connected |', '|---|---|---|---|---|---|---|']
    for k in sorted(G):
        X = [x for x in G[k] if x['delivered']]
        if not X: continue
        pre = np.array([x['pre'] for x in X]); c = [x['pre'] for x in X if x['hmin'] > 0]; nc = [x['pre'] for x in X if x['hmin'] < 0]
        L.append(f"| {k[0]} {k[1]} p={k[2]:g} | {np.mean(pre>0.05):.3f} | {np.mean(pre>0.5):.3f} | {np.median(pre)*1e3:.1f} | {np.nanmedian([x['pre_src'] for x in X])*1e3:.1f} | {np.median(c)*1e3 if c else float('nan'):.1f} | {np.median(nc)*1e3 if nc else float('nan'):.1f} (n={len(nc)}) |")
    L += ['', '## 4. Is the logged primary route P the path the packet really takes? (delivered messages)', '', '| scenario | first hop equal | full path equal | actual hops - predicted hops (mean) | share with loop | share path longer than predicted |', '|---|---|---|---|---|---|']
    for k in sorted(G):
        X = [x for x in G[k] if x['delivered'] and x['P']]
        if not X: continue
        L.append(f"| {k[0]} {k[1]} p={k[2]:g} | {np.mean([x['match_first'] for x in X]):.3f} | {np.mean([x['match_path'] for x in X]):.3f} | {np.mean([x['nhops']-x['npred_hops'] for x in X]):+.2f} | {np.mean([x['loop'] for x in X]):.3f} | {np.mean([x['nhops']>x['npred_hops'] for x in X]):.3f} |")
    L += ['', '## 5. Loss versus physical connectivity at generation time (unit-disc graph, R = 300 m, positions interpolated)', '', '| scenario | share connected at gen | P(timely | connected) | P(timely | not connected) | lost share | share of losses that were connected |', '|---|---|---|---|---|---|---|']
    for k in sorted(G):
        X = G[k]; c = [x for x in X if x['hmin'] > 0]; nc = [x for x in X if x['hmin'] <= 0]; lo = [x for x in X if not x['delivered']]
        L.append(f"| {k[0]} {k[1]} p={k[2]:g} | {len(c)/len(X):.3f} | {np.mean([x['timely'] for x in c]) if c else float('nan'):.3f} | {np.mean([x['timely'] for x in nc]) if nc else float('nan'):.3f} | {len(lo)/len(X):.3f} | {np.mean([x['hmin']>0 for x in lo]) if lo else float('nan'):.3f} |")
    open(os.path.join(D.H, '..', '..', 'docs', '23_fit5_diagnosis.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
if __name__ == '__main__': main()
