"""docs/18 analysis of the one-shot TEST2 evaluation (seeds 5041-5070).  Paired by seed; tests pre-declared in docs/18_design_predeclared.md section 7.
 python3 analysis18.py test2"""
import sys, os, json, csv, collections
import numpy as np
from scipy import stats
sys.path.insert(0, os.path.dirname(__file__))
import pools, analyze17 as A
HERE = os.path.dirname(os.path.abspath(__file__)); DOCS = os.path.join(HERE, '..', 'docs')
NPERM, NBOOT = 20000, 10000
rng = np.random.default_rng(18_5041)
def load(name):
    # streaming: one run row-set in memory at a time (the files are several GB)
    for ln in open(os.path.join(HERE, '..', 'runs', f'ns3_18_{name}', 'results.jsonl')):
        d = json.loads(ln); assert d['summary']['seed'] in pools.DIAG2_TEST; yield d
def metrics(d):
    m = A.run_metrics(d); s = d['summary']; n = len(d['rows'])
    m['tx_total'] = sum(s.get('tx_' + c, 0) for c in A.CLS) / n; m['air_report_ms'] = 1000 * s.get('air_report', 0.0) / n
    m['air_copy_ms'] = 1000 * s.get('air_copy', 0.0) / n; m['air_nonreport_ms'] = m['air_per_msg_ms'] - m['air_report_ms']
    xt = [r for r in d['rows'] if r.get('extra_trig')]; m['extra_n'] = len(xt) / n
    m['extra_rescue'] = float(np.mean([(r['first_arrival'] is not None and r['first_arrival'] - r['gen'] <= 2.0) and not (r['primary_arrival'] is not None and r['primary_arrival'] - r['gen'] <= 2.0) for r in xt])) if xt else np.nan
    cp = [r for r in d['rows'] if r['copy'] and r['AM'] == r['AM'] and r['AM'] < 1.0]; m['lowAM_n'] = len(cp) / n
    m['lowAM_rescue'] = float(np.mean([(r['first_arrival'] is not None and r['first_arrival'] - r['gen'] <= 2.0) and not (r['primary_arrival'] is not None and r['primary_arrival'] - r['gen'] <= 2.0) for r in cp])) if cp else np.nan
    return m
def holm(ps):
    idx = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0.0
    for rank, i in enumerate(idx): run = max(run, (m - rank) * ps[i]); adj[i] = min(1.0, run)
    return adj
def paired_test(x):
    x = np.asarray(x, float); n = len(x); mean = x.mean()
    signs = rng.choice([-1.0, 1.0], size=(NPERM, n)); perm = np.abs((signs * x).mean(axis=1)); p = (1 + np.sum(perm >= abs(mean) - 1e-15)) / (NPERM + 1)
    bs = np.array([x[rng.integers(0, n, n)].mean() for _ in range(NBOOT)]); lo, hi = np.percentile(bs, [2.5, 97.5])
    t = stats.ttest_1samp(x, 0.0) if x.std() > 0 else None
    try: w = stats.wilcoxon(x).pvalue if np.any(x != 0) else 1.0
    except ValueError: w = 1.0
    return dict(mean=mean, lo=lo, hi=hi, p_perm=p, p_t=(t.pvalue if t is not None else 1.0), p_wil=w, n=n, wins=int((x > 0).sum()), losses=int((x < 0).sum()))
