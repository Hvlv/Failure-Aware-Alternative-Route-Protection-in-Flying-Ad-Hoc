"""docs/19 analysis of the Per-Hop Survival ablation (DIAG3 seeds 5071-5100).  Tests pre-declared in docs/19_design_predeclared.md section 5.
 python3 analysis19.py abl"""
import sys, os, json, csv, collections
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import pools, analyze17 as A, analysis18 as B18
HERE = os.path.dirname(os.path.abspath(__file__)); DOCS = os.path.join(HERE, '..', 'docs')
ARMS = {'PH': 'lt3:ph', 'WR-T': 'lt3:wr', 'WR-D': 'lt3:wd'}
def ok(x, gen): return x is not None and x == x and x - gen <= 2.0 + 1e-12
def run_stats(d):
    s = d['summary']; R = d['rows']; n = len(R)
    m = B18.metrics(d)
    cp = [r for r in R if r['copy']]
    unnec = sum(1 for r in cp if ok(r['primary_arrival'], r['gen']))
    bfail = sum(1 for r in cp if not ok(r['extra_arrival'], r['gen']))
    resc = sum(1 for r in cp if ok(r['extra_arrival'], r['gen']) and not ok(r['primary_arrival'], r['gen']))
    both_fail = sum(1 for r in cp if not ok(r['extra_arrival'], r['gen']) and not ok(r['primary_arrival'], r['gen']))
    m.update(unnec=unnec / n, bfail=bfail / n, resc=resc / n, bothfail=both_fail / n, ncopy=len(cp),
             bfail_share=(bfail / len(cp) if cp else np.nan), resc_rate=(resc / len(cp) if cp else np.nan), unnec_share=(unnec / len(cp) if cp else np.nan),
             minL_B=(float(np.mean([r['LBraw'] for r in cp if r.get('LBraw') == r.get('LBraw') and r.get('LBraw') is not None])) if cp else np.nan))
    dec = [(r['msg'], r['copy'], r.get('B', '') if r['copy'] else '') for r in R]
    return m, dec
def load_stats():
    M, DEC = [], {}
    for ln in open(os.path.join(HERE, '..', 'runs', 'ns3_19_abl', 'results.jsonl')):
        d = json.loads(ln); s = d['summary']; assert s['seed'] in pools.DIAG3
        m, dec = run_stats(d); m.update(seed=s['seed'], rep=s['rep'], wl=s['workload'], st=s['strategy']); M.append(m); DEC[(s['seed'], s['rep'], s['workload'], s['strategy'])] = dec
    return M, DEC
