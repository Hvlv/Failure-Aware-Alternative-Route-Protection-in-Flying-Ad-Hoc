"""docs/23 independent validation analysis (pre-declared in docs/23_design_predeclared.md).  usage: python analysis23_val.py <run-name> <out-stem>
Unit of replication = seed.  Paired sign-flip permutation test (20,000), paired bootstrap 95% CI (10,000), Holm within each declared family.
Only parameters from docs/23_cal23.json (fitted on FIT5) are used; nothing is fitted here."""
import os, sys, json, collections, numpy as np
import diag23 as D, pred23 as Pm, analysis23_fit as AF
NAME = sys.argv[1]; STEM = sys.argv[2]
CAL = json.load(open(os.path.join(D.H, '..', '..', 'docs', '23_cal23.json'))); LOGIT = CAL['logit']; PNONE = CAL['p_miss_none']
rng = np.random.default_rng(23)
def perm_p(d, n=20000):
    d = np.asarray(d, float); obs = abs(d.mean()); sg = rng.choice([-1, 1], size=(n, len(d))); return float(((np.abs((sg * d).mean(1)) >= obs - 1e-15).sum() + 1) / (n + 1))
def boot_ci(d, n=10000):
    d = np.asarray(d, float); b = rng.choice(d, size=(n, len(d))).mean(1); return float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))
def holm(ps):
    idx = np.argsort(ps); m = len(ps); out = [None] * m; run = 0.0
    for r, i in enumerate(idx): run = max(run, (m - r) * ps[i]); out[i] = min(1.0, run)
    return out
def mean_metric(msgs, pred, act, key):
    mt = Pm.metrics([pred(m) for m in msgs], act); return mt[key] if mt else np.nan
PRED = {'P0 original': Pm.p_orig, 'P1 EED all-frames EWMA (beta 0.1)': lambda m: Pm.p_eed(m, 'A'), 'P2 EWMA of successful frames (beta 0.1)': lambda m: Pm.p_eed(m, 'B'),
        'P3 P2 + smoothed queue (mix)': lambda m: Pm.p_eed_qbar(m, 'B', 'mix')}
def seeds_of(X): return sorted(set(m['seed'] for m in X))
def per_seed(X, fn):
    return {s: fn([m for m in X if m['seed'] == s]) for s in seeds_of(X)}
def paired(a, b):
    ss = sorted(set(a) & set(b)); d = np.array([a[s] - b[s] for s in ss if np.isfinite(a[s]) and np.isfinite(b[s])]); return d
