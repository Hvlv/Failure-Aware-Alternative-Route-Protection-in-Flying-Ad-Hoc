"""docs/23 model development on FIT5 (seeds 5171-5176, exploratory/calibration only).  Writes docs/23_fit5_model_dev.md and docs/23_cal23.json (calibrated parameters)"""
import os, sys, json, collections, numpy as np
import diag23 as D, pred23 as Pm
NAME = sys.argv[1] if len(sys.argv) > 1 else 'fit5b'
def build(name):
    msgs = []; summ = []
    for r in D.load_results(name):
        s = r['summary']; rows, ns, oth = D.message_table_path(r, os.path.join(D.RUN, f'ns3_23_{name}', 'raw', f"{s['tag']}_s{s['seed']}_primary_only.mp.gz"))
        for x in rows:
            x.update(workload=s['workload'], scenario=s['scenario'], period=s['period']); Pm.parse(x)
        # per-hop actual at each node of the message (queue wait + service)
        msgs += rows; summ.append(s)
    return msgs, summ
def sel_mac(X): return [m for m in X if m['delivered'] and m['pre'] < 0.05 and len(m['q']) > 0 and m['match_path'] and m['nhops'] == m['npred_hops']]
def hop_pairs(X, fn):
    """per-hop predicted vs actual (queue wait + service at the same node) for nodes that are both in P and in the actual path (first occurrence)"""
    P_, A_ = [], []
    for m in X:
        if not m['delivered'] or not m['P'] or len(m['q']) == 0: continue
        pn = [int(u) for u in m['P'].split('-')[:-1]]; act = {}
        for x in m['recs']:
            if x['kind'] == 0 and x['node'] not in act: act[x['node']] = (x['thol'] - x['tenq']) + (x['tdone'] - x['thol'])
        for i, u in enumerate(pn):
            if u in act: P_.append(fn(m, i)); A_.append(act[u])
    return P_, A_
