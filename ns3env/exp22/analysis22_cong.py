"""docs/22 TEST6 analysis (congestion experiment, pre-declared in docs/22_design_predeclared.md section 6).  python3 analysis22_cong.py"""
import sys, os, json, csv, collections
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); RUNS = os.path.join(H, '..', '..', 'runs'); DOCS = os.path.join(H, '..', '..', 'docs')
rng = np.random.default_rng(26)
def ok(r): return bool(r.get('first_arrival') is not None and r['first_arrival'] - r['gen'] <= 2.0)
def pok(r): return bool(r.get('primary_arrival') is not None and r['primary_arrival'] - r['gen'] <= 2.0)
S = collections.defaultdict(dict)
for ln in open(os.path.join(RUNS, 'ns3_22_test6', 'results.jsonl')):
    d = json.loads(ln); s = d['summary']; R = d['rows']; n = len(R); st = s['strategy'].replace('@x', '')
    cl = ('macctl', 'primary', 'aodv', 'arp', 'copy', 'bg', 'report', 'other')
    air = sum(s.get('air_' + c, 0.0) for c in cl); tx = sum(s.get('tx_' + c, 0) for c in cl)
    fail = np.array([not pok(r) for r in R]); risk = np.array([bool(r['risk']) for r in R]); xt = np.array([bool(r.get('extra_trig', False)) for r in R])
    cp = np.array([bool(r['copy']) for r in R]); resc = np.array([bool(r['copy']) and (not pok(r)) and r.get('extra_arrival') is not None and r['extra_arrival'] - r['gen'] <= 2.0 for r in R])
    S[(s['scenario'], st)][s['seed']] = dict(ontime=np.mean([ok(r) for r in R]), p_ontime=np.mean([pok(r) for r in R]), copies=cp.mean(), air=air / n, tx=tx / n, extra=xt.mean(), rescued=resc.mean(),
        flag=(risk | xt).mean(), recall=((risk | xt) & fail).sum() / max(fail.sum(), 1), prec=((risk | xt) & fail).sum() / max((risk | xt).sum(), 1), fail=fail.mean(), bg=s['bg_packets'],
        unnecessary=((cp) & (~fail)).sum() / n)
def paired(a, b, B=10000, P=20000):
    ks = sorted(set(a) & set(b)); d = np.array([a[k] - b[k] for k in ks]); n = len(d); obs = d.mean()
    sg = rng.choice([-1, 1], size=(P, n)); p = (np.sum(np.abs((sg * d).mean(1)) >= abs(obs) - 1e-15) + 1) / (P + 1)
    bs = np.sort([d[rng.integers(0, n, n)].mean() for _ in range(B)]); return obs, bs[int(0.025 * B)], bs[int(0.975 * B)], p, n
def holm(ps):
    o = np.argsort(ps); m = len(ps); adj = np.zeros(m); run = 0
    for i, j in enumerate(o): run = max(run, (m - i) * ps[j]); adj[j] = min(1.0, run)
    return adj
ORDER = ['primary_only', 'lt22:th1:none', 'lt22:th1:CQ5', 'lt22:th1:CQ5x', 'lt22:th1:R3', 'always_copy', 'better_single']
M = []
for sc in ('zone8', 'base'):
    for st in ORDER:
        v = S.get((sc, st))
        if not v: continue
        f = lambda k: float(np.mean([x[k] for x in v.values()]))
        M.append([sc, st, len(v), round(f('ontime'), 4), round(f('p_ontime'), 4), round(f('copies'), 4), round(f('extra'), 4), round(f('rescued'), 4), round(f('flag'), 4), round(f('recall'), 3), round(f('prec'), 3), round(f('unnecessary'), 4), round(f('tx'), 3), round(f('air') * 1e3, 3), round(f('fail'), 4)])
hM = ['scenario', 'strategy', 'seeds', 'on_time', 'primary_path_on_time', 'copies_per_msg', 'extra_flag_rate', 'rescued_per_msg', 'flag_rate_total', 'flag_recall_of_primary_failures', 'flag_precision', 'copies_on_messages_whose_primary_was_fine_per_msg', 'phy_tx_per_msg', 'airtime_ms_per_msg', 'primary_fail_rate']
prim = [('zone8', 'lt22:th1:CQ5', 'lt22:th1:none'), ('zone8', 'lt22:th1:CQ5x', 'lt22:th1:none'), ('zone8', 'lt22:th1:CQ5', 'lt22:th1:R3')]
sec = [('zone8', 'lt22:th1:none', 'primary_only'), ('zone8', 'lt22:th1:CQ5', 'primary_only'), ('zone8', 'lt22:th1:CQ5x', 'primary_only'), ('zone8', 'lt22:th1:CQ5x', 'lt22:th1:CQ5'),
       ('zone8', 'lt22:th1:CQ5', 'always_copy'), ('zone8', 'lt22:th1:CQ5', 'better_single'), ('zone8', 'lt22:th1:none', 'always_copy'), ('zone8', 'lt22:th1:none', 'better_single'),
       ('base', 'lt22:th1:CQ5', 'lt22:th1:none'), ('base', 'lt22:th1:CQ5x', 'lt22:th1:none'), ('base', 'lt22:th1:none', 'primary_only')]
def contrasts(L):
    out = []
    for sc, a, b in L:
        if (sc, a) not in S or (sc, b) not in S: continue
        o, lo, hi, p, n = paired({k: v['ontime'] for k, v in S[(sc, a)].items()}, {k: v['ontime'] for k, v in S[(sc, b)].items()})
        ks = [k for k in S[(sc, a)] if k in S[(sc, b)]]
        out.append([sc, a, b, n, round(o, 4), round(lo, 4), round(hi, 4), round(p, 4), round(np.mean([S[(sc, a)][k]['copies'] - S[(sc, b)][k]['copies'] for k in ks]), 4), round(np.mean([S[(sc, a)][k]['p_ontime'] - S[(sc, b)][k]['p_ontime'] for k in ks]), 4)])
    return out
CP = contrasts(prim); adj = holm([r[7] for r in CP])
for r, a in zip(CP, adj): r += [round(a, 4), 'SUPPORTED' if (a < 0.05 and r[5] > 0 and r[4] > 0) else 'not demonstrated']
CS = contrasts(sec); hC = ['scenario', 'variant', 'reference', 'seeds', 'diff_on_time', 'ci_lo', 'ci_hi', 'p_perm', 'diff_copies_per_msg', 'diff_primary_path_on_time']
for f, h, R in (('22_test6_means.csv', hM, M), ('22_test6_primary_contrasts.csv', hC + ['holm_p', 'reading'], CP), ('22_test6_secondary_contrasts.csv', hC, CS)):
    with open(os.path.join(DOCS, f), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(h); w.writerows(R)
    print('\n' + f); print(','.join(h)); [print(','.join(map(str, r))) for r in R]
