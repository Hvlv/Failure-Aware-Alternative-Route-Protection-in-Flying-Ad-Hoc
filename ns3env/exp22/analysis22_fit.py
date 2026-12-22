"""docs/22 FIT4 analysis (seeds 5101-5110, exploratory): how informative are the routing-state features about primary failure, and about messages the original LT risk trigger misses?
 python3 analysis22_fit.py <runname> [scenario]"""
import sys, os, json, csv, collections
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); RUNS = os.path.join(H, '..', '..', 'runs'); DOCS = os.path.join(H, '..', '..', 'docs')
name = sys.argv[1] if len(sys.argv) > 1 else 'fit4'; scn_f = sys.argv[2] if len(sys.argv) > 2 else None
def ok(r, key): return bool(r.get(key) is not None and r[key] - r['gen'] <= 2.0)
runs = collections.defaultdict(dict)
for ln in open(os.path.join(RUNS, f'ns3_22_{name}', 'results.jsonl')):
    d = json.loads(ln); s = d['summary']
    if scn_f and s['scenario'] != scn_f: continue
    for r in d['rows']: runs[(s['workload'], s['scenario'], s['seed'], r['msg'])][s['strategy']] = r
FE = ['f_D', 'f_RL', 'f_RLo', 'f_O']
T1 = []; T2 = []
for wl in sorted({k[0] for k in runs}):
    for sc in sorted({k[1] for k in runs}):
        K = [k for k in runs if k[0] == wl and k[1] == sc and 'primary_only' in runs[k] and 'f_D' in runs[k]['primary_only']]
        if not K: continue
        po = [runs[k]['primary_only'] for k in K]; fail = np.array([not ok(r, 'primary_arrival') for r in po]); lt = np.array([bool(r['risk']) for r in po])
        n = len(K); row_base = [wl, sc, n, round(fail.mean(), 3), round(lt.mean(), 3), round((fail & lt).sum() / max(fail.sum(), 1), 3), round((fail & lt).sum() / max(lt.sum(), 1), 3)]
        T1.append(row_base + ['LT_risk', '', '', ''])
        for f in FE + ['DRL']:
            fl = np.array([bool(r['f_D'] or r['f_RL']) if f == 'DRL' else bool(r[f]) for r in po])
            rec = (fail & fl).sum() / max(fail.sum(), 1); prec = (fail & fl).sum() / max(fl.sum(), 1)
            un = ~lt & fl      # flagged by the feature but NOT by the original LT trigger (the extra messages)
            ac = [runs[k].get('lt22:th1:all') for k in K]
            resc = [(a is not None and a['copy'] and ok(a, 'extra_arrival') and not ok(a, 'primary_arrival')) for a in ac]
            hascopy = [(a is not None and a['copy']) for a in ac]
            T2.append([wl, sc, f, n, round(fl.mean(), 3), round(rec, 3), round(prec, 3), round(un.mean(), 4),
                       round((fail & un).sum() / max(un.sum(), 1), 3) if un.sum() else None,
                       round(sum(r for r, u in zip(resc, un) if u) / max(sum(h for h, u in zip(hascopy, un) if u), 1), 3) if un.sum() else None,
                       round(sum(h for h, u in zip(hascopy, un) if u) / n, 4)])
h1 = ['workload', 'scenario', 'messages', 'primary_fail_rate', 'LT_flag_rate', 'LT_recall', 'LT_precision', 'feature', '', '', '']
h2 = ['workload', 'scenario', 'feature', 'messages', 'flag_rate', 'recall_of_primary_failures', 'precision', 'extra_flags_not_in_LT_per_msg', 'primary_fail_share_among_extra', 'copy_rescue_rate_among_extra_with_feasible_backup', 'extra_copies_per_msg_if_flag_used']
for f, h, R in (('22_fit4_t1_lt_baseline.csv', h1[:7], [r[:7] for r in T1]), ('22_fit4_t2_features.csv', h2, T2)):
    with open(os.path.join(DOCS, f.replace('fit4', name + (('_' + scn_f) if scn_f else ''))), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(h); w.writerows(R)
    print('\n' + f); print(','.join(h)); [print(','.join(map(str, r))) for r in R]
