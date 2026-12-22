"""docs/22 TEST4 analysis (pre-declared in docs/22_design_predeclared.md).  python3 analysis22_test.py [runname]"""
import sys, os, json, csv, collections
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); RUNS = os.path.join(H, '..', '..', 'runs'); DOCS = os.path.join(H, '..', '..', 'docs')
name = sys.argv[1] if len(sys.argv) > 1 else 'test4'
rng = np.random.default_rng(22)
def ok(r): return bool(r.get('first_arrival') is not None and r['first_arrival'] - r['gen'] <= 2.0)
def pok(r): return bool(r.get('primary_arrival') is not None and r['primary_arrival'] - r['gen'] <= 2.0)
S = collections.defaultdict(dict)       # (wl, strategy) -> seed -> dict(metrics)
for ln in open(os.path.join(RUNS, f'ns3_22_{name}', 'results.jsonl')):
    d = json.loads(ln); s = d['summary']; R = d['rows']; n = len(R)
    st = s['strategy']; st = st.replace('@x', '')
    air = sum(s.get('air_' + c, 0.0) for c in ('macctl', 'primary', 'aodv', 'arp', 'copy', 'bg', 'report', 'other')); tx = sum(s.get('tx_' + c, 0) for c in ('macctl', 'primary', 'aodv', 'arp', 'copy', 'bg', 'report', 'other'))
    risk = np.array([bool(r['risk']) for r in R]); fail = np.array([not pok(r) for r in R])
    S[(s['workload'], st)][s['seed']] = dict(ontime=np.mean([ok(r) for r in R]), p_ontime=np.mean([pok(r) for r in R]), copies=s['copies'] / n, air=air / n, tx=tx / n,
        extra=np.mean([bool(r.get('extra_trig', False)) for r in R]), rescued=np.mean([bool(r['copy']) and not pok(r) and r.get('extra_arrival') is not None and r['extra_arrival'] - r['gen'] <= 2.0 for r in R]))
def paired(a, b, B=10000, P=20000):
    ks = sorted(set(a) & set(b)); d = np.array([a[k] - b[k] for k in ks]); n = len(d)
    obs = d.mean(); sg = rng.choice([-1, 1], size=(P, n)); perm = np.abs((sg * d).mean(1)); p = (np.sum(perm >= abs(obs) - 1e-15) + 1) / (P + 1)
    bs = np.sort([d[rng.integers(0, n, n)].mean() for _ in range(B)]); return obs, bs[int(0.025 * B)], bs[int(0.975 * B)], p, n
def holm(ps):
    o = np.argsort(ps); m = len(ps); adj = np.zeros(m); run = 0
    for i, j in enumerate(o): run = max(run, (m - i) * ps[j]); adj[j] = min(1.0, run)
    return adj
W = sorted({k[0] for k in S}); M = []
for wl in W:
    for st in ['primary_only', 'lt22:th1:none', 'lt22:th1:RL', 'lt22:th1:DRL', 'lt22:th1:R1', 'lt22:th1:R2', 'always_copy', 'better_single']:
        v = S.get((wl, st))
        if not v: continue
        f = lambda k: float(np.mean([x[k] for x in v.values()]))
        M.append([wl, st, len(v), round(f('ontime'), 4), round(f('p_ontime'), 4), round(f('copies'), 4), round(f('extra'), 4), round(f('rescued'), 4), round(f('tx'), 3), round(f('air') * 1e3, 3)])
hM = ['workload', 'strategy', 'seeds', 'on_time', 'primary_path_on_time', 'copies_per_msg', 'extra_flag_rate', 'rescued_per_msg', 'phy_tx_per_msg', 'airtime_ms_per_msg']
prim = [('lt22:th1:RL', 'lt22:th1:none'), ('lt22:th1:RL', 'lt22:th1:R1')] if name == 'test5' else [('lt22:th1:RL', 'lt22:th1:none'), ('lt22:th1:DRL', 'lt22:th1:none'), ('lt22:th1:RL', 'lt22:th1:R1'), ('lt22:th1:DRL', 'lt22:th1:R2')]
sec = [('lt22:th1:none', 'primary_only'), ('lt22:th1:RL', 'primary_only'), ('lt22:th1:DRL', 'primary_only'), ('lt22:th1:RL', 'always_copy'), ('lt22:th1:DRL', 'always_copy'),
       ('lt22:th1:RL', 'better_single'), ('lt22:th1:DRL', 'better_single'), ('lt22:th1:none', 'always_copy'), ('lt22:th1:none', 'better_single')]
def contrasts(pairs):
    out = []
    for wl in W:
        for a, b in pairs:
            if (wl, a) not in S or (wl, b) not in S: continue
            o, lo, hi, p, n = paired({k: v['ontime'] for k, v in S[(wl, a)].items()}, {k: v['ontime'] for k, v in S[(wl, b)].items()})
            dc = np.mean([S[(wl, a)][k]['copies'] - S[(wl, b)][k]['copies'] for k in S[(wl, a)] if k in S[(wl, b)]])
            dpp = np.mean([S[(wl, a)][k]['p_ontime'] - S[(wl, b)][k]['p_ontime'] for k in S[(wl, a)] if k in S[(wl, b)]])
            out.append([wl, a, b, n, round(o, 4), round(lo, 4), round(hi, 4), round(p, 4), round(dc, 4), round(dpp, 4)])
    return out
CP = contrasts(prim); adj = holm([r[7] for r in CP])
for r, a in zip(CP, adj): r.append(round(a, 4)); r.append('SUPPORTED' if (a < 0.05 and r[5] > 0 and r[4] > 0) else 'not demonstrated')
CS = contrasts(sec)
hC = ['workload', 'variant', 'reference', 'seeds', 'diff_on_time', 'ci_lo', 'ci_hi', 'p_perm', 'diff_copies_per_msg', 'diff_primary_path_on_time']
for f, h, R in (('22_test4_means.csv', hM, M), ('22_test4_primary_contrasts.csv', hC + ['holm_p', 'reading'], CP), ('22_test4_secondary_contrasts.csv', hC, CS)):
    with open(os.path.join(DOCS, f.replace('test4', name)), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(h); w.writerows(R)
    print('\n' + f); print(','.join(h)); [print(','.join(map(str, r))) for r in R]