def main():
    M, S = AF.build(NAME); L = [f'# docs/23 independent validation ({NAME})', '', 'Seeds: ' + ', '.join(map(str, seeds_of(M))) + '. Parameters from docs/23_cal23.json (FIT5). Unit = seed; paired sign-flip permutation (20,000), paired bootstrap CI (10,000), Holm within each declared family.', '']
    scen = [(w, s) for w in ('mf24', 'mf96') for s in ('base', 'hm', 'zone8', 'hl1', 'nohello')]; scen = [(w, s) for (w, s) in scen if any(m['workload'] == w and m['scenario'] == s and m['period'] == 2.0 for m in M)]
    G = {k: [m for m in M if (m['workload'], m['scenario']) == k and m['period'] == 2.0] for k in scen}
    # ---- scenario verification
    L += ['## 1. Scenario verification (does each scenario produce the intended behaviour?)', '', '| scenario | msgs | timely | lost | pre-MAC wait > 50 ms (share of delivered) | AODV RREQ / run | AODV RERR / run | share msgs with TRUE max queue on route >= 3 | mean delay of delivered (ms) |', '|---|---|---|---|---|---|---|---|---|']
    for k in scen:
        X = G[k]; ss = [s for s in S if (s['workload'], s['scenario']) == k and s['period'] == 2.0]; dl = [m for m in X if m['delivered']]
        L.append(f"| {k[0]} {k[1]} | {len(X)} | {np.mean([m['timely'] for m in X]):.3f} | {np.mean([not m['delivered'] for m in X]):.3f} | {np.mean([m['pre'] > 0.05 for m in dl]):.3f} | {np.mean([s['aodv_rreq'] for s in ss]):.0f} | {np.mean([s['aodv_rerr'] for s in ss]):.0f} | {np.mean([(m['qt'].max() if len(m['qt']) else 0) >= 3 for m in X]):.3f} | {np.mean([m['delay'] for m in dl])*1e3:.1f} |")
    # ---- family 1: MAC-part accuracy
    L += ['', '## 2. MAC part (queue wait + service) accuracy; messages delivered on the predicted path with pre-MAC wait < 50 ms', '', '(per-seed metric, mean over seeds; difference = predictor minus P0, negative MAE difference = better)', '', '| scenario | predictor | n msgs | MAE ms | bias ms | under-est freq | dMAE vs P0 ms [95% CI] | p (perm) | p Holm (MAE family) | d under-est vs P0 | p Holm (under-est family) |', '|---|---|---|---|---|---|---|---|---|---|---|']
    tests = []; rowsout = []
    for k in scen:
        X = AF.sel_mac(G[k]); act_of = lambda mm: [m['qwait'] + m['service'] for m in mm]
        base = {key: per_seed(X, lambda mm, key=key: mean_metric(mm, PRED['P0 original'], act_of(mm), key)) for key in ('MAE', 'bias', 'underest')}
        for nm, fn in PRED.items():
            cur = {key: per_seed(X, lambda mm, key=key: mean_metric(mm, fn, act_of(mm), key)) for key in ('MAE', 'bias', 'underest')}
            rec = dict(k=k, nm=nm, n=len(X), MAE=np.nanmean(list(cur['MAE'].values())), bias=np.nanmean(list(cur['bias'].values())), under=np.nanmean(list(cur['underest'].values())))
            if nm != 'P0 original':
                d = paired(cur['MAE'], base['MAE']); du = paired(cur['underest'], base['underest'])
                rec.update(d=float(d.mean()), ci=boot_ci(d), p=perm_p(d), du=float(du.mean()), pu=perm_p(du)); tests.append(rec)
            rowsout.append(rec)
    for fam, key in (('p', 'ph'), ('pu', 'phu')):
        hs = holm([t[fam] for t in tests]); [t.__setitem__(key, h) for t, h in zip(tests, hs)]
    for r in rowsout:
        if 'd' in r: L.append(f"| {r['k'][0]} {r['k'][1]} | {r['nm']} | {r['n']} | {r['MAE']*1e3:.2f} | {r['bias']*1e3:+.2f} | {r['under']:.3f} | {r['d']*1e3:+.2f} [{r['ci'][0]*1e3:+.2f}, {r['ci'][1]*1e3:+.2f}] | {r['p']:.4f} | {r['ph']:.4f} | {r['du']:+.3f} | {r['phu']:.4f} |")
        else: L.append(f"| {r['k'][0]} {r['k'][1]} | {r['nm']} | {r['n']} | {r['MAE']*1e3:.2f} | {r['bias']*1e3:+.2f} | {r['under']:.3f} | - | - | - | - | - |")
    # ---- congestion bins pooled over scenarios
    L += ['', '## 3. MAC-part error by congestion level (largest TRUE queue on the predicted route at generation), pooled over all scenarios, p = 2 s', '', '| bin | n | P0 MAE | P0 bias | P0 under | P2 MAE | P2 bias | P2 under |', '|---|---|---|---|---|---|---|---|']
    Xall = AF.sel_mac([m for k in scen for m in G[k]])
    for lo, hi, nm in ((0, 0, 'q=0'), (1, 2, 'q 1-2'), (3, 6, 'q 3-6'), (7, 999, 'q>=7')):
        Y = [m for m in Xall if lo <= (m['qt'].max() if len(m['qt']) else 0) <= hi]
        if not Y: continue
        a = [m['qwait'] + m['service'] for m in Y]; m0 = Pm.metrics([Pm.p_orig(m) for m in Y], a); m2 = Pm.metrics([Pm.p_eed(m, 'B') for m in Y], a)
        L.append(f"| {nm} | {len(Y)} | {m0['MAE']*1e3:.2f} | {m0['bias']*1e3:+.2f} | {m0['underest']:.3f} | {m2['MAE']*1e3:.2f} | {m2['bias']*1e3:+.2f} | {m2['underest']:.3f} |")
    # ---- family 2: deadline-miss detection
    L += ['', '## 4. Deadline-miss detection (miss = late OR lost); routed messages only (the source had a route estimate)', '', '(AUC per seed; difference = logistic P(miss) minus P0-predicted-delay score; Holm over scenarios)', '', '| scenario | n routed | miss rate | AUC P0 delay | AUC P2 delay | AUC logistic | dAUC (logit - P0) [95% CI] | p Holm | unrouted msgs: share / miss rate |', '|---|---|---|---|---|---|---|---|---|']
    tt = []; rr = []
    for k in scen:
        X = [m for m in G[k] if m['Psrc'] != 'none' and len(m['q'])]; un = [m for m in G[k] if m['Psrc'] == 'none']
        lg = lambda mm: Pm.predict_logit(LOGIT, np.array([Pm.feats(m) for m in mm]))
        def auc_of(mm, sc): return Pm.auc(sc(mm), [not m['timely'] for m in mm])
        a0 = per_seed(X, lambda mm: auc_of(mm, lambda z: [Pm.p_orig(m) for m in z])); a2 = per_seed(X, lambda mm: auc_of(mm, lambda z: [Pm.p_eed(m, 'B') for m in z])); a5 = per_seed(X, lambda mm: auc_of(mm, lg))
        d = paired(a5, a0); rec = dict(k=k, n=len(X), miss=np.mean([not m['timely'] for m in X]), a0=np.nanmean(list(a0.values())), a2=np.nanmean(list(a2.values())), a5=np.nanmean(list(a5.values())), d=float(d.mean()) if len(d) else np.nan, ci=boot_ci(d) if len(d) > 1 else (np.nan, np.nan), p=perm_p(d) if len(d) > 1 else 1.0, un=len(un) / len(G[k]), unmiss=np.mean([not m['timely'] for m in un]) if un else np.nan)
        tt.append(rec)
    hs = holm([t['p'] for t in tt])
    for t, h in zip(tt, hs): L.append(f"| {t['k'][0]} {t['k'][1]} | {t['n']} | {t['miss']:.3f} | {t['a0']:.3f} | {t['a2']:.3f} | {t['a5']:.3f} | {t['d']:+.3f} [{t['ci'][0]:+.3f}, {t['ci'][1]:+.3f}] | {h:.4f} | {t['un']:.3f} / {t['unmiss']:.3f} |")
    # operating points, pooled
    L += ['', '## 5. Operating points (pooled over all scenarios, routed messages)', '', '| rule | flagged share | precision | recall |', '|---|---|---|---|']
    Z = [m for k in scen for m in G[k] if m['Psrc'] != 'none' and len(m['q'])]; y = np.array([not m['timely'] for m in Z]); lg = Pm.predict_logit(LOGIT, np.array([Pm.feats(m) for m in Z]))
    s0 = np.array([Pm.p_orig(m) for m in Z]); s2 = np.array([Pm.p_eed(m, 'B') for m in Z])
    def top(sc, f): thr = np.quantile(sc, 1 - f); return sc >= thr
    for nm, flag in (('P0 predicted delay > 2 s (deadline rule)', s0 > 2.0), ('P2 predicted delay > 2 s (deadline rule)', s2 > 2.0), ('logistic P(miss) >= 0.5', lg >= 0.5), ('top 20% by P0 delay', top(s0, 0.2)), ('top 20% by P2 delay', top(s2, 0.2)), ('top 20% by logistic', top(lg, 0.2))):
        r = Pm.prf(flag, y); L.append(f"| {nm} | {r['flagged']:.3f} | {r['precision']:.3f} | {r['recall']:.3f} |")
    # ---- dropped / lost messages
    L += ['', '## 6. Lost messages (dropped packets are not ignored)', '', '| scenario | lost share | lost and P0 predicted feasible (< 2 s) among lost | lost: never left the source (no MAC frame) | lost after >= 1 acknowledged hop | lost by MAC retry-limit/expiry |', '|---|---|---|---|---|---|']
    for k in scen:
        lo = [m for m in G[k] if not m['delivered']]
        if not lo: continue
        L.append(f"| {k[0]} {k[1]} | {len(lo)/len(G[k]):.3f} | {np.mean([(m['TP'] < 2.0) or np.isnan(m['TP']) for m in lo]):.3f} | {np.mean([m['nhops']==0 and m['drop_kind']==0 for m in lo]):.3f} | {np.mean([m['nhops']>=1 for m in lo]):.3f} | {np.mean([m['drop_kind'] in (1,3,4) for m in lo]):.3f} |")
    # ---- total delay of delivered (descriptive)
    L += ['', '## 7. Total delay of delivered messages (descriptive; includes pre-MAC wait)', '', AF.HDR]
    Dl = [m for k in scen for m in G[k] if m['delivered'] and len(m['q'])]; a = [m['delay'] for m in Dl]
    L.append(AF.row('P0 original', Pm.metrics([Pm.p_orig(m) for m in Dl], a))); L.append(AF.row('P2', Pm.metrics([Pm.p_eed(m, 'B') for m in Dl], a)))
    # ---- D: report period
    L += ['', '## 8. Report period (D): accuracy and cost, mf24, primary_only', '', '| scenario | period s | report share of channel airtime | primary timely share | mean report age (s) | P2 MAC-part MAE ms | P0 MAC-part MAE ms | dMAE P2(period) - P2(2 s) ms [95% CI] | p Holm |', '|---|---|---|---|---|---|---|---|---|']
    tests = []; rows_ = []
    for sc in ('base', 'zone8'):
        ref = {}
        for per in (2.0, 1.0, 0.5):
            Y = [m for m in M if m['scenario'] == sc and m['workload'] == 'mf24' and m['period'] == per]
            if not Y: continue
            XX = AF.sel_mac(Y); act_of = lambda mm: [m['qwait'] + m['service'] for m in mm]
            p2 = per_seed(XX, lambda mm: mean_metric(mm, PRED['P2 EWMA of successful frames (beta 0.1)'], act_of(mm), 'MAE')); p0 = per_seed(XX, lambda mm: mean_metric(mm, Pm.p_orig, act_of(mm), 'MAE'))
            ss = [s for s in S if s['scenario'] == sc and s['workload'] == 'mf24' and s['period'] == per]
            tot = np.mean([sum(s.get(c, 0) for c in ('air_primary', 'air_aodv', 'air_arp', 'air_report', 'air_macctl')) for s in ss]); ar = np.mean([s['air_report'] for s in ss])
            rec = dict(sc=sc, per=per, share=ar / tot, tim=np.mean([m['timely'] for m in Y]), age=np.mean([np.mean(m['age']) for m in Y if len(m['age'])]), p2=np.nanmean(list(p2.values())), p0=np.nanmean(list(p0.values())), p2s=p2)
            if per == 2.0: ref = p2
            else: d = paired(p2, ref); rec.update(d=float(d.mean()), ci=boot_ci(d), p=perm_p(d)); tests.append(rec)
            rows_.append(rec)
    hs = holm([t['p'] for t in tests]); [t.__setitem__('ph', h) for t, h in zip(tests, hs)]
    for r in sorted(rows_, key=lambda r: (r['sc'], -r['per'])):
        ext = f"{r['d']*1e3:+.2f} [{r['ci'][0]*1e3:+.2f}, {r['ci'][1]*1e3:+.2f}] | {r['ph']:.4f}" if 'd' in r else '- | -'
        L.append(f"| {r['sc']} | {r['per']:g} | {r['share']:.3f} | {r['tim']:.3f} | {r['age']:.2f} | {r['p2']*1e3:.2f} | {r['p0']*1e3:.2f} | {ext} |")
    open(os.path.join(D.H, '..', '..', 'docs', STEM + '.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
if __name__ == '__main__': main()