def main(name='test2', mode='rep0'):
    M = [dict(metrics(d), rep=d['summary']['rep']) for d in load(name)]
    if mode == 'rep0': M = [m for m in M if m['rep'] == 0]
    else:       # replicates 0-2 averaged per (seed, workload, strategy); only strategies that have all three replicates are kept
        g = collections.defaultdict(list)
        for m in M: g[(m['seed'], m['wl'], m['st'])].append(m)
        M = [dict({k: (float(np.mean([x[k] for x in v])) if isinstance(v[0][k], (int, float, np.floating)) else v[0][k]) for k in v[0]}) for v in g.values() if len(v) == 3]
    TAG = '' if mode == 'rep0' else '_reps'
    def get(wl, st, key): return {m['seed']: m[key] for m in M if m['wl'] == wl and m['st'] == st}
    def diff(wl, a, b, key):
        x, y = get(wl, a, key), get(wl, b, key); sd = sorted(set(x) & set(y)); return np.array([x[s] - y[s] for s in sd])
    WLS = [w for w in ['mf24', 'mf96', 'mf144', 'single'] if any(m['wl'] == w for m in M)]
    names = {'LT': 'lifetime_rule', 'TH05': 'lt2:th0.5:none', 'TH0': 'lt2:th0:none', 'TRIG': 'lt2:th1:T', 'BOTH': 'lt2:th0:T', 'E': 'lt2:th1:E', 'Y': 'lt2:th1:Y', 'PO': 'primary_only', 'AC': 'always_copy'}
    def nm(lab, wl): return {'R1': f'lt2:th1:R1@{wl}', 'R2': f'lt2:th0:R2@{wl}', 'R1b': f'lt2:th1:R1b@{wl}', 'R2b': f'lt2:th0:R2b@{wl}'}.get(lab) or names[lab]
    print('\n=== per-strategy means (30 seeds): on-time, primary on-time, copies/msg, copy hops/msg, PHY tx/msg (incl. retries, ACK, control, reports), airtime/msg ms (all classes), of which reports')
    T1 = []
    for wl in WLS:
        for lab in ['PO', 'LT', 'TH05', 'TH0', 'TRIG', 'BOTH', 'E', 'Y', 'R1', 'R2', 'R1b', 'R2b', 'AC']:
            st = nm(lab, wl); R = [m for m in M if m['wl'] == wl and m['st'] == st]
            if not R: continue
            row = [wl, lab, len(R)] + [round(float(np.mean([m[k] for m in R])), 4) for k in ('ontime', 'prim_ot', 'copies', 'copy_hops', 'tx_total', 'air_per_msg_ms', 'air_report_ms')]
            T1.append(row); print(f'{wl:7} {lab:5} n={row[2]:2d} ontime {row[3]:.4f} prim {row[4]:.4f} copies {row[5]:.4f} copyhops {row[6]:.4f} tx/msg {row[7]:.3f} air ms/msg {row[8]:.3f} (reports {row[9]:.3f})')
    def contrast(wl, a, b):
        d = paired_test(diff(wl, nm(a, wl), nm(b, wl), 'ontime')); 
        cost = {k: float(np.mean(diff(wl, nm(a, wl), nm(b, wl), key))) for k, key in [('d_copies', 'copies'), ('d_copyhops', 'copy_hops'), ('d_tx', 'tx_total'), ('d_air_ms', 'air_per_msg_ms'), ('d_prim', 'prim_ot')]}
        d.update(cost); return d
    fam1 = [(wl, lab) for lab, ref in [('TRIG', 'LT'), ('TH0', 'LT'), ('BOTH', 'LT')] for wl in ['mf24', 'mf96', 'mf144'] if wl in WLS]
    res1 = {k: contrast(k[0], k[1], 'LT') for k in fam1}; adj1 = holm(np.array([res1[k]['p_perm'] for k in fam1]))
    fam2 = [(wl, lab) for lab in ['TRIG', 'BOTH'] for wl in ['mf24', 'mf96', 'mf144'] if wl in WLS and any(m['wl'] == wl and m['st'] == nm('R1b' if lab == 'TRIG' else 'R2b', wl) for m in M)]
    REF2 = lambda k: 'R1b' if k[1] == 'TRIG' else 'R2b'
    res2 = {k: contrast(k[0], k[1], REF2(k)) for k in fam2}; adj2 = holm(np.array([res2[k]['p_perm'] for k in fam2]))
    T2 = []
    def show(title, keys, res, adj, ref):
        print(f'\n=== {title}')
        for k, a in zip(keys, adj if adj is not None else [None] * len(keys)):
            r = res[k]; T2.append([title.split(':')[0], k[0], k[1], ref(k), round(r['mean'], 4), round(r['lo'], 4), round(r['hi'], 4), round(r['p_perm'], 4), (None if a is None else round(float(a), 4)), round(r['p_t'], 4), round(r['p_wil'], 4), r['wins'], r['losses'], round(r['d_copies'], 4), round(r['d_copyhops'], 4), round(r['d_tx'], 3), round(r['d_air_ms'], 3), round(r['d_prim'], 4)])
            print(f'{k[0]:6} {k[1]:5} vs {ref(k):3}: d_ontime {r["mean"]:+.4f} [{r["lo"]:+.4f},{r["hi"]:+.4f}] p_perm {r["p_perm"]:.4f}' + ('' if a is None else f' Holm {a:.4f}') + f' (t {r["p_t"]:.4f}, Wilcoxon {r["p_wil"]:.4f}; seeds better/worse {r["wins"]}/{r["losses"]}) | d copies {r["d_copies"]:+.4f}, copy hops {r["d_copyhops"]:+.4f}, tx/msg {r["d_tx"]:+.3f}, air ms/msg {r["d_air_ms"]:+.3f}, primary on-time {r["d_prim"]:+.4f}')
    show('C1-C3: component contrasts vs original LT (Holm over 9)', fam1, res1, adj1, lambda k: 'LT')
    show('C4-C5: information content, variant vs random flag with matched extra copies (corrected control R1b/R2b, amendment A3; Holm over 6)', fam2, res2, adj2, REF2)
    fam2v1 = [(wl, lab) for lab in ['TRIG', 'BOTH'] for wl in ['mf24', 'mf96', 'mf144'] if wl in WLS and any(m['wl'] == wl and m['st'] == nm('R1' if lab == 'TRIG' else 'R2', wl) for m in M)]
    res2v1 = {k: contrast(k[0], k[1], 'R1' if k[1] == 'TRIG' else 'R2') for k in fam2v1}; show('C4v1/C5v1 (unadjusted; over-matched first controls, kept for transparency)', fam2v1, res2v1, None, lambda k: 'R1' if k[1] == 'TRIG' else 'R2')
    sec = [(wl, lab) for lab in ['TH05', 'E', 'Y'] for wl in WLS if any(m['wl'] == wl and m['st'] == nm(lab, wl) for m in M)] + [(wl, lab) for lab in ['TRIG', 'TH0', 'BOTH'] for wl in ['single'] if wl in WLS and any(m['wl'] == wl and m['st'] == nm(lab, wl) for m in M)]
    res3 = {k: contrast(k[0], k[1], 'LT') for k in sec}; show('Secondary (unadjusted): dose point theta=0.5, single-feature E and Y, and the single workload, vs LT', sec, res3, None, lambda k: 'LT')
    fam2s = [('single', lab) for lab in ['TRIG', 'BOTH'] if 'single' in WLS and any(m['wl'] == 'single' and m['st'] == nm('R1b' if lab == 'TRIG' else 'R2b', 'single') for m in M)]
    res2s = {k: contrast(k[0], k[1], REF2(k)) for k in fam2s}; show('C4s/C5s (unadjusted; single workload, secondary): variant vs matched random flag R1b/R2b', fam2s, res2s, None, REF2)
    print('\n=== interaction: (BOTH-LT) - (TRIG-LT) - (TH0-LT) per seed')
    T3 = []
    for wl in ['mf24', 'mf96', 'mf144']:
        if wl not in WLS: continue
        x = diff(wl, nm('BOTH', wl), nm('LT', wl), 'ontime') - diff(wl, nm('TRIG', wl), nm('LT', wl), 'ontime') - diff(wl, nm('TH0', wl), nm('LT', wl), 'ontime'); r = paired_test(x)
        T3.append([wl, round(r['mean'], 4), round(r['lo'], 4), round(r['hi'], 4), round(r['p_perm'], 4)]); print(f'{wl:6} interaction {r["mean"]:+.4f} [{r["lo"]:+.4f},{r["hi"]:+.4f}] p_perm {r["p_perm"]:.4f}')
    print('\n=== mechanism: what the added copies do (means over seeds)')
    T4 = []
    for wl in WLS:
        for lab in ['TRIG', 'BOTH', 'R1', 'R2', 'R1b', 'R2b', 'E', 'Y']:
            R = [m for m in M if m['wl'] == wl and m['st'] == nm(lab, wl)]
            if R: row = [wl, lab, round(float(np.mean([m['extra_n'] for m in R])), 4), round(float(np.nanmean([m['extra_rescue'] for m in R])), 3)]; T4.append(row); print(f'{wl:7} {lab:5} extra-triggered copies/msg {row[2]:.4f}  rescue rate of those copies {row[3]:.3f}')
        for lab in ['LT', 'TH05', 'TH0']:
            R = [m for m in M if m['wl'] == wl and m['st'] == nm(lab, wl)]
            if R: row = [wl, lab + ' (copies with A_M<1 s)', round(float(np.mean([m['lowAM_n'] for m in R])), 4), round(float(np.nanmean([m['lowAM_rescue'] for m in R])), 3)]; T4.append(row); print(f'{wl:7} {lab:5} copies with A_M<1s per msg {row[2]:.4f}  rescue rate {row[3]:.3f}')
    for fn, hdr, rows in [('18_test2_means', ['wl', 'variant', 'n_seeds', 'ontime', 'primary_ontime', 'copies_per_msg', 'copy_hops_per_msg', 'tx_per_msg', 'air_ms_per_msg', 'report_air_ms_per_msg'], T1),
                          ('18_test2_contrasts', ['family', 'wl', 'variant', 'reference', 'd_ontime', 'ci_lo', 'ci_hi', 'p_perm', 'p_holm', 'p_ttest', 'p_wilcoxon', 'seeds_better', 'seeds_worse', 'd_copies', 'd_copy_hops', 'd_tx', 'd_air_ms', 'd_primary_ontime'], T2),
                          ('18_test2_interaction', ['wl', 'interaction', 'ci_lo', 'ci_hi', 'p_perm'], T3), ('18_test2_mechanism', ['wl', 'variant', 'per_msg', 'rescue_rate'], T4)]:
        with open(os.path.join(DOCS, fn + TAG + '.csv'), 'w', newline='') as fh: w = csv.writer(fh); w.writerow(hdr); w.writerows(rows)
if __name__ == '__main__': main(*sys.argv[1:])
