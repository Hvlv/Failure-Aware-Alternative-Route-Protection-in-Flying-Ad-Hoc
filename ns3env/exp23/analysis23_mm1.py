"""docs/23 (B): is the M/M/1 queue model of Traj-Q-GPSR applicable to this network?  Offline test of its stated conditions on FIT5 (development seeds).
Unit = (node, 1-s window).  rho = lambda/mu with lambda = unicast data-class arrival rate to the MAC queue, mu = 1/mean service time of the window.
Traj-Q-GPSR eq: T_q = rho / (mu (1 - rho)); mu = B / L from the nominal bandwidth.  Conditions checked: rho < 1; service times exponential (CV = 1); arrivals Poisson (inter-arrival CV = 1)."""
import os, sys, numpy as np, collections
import diag23 as D
name = 'fit5b'; recs = collections.defaultdict(list)
for r in D.load_results(name):
    s = r['summary']
    if s['period'] != 2.0 or s['workload'] != 'mf24' or s['scenario'] not in ('base', 'zone8'): continue
    mp, ns, oth = D.read_mp(os.path.join(D.RUN, f'ns3_23_{name}', 'raw', f"{s['tag']}_s{s['seed']}_primary_only.mp.gz"))
    for x in oth['all']:
        if x['kind'] in (0, 1): recs[(s['scenario'], s['seed'], x['node'])].append(x)
W = 1.0; out = collections.defaultdict(list); cvs = collections.defaultdict(list); cva = collections.defaultdict(list)
for (sc, seed, node), L_ in recs.items():
    L_.sort(key=lambda z: z['tenq']); t = np.array([z['tenq'] for z in L_]); sv = np.array([z['tdone'] - z['thol'] for z in L_]); qw = np.array([z['thol'] - z['tenq'] for z in L_])
    for w0 in np.arange(5.0, 35.0, W):
        i = (t >= w0) & (t < w0 + W)
        if i.sum() < 5: continue
        lam = i.sum() / W; mu = 1.0 / sv[i].mean(); rho = lam / mu; tq_mm1 = rho / (mu * (1 - rho)) if rho < 1 else np.nan
        ia = np.diff(t[i]); out[sc].append((rho, tq_mm1, qw[i].mean(), sv[i].std() / sv[i].mean(), (ia.std() / ia.mean()) if len(ia) > 2 and ia.mean() > 0 else np.nan, lam, mu))
L = ['# docs/23 applicability of the M/M/1 queue model (Traj-Q-GPSR eq. for T_q) — offline test on FIT5 (development seeds), unit = (node, 1-s window with >= 5 unicast frames)', '',
     'mu measured = 1 / mean service time in the window; nominal mu = B/L: B = 2 Mb/s, L = (512 + 28) B -> 463 frames/s; measured idle-link mu = 1/2.81 ms = 356 frames/s.', '', '| scenario | windows | rho median | rho p95 | share rho >= 1 | service-time CV median (exponential: 1) | inter-arrival CV median (Poisson: 1) | actual mean queue wait, median (ms) | M/M/1 T_q median (ms), rho<1 only | MAE of M/M/1 T_q vs actual (ms) | bias (M/M/1 - actual) ms | under-est share |', '|' + '---|' * 12]
for sc, v in out.items():
    a = np.array(v, float); ok = ~np.isnan(a[:, 1]); e = a[ok, 1] - a[ok, 2]
    L.append(f"| {sc} | {len(a)} | {np.median(a[:,0]):.3f} | {np.percentile(a[:,0],95):.3f} | {np.mean(a[:,0]>=1):.3f} | {np.median(a[:,3]):.2f} | {np.nanmedian(a[:,4]):.2f} | {np.median(a[:,2])*1e3:.2f} | {np.median(a[ok,1])*1e3:.2f} | {np.abs(e).mean()*1e3:.2f} | {e.mean()*1e3:+.2f} | {np.mean(e<0):.3f} |")
open(os.path.join(D.H, '..', '..', 'docs', '23_mm1_applicability.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