def row(name, mt): return f"| {name} | {mt['n']} | {mt['MAE']*1e3:.2f} | {mt['RMSE']*1e3:.2f} | {mt['medAE']*1e3:.2f} | {mt['p95AE']*1e3:.2f} | {mt['bias']*1e3:+.2f} | {mt['underest']:.3f} |"
HDR = '| predictor | n | MAE ms | RMSE ms | median AE ms | p95 AE ms | bias ms | under-estimation freq |\n|---|---|---|---|---|---|---|---|'
def main():
    M, S = build(NAME); cal = {}
    L = [f'# docs/23 model development on FIT5 (seeds 5171-5176; exploratory; development pool)', '', 'All parameters in this file are tagged **[CAL-FIT5]** (fitted here) or **[LIT]** / **[IMPL]**. Nothing here is a confirmatory result.', '']
    main_sc = [m for m in M if m['period'] == 2.0]
    # ---- 0. emulation-free check: logged TP == original predictor on logged q
    ok = [m for m in main_sc if m['TP'] == m['TP'] and len(m['q'])]
    L += [f"Check: original predictor recomputed from the logged qHat equals the logged TP for {np.mean([abs(Pm.p_orig(m)-m['TP'])<1e-9 for m in ok]):.4f} of {len(ok)} messages.", '']
    # ---- 1. MAC-part (queue wait + service) accuracy, messages with no pre-MAC wait and matched path
    X = sel_mac(main_sc)
    act = [m['qwait'] + m['service'] for m in X]
    L += ['## 1. MAC part (queue wait + service, summed over hops): messages delivered on the predicted path with pre-MAC wait < 50 ms', '', HDR]
    L.append(row('M0 original (2.81 ms x (1+q))', Pm.metrics([Pm.p_orig(m) for m in X], act)))
    for b, bn in zip('ABC', ('0.1 all frames (EED as published)', '0.1 successful frames only', '0.3 successful frames only')): L.append(row(f'M1 EED (Q+1)E[T], EWMA beta={bn}', Pm.metrics([Pm.p_eed(m, b) for m in X], act)))
    for b in (bb0 := 'A'):
        for mode in ('bar', 'max', 'mix'): L.append(row(f'M2 beta=0.1, queue = {mode}(reported q, smoothed q)', Pm.metrics([Pm.p_eed_qbar(m, b, mode) for m in X], act)))
        L.append(row('ablation: sum E[T] only (no queue term)', Pm.metrics([Pm.p_svc_only(m, b) for m in X], act)))
    # kappa for CBR (1-D least squares on the MAC residual), beta 0.1
    best = {}
    for b in 'ABC': best[b] = float(np.mean([abs(Pm.p_eed(m, b) - a) for m, a in zip(X, act)]))
    bbest = min(best, key=best.get); cal['beta_best'] = bbest; cal['beta_value'] = dict(A='0.1 all', B='0.1 succ', C='0.3 succ')[bbest]
    ks = np.linspace(0, 4, 17); mae_k = [np.mean([abs(Pm.p_eed_cbr(m, k, bbest) - a) for m, a in zip(X, act)]) for k in ks]; kbest = float(ks[int(np.argmin(mae_k))]); cal['kappa_cbr'] = kbest
    L.append(row(f'M3 EED x (1 + kappa*CBR), kappa={kbest:.2f} [CAL-FIT5], beta {cal["beta_value"]}', Pm.metrics([Pm.p_eed_cbr(m, kbest, bbest) for m in X], act)))
    L += ['', f'Best estimator variant on FIT5 by MAC-part MAE: **{cal["beta_value"]}** [CAL-FIT5] (variants A/B/C MAE = ' + ' / '.join(f"{best[b]*1e3:.2f}" for b in 'ABC') + ' ms).', '']
    # ---- 2. per-hop
    L += ['## 2. Per-hop accuracy (queue wait + service at the same node, hops of delivered messages that are on both P and the actual path)', '', HDR]
    ph = lambda name, fn: (lambda pa: L.append(row(name, Pm.metrics(*pa))))(hop_pairs(main_sc, fn))
    ph('M0 original', lambda m, i: Pm.HOP0 * (1 + m['q'][i]))
    for b, bn in zip('ABC', ('0.1 all', '0.1 succ', '0.3 succ')): ph(f'M1 EED beta={bn}', lambda m, i, b=b: m['E'][b][i] * (1 + m['q'][i]))
    ph('M1 beta best, hop service only E[T]', lambda m, i: m['E'][bbest][i])
    # ---- 3. by congestion level (max true queue on the path at generation)
    L += ['', '## 3. MAC-part error by congestion level (largest TRUE queue length on the predicted route at generation; reported q may be stale)', '', '| congestion bin | n | M0 MAE ms | M0 bias ms | M1 MAE ms | M1 bias ms | M1 under-est |', '|---|---|---|---|---|---|---|']
    for lo, hi, nm in ((0, 0, 'q=0'), (1, 2, 'q 1-2'), (3, 6, 'q 3-6'), (7, 999, 'q>=7')):
        Y = [m for m in X if lo <= (m['qt'].max() if len(m['qt']) else 0) <= hi]
        if not Y: continue
        a = [m['qwait'] + m['service'] for m in Y]; m0 = Pm.metrics([Pm.p_orig(m) for m in Y], a); m1 = Pm.metrics([Pm.p_eed(m, bbest) for m in Y], a)
        L.append(f"| {nm} | {len(Y)} | {m0['MAE']*1e3:.2f} | {m0['bias']*1e3:+.2f} | {m1['MAE']*1e3:.2f} | {m1['bias']*1e3:+.2f} | {m1['underest']:.3f} |")
    # ---- 4. E: pre-MAC / loss class table
    tab = Pm.fit_table([m for m in main_sc if m['TP'] == m['TP']]); cal['E_table'] = {'|'.join(map(str, k)): v for k, v in tab.items() if k != '_glob'}; cal['E_glob'] = tab['_glob']
    L += ['', '## 4. AODV state classes (E): what the source can observe about route usability', '', '| class (own route state at gen, own-entry-down flag f_D, reported relay-down flag f_RL) | n | P(miss) | P(lost) | mean pre-MAC wait of delivered (ms) |', '|---|---|---|---|---|']
    for k, v in sorted(tab.items(), key=lambda kv: str(kv[0])):
        if k == '_glob': continue
        L.append(f"| {k} | {v['n']} | {v['pmiss']:.3f} | {v['plost']:.3f} | {v['pre']*1e3:.1f} |")
    L.append(f"| all | {len(main_sc)} | {tab['_glob']['pmiss']:.3f} | {tab['_glob']['plost']:.3f} | {tab['_glob']['pre']*1e3:.1f} |")
    # ---- 5. deadline-miss detection (in-sample FIT5; AUC)
    Z = [m for m in main_sc if m['TP'] == m['TP'] and len(m['q'])]; y = [not m['timely'] for m in Z]
    L += ['', '## 5. Deadline-miss detection on FIT5 (in-sample; late OR lost counts as a miss)', '', '| score | AUC | precision | recall | flagged share |', '|---|---|---|---|---|']
    for nm, sc, thr in (('M0 predicted delay > 2 s', [Pm.p_orig(m) for m in Z], DL := 2.0), (f'M1 predicted delay > 2 s', [Pm.p_eed(m, bbest) for m in Z], 2.0), ('E class table P(miss) >= 0.5', [Pm.lookup(tab, m)['pmiss'] for m in Z], 0.5)):
        r = Pm.prf(np.array(sc) >= thr, y); L.append(f"| {nm} | {Pm.auc(sc, y):.3f} | {r['precision']:.3f} | {r['recall']:.3f} | {r['flagged']:.3f} |")
    # ---- 6. total delay of delivered messages incl. pre-MAC
    Dl = [m for m in main_sc if m['delivered'] and len(m['q'])]; a = [m['delay'] for m in Dl]
    L += ['', '## 6. Total end-to-end delay of delivered messages (includes pre-MAC wait)', '', HDR, row('M0 original', Pm.metrics([Pm.p_orig(m) for m in Dl], a)), row(f'M1 beta {cal["beta_value"]}', Pm.metrics([Pm.p_eed(m, bbest) for m in Dl], a)),
          row('M1 + E class mean pre-MAC wait', Pm.metrics([Pm.p_eed(m, bbest) + Pm.lookup(tab, m)['pre'] for m in Dl], a))]
    # ---- 7. D: report period
    L += ['', '## 7. Report period (D): staleness of reported queue length and cost', '', '| scenario | period s | report airtime s/run | share of channel airtime used by reports | mean age of reported values at decision (s) | mean abs error of reported q vs true q (pkts) | M1 MAC-part MAE ms | M0 MAC-part MAE ms | n |', '|---|---|---|---|---|---|---|---|---|']
    for sc in ('base', 'zone8'):
        for per in (0.5, 1.0, 2.0):
            Y = [m for m in M if m['scenario'] == sc and m['workload'] == 'mf24' and m['period'] == per]; XX = sel_mac(Y)
            if not XX: continue
            ss = [s for s in S if s['scenario'] == sc and s['workload'] == 'mf24' and s['period'] == per]
            ar = np.mean([s['air_report'] for s in ss]); tot = np.mean([sum(s.get(k, 0) for k in ('air_primary', 'air_aodv', 'air_arp', 'air_report', 'air_macctl')) for s in ss])
            ages = np.mean([np.mean(m['age']) for m in Y if len(m['age'])]); qerr = np.mean([np.mean(np.abs(m['q'] - m['qt'])) for m in Y if len(m['qt']) == len(m['q']) and len(m['q'])])
            a = [m['qwait'] + m['service'] for m in XX]
            L.append(f"| {sc} | {per:g} | {ar:.2f} | {ar/tot:.3f} | {ages:.2f} | {qerr:.3f} | {Pm.metrics([Pm.p_eed(m, bbest) for m in XX], a)['MAE']*1e3:.2f} | {Pm.metrics([Pm.p_orig(m) for m in XX], a)['MAE']*1e3:.2f} | {len(XX)} |")
    open(os.path.join(D.H, '..', '..', 'docs', '23_fit5_model_dev.md'), 'w').write('\n'.join(L) + '\n')
    json.dump(cal, open(os.path.join(D.H, '..', '..', 'docs', '23_cal23.json'), 'w'), indent=1, default=float); print('\n'.join(L))
if __name__ == '__main__': main()