def main():
    M, DEC = load_stats()
    WLS = [w for w in ('mf24', 'mf96', 'mf144') if any(m['wl'] == w for m in M)]
    keys = ['ontime', 'prim_ot', 'copies', 'copy_hops', 'tx_total', 'air_per_msg_ms', 'unnec', 'bfail', 'resc', 'bothfail']
    per = collections.defaultdict(dict)       # (wl, arm, seed) -> mean over replicates (only seeds with 3 replicates)
    grp = collections.defaultdict(list)
    for m in M: grp[(m['wl'], m['st'], m['seed'])].append(m)
    for (wl, st, seed), L in grp.items():
        L = sorted(L, key=lambda x: x['rep'])      # fixed summation order (identical runs then give bit-identical means)
        if len(L) == 3:
            per[(wl, st)][seed] = {k: float(np.mean([x[k] for x in L])) for k in keys}
            per[(wl, st)][seed]['ncopy'] = sum(x['ncopy'] for x in L)
            for k in ('bfail_share', 'resc_rate', 'unnec_share'):
                v = [x[k] for x in L if x[k] == x[k]]; per[(wl, st)][seed][k] = float(np.mean(v)) if v else np.nan
            per[(wl, st)][seed]['minL_B'] = float(np.nanmean([x['minL_B'] for x in L])) if any(x['minL_B'] == x['minL_B'] for x in L) else np.nan
    print('=== per-arm means over seeds (3 replicates each)')
    T1 = []
    for wl in WLS:
        for a, st in ARMS.items():
            P = per.get((wl, st), {}); 
            if not P: continue
            row = [wl, a, len(P)] + [round(float(np.mean([P[s][k] for s in P])), 4) for k in keys] + [round(float(np.nanmean([P[s]['bfail_share'] for s in P])), 3), round(float(np.nanmean([P[s]['resc_rate'] for s in P])), 3), round(float(np.nanmean([P[s]['unnec_share'] for s in P])), 3)]
            T1.append(row); print(f'{wl:6} {a:5} n={row[2]} ' + ' '.join(f'{k} {v}' for k, v in zip(keys + ['bfail/copy', 'rescue/copy', 'unnec/copy'], row[3:])))
    def diff(wl, a, b, k):
        x, y = per[(wl, ARMS[a])], per[(wl, ARMS[b])]; sd = sorted(set(x) & set(y)); return np.round(np.array([x[s][k] - y[s][k] for s in sd]), 12)
    fam = [(wl, a) for a in ('WR-T', 'WR-D') for wl in WLS]
    res = {}
    for k in fam:
        res[k] = B18.paired_test(diff(k[0], k[1], 'PH', 'ontime'))
    adj = B18.holm(np.array([res[k]['p_perm'] for k in fam]))
    T2 = []
    print('\n=== on-time: whole-route reading minus Per-Hop (Holm over 6)')
    for k, a in zip(fam, adj):
        r = res[k]; extra = {m: float(np.mean(diff(k[0], k[1], 'PH', m))) for m in ('copies', 'copy_hops', 'unnec', 'bfail', 'resc', 'prim_ot', 'tx_total', 'air_per_msg_ms')}
        T2.append([k[0], k[1] + ' - PH', round(r['mean'], 4), round(r['lo'], 4), round(r['hi'], 4), round(r['p_perm'], 4), round(float(a), 4), round(r['p_t'], 4), round(r['p_wil'], 4), r['wins'], r['losses']] + [round(extra[m], 4) for m in extra])
        print(f"{k[0]:6} {k[1]:5} - PH: d_ontime {r['mean']:+.4f} [{r['lo']:+.4f},{r['hi']:+.4f}] p_perm {r['p_perm']:.4f} Holm {a:.4f} (t {r['p_t']:.4f}, Wilcoxon {r['p_wil']:.4f}; seeds better/worse {r['wins']}/{r['losses']}) | " + ', '.join(f'd {m} {v:+.4f}' for m, v in extra.items()))
    print('\n=== other metrics, whole-route reading minus Per-Hop, paired (unadjusted, descriptive): mean [95% CI] p_perm')
    T3 = []
    for k in fam:
        for met in ('copies', 'unnec', 'bfail', 'resc', 'bothfail', 'copy_hops', 'air_per_msg_ms'):
            t = B18.paired_test(diff(k[0], k[1], 'PH', met)); T3.append([k[0], k[1] + ' - PH', met, round(t['mean'], 5), round(t['lo'], 5), round(t['hi'], 5), round(t['p_perm'], 4)])
        t = {m: [r for r in T3 if r[0] == k[0] and r[1] == k[1] + ' - PH' and r[2] == m][0] for m in ('copies', 'unnec', 'bfail', 'resc')}
        print(f"{k[0]:6} {k[1]:5}: " + '; '.join(f"{m} {v[3]:+.5f} [{v[4]:+.5f},{v[5]:+.5f}] p {v[6]:.3f}" for m, v in t.items()))
    print('\n=== decision difference vs PH: share of messages with a different copy/backup choice (upper bound, includes divergence) and arms with identical outcomes')
    T4 = []
    for wl in WLS:
        for a in ('WR-T', 'WR-D'):
            dif, tot, same = 0, 0, 0
            for (seed, rep, w, st), dec in DEC.items():
                if w != wl or st != ARMS['PH']: continue
                o = DEC.get((seed, rep, wl, ARMS[a]))
                if o is None: continue
                dd = sum(1 for x, y in zip(dec, o) if x[1:] != y[1:]); dif += dd; tot += len(dec); same += (dd == 0)
            T4.append([wl, a, round(dif / tot, 5) if tot else None, same, sum(1 for (s_, r_, w, st) in DEC if w == wl and st == ARMS['PH'])])
            print(f'{wl:6} {a:5} different decisions {dif}/{tot} = {dif / tot:.5f}; runs with identical decisions {same} of {T4[-1][4]}')
    def w(name, head, rows):
        with open(os.path.join(DOCS, name), 'w', newline='') as f: cw = csv.writer(f); cw.writerow(head); cw.writerows(rows)
    w('19_abl_means.csv', ['wl', 'arm', 'n_seeds'] + keys + ['backup_failures_per_copy', 'rescue_per_copy', 'unnecessary_per_copy'], T1)
    w('19_abl_contrasts.csv', ['wl', 'contrast', 'd_ontime', 'ci_lo', 'ci_hi', 'p_perm', 'p_holm', 'p_t', 'p_wilcoxon', 'seeds_better', 'seeds_worse', 'd_copies', 'd_copy_hops', 'd_unnecessary', 'd_backup_failures', 'd_rescues', 'd_primary_ontime', 'd_tx_per_msg', 'd_air_ms_per_msg'], T2)
    w('19_abl_other_metrics.csv', ['wl', 'contrast', 'metric', 'mean', 'ci_lo', 'ci_hi', 'p_perm'], T3)
    w('19_abl_decisions.csv', ['wl', 'arm', 'share_msgs_different_decision_vs_PH', 'runs_identical', 'runs_total'], T4)
if __name__ == '__main__': main()
