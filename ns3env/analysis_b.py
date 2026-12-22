"""docs/17 test-phase analyses (TEST seeds 5011-5030 only).  python analysis_b.py b1|b2|b3 ; writes docs/17_<exp>_*.csv and prints tables."""
import sys, os, json, csv, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze17 as A, pools
DOCS = os.path.join(A.HERE, '..', 'docs')
def W(name, hdr, rows):
    with open(os.path.join(DOCS, name), 'w', newline='') as fh: w = csv.writer(fh); w.writerow(hdr); w.writerows(rows)
def fmt(p, k=3, sign=True):
    if p is None: return 'n/a'
    f = '{:+.%df} [{:+.%df},{:+.%df}]' % (k, k, k) if sign else '{:.%df} [{:.%df},{:.%df}]' % (k, k, k)
    return f.format(p[0], p[1], p[2])
def check_test(M):
    bad = sorted({m['seed'] for m in M if m['seed'] not in pools.DIAG_TEST}); assert not bad, f'non-TEST seeds in a test-phase analysis: {bad}'

def b1(name='b1_paced'):
    """item 3: paced admission fix on fresh seeds, synthetic background loads"""
    M = A.table(name); check_test(M)
    WL = ['single', 'bg64', 'bg128']; ST = ['primary_only', 'lifetime_rule', 'always_copy', 'rand_A', 'adm_pace_A', 'fixpace@A', 'rand_B', 'adm_pace_B', 'fixpace@B']
    rows = []
    print('B1 (item 3)  fresh TEST seeds 5011-5030, paired by seed; gain = on-time(strategy) - on-time(primary_only)')
    for wl in WL:
        print('\n' + wl)
        for st in ST:
            g = A.paired(M, wl, 'oracle', st, 'primary_only', 'ontime'); lt = A.paired(M, wl, 'oracle', st, 'lifetime_rule', 'ontime') if st != 'lifetime_rule' else None
            rn = 'rand_A' if st.endswith('A') and st not in ('rand_A',) and st != 'always_copy' else ('rand_B' if st.endswith('B') and st != 'rand_B' else None)
            vr = A.paired(M, wl, 'oracle', st, rn, 'ontime') if rn and st != rn else None
            cp = A.mean(M, wl, 'oracle', st, 'copies') * 61
            print(f'  {st:14s} copies/run {cp:5.1f}  ontime {A.mean(M, wl, "oracle", st, "ontime"):.3f}  gain {fmt(g)}  vs LT {fmt(lt)}  vs matched random {fmt(vr)}')
            rows.append([wl, st, round(cp, 2), round(A.mean(M, wl, 'oracle', st, 'ontime'), 4)] + [round(x, 4) for x in (g or (np.nan,) * 3)[:3]] + [round(x, 4) for x in (lt or (np.nan,) * 3)[:3]] + [round(x, 4) for x in (vr or (np.nan,) * 3)[:3]])
    W('17_exp3_paced_fix.csv', ['workload', 'strategy', 'copies_per_run', 'ontime', 'gain', 'lo', 'hi', 'vs_LT', 'lo', 'hi', 'vs_random', 'lo', 'hi'], rows)


def _pol(k, b): return f'{k}@b{b}'
def b2(name='b2_mf', infos=('oracle', 'local'), WL=('mf24', 'mf96', 'mf144')):
    """items 1,4,5,6,7: RAPID-style (independence) vs conditional vs risk-only vs random at matched budgets, oracle vs local information."""
    M = A.table(name); check_test(M); rows = []
    ref0 = 'primary_only'
    print('B2  TEST seeds, multi-flow workloads (copies are the only extra load); paired by seed')
    for wl in WL:
        for info in infos:
            print(f'\n== {wl}  info={info}   (gain = on-time - primary_only[{info}];  net = vs primary_only[oracle] i.e. including report airtime)')
            base_air = A.mean(M, wl, 'oracle', ref0, 'air_per_msg_ms')
            for st in ['primary_only', 'lifetime_rule'] + [f'{k}@b{b}' for b in (1, 3) for k in ('rand', 'pf', 'rapid', 'cond')] + ['always_copy']:
                if not [m for m in M if m['wl'] == wl and m['info'] == info and m['st'] == st]: continue
                g = A.paired(M, wl, info, st, ref0, 'ontime'); gn = A.paired(M, wl, info, st, ref0, 'ontime', ref_info='oracle')
                ex = A.paired(M, wl, info, st, ref0, 'air_per_msg_ms', ref_info='oracle'); po = A.paired(M, wl, info, st, ref0, 'prim_ot')
                cp = A.mean(M, wl, info, st, 'copies'); ch = A.mean(M, wl, info, st, 'copy_hops'); txc = A.mean(M, wl, info, st, 'tx_copy'); n = A.mean(M, wl, info, st, 'n')
                retx = (txc / (ch * n)) if ch > 0 else float('nan')
                print(f'  {st:14s} copies/msg {cp:.3f} copyhops/msg {ch:.3f} retx {retx:4.2f}  ontime {A.mean(M, wl, info, st, "ontime"):.3f}  gain {fmt(g)}  net {fmt(gn)}  primary-ontime Δ {fmt(po)}  extra airtime ms/msg {fmt(ex, 2)}')
                rows.append([wl, info, st, round(cp, 4), round(ch, 4), round(retx, 3), round(A.mean(M, wl, info, st, 'ontime'), 4)] + [round(x, 4) for x in (g or (np.nan,) * 3)[:3]] + [round(x, 4) for x in (gn or (np.nan,) * 3)[:3]] + [round(x, 4) for x in (po or (np.nan,) * 3)[:3]] + [round(x, 3) for x in (ex or (np.nan,) * 3)[:3]])
    W('17_exp6_matched_budget.csv', ['workload', 'info', 'strategy', 'copies_per_msg', 'copy_hops_per_msg', 'retx_factor', 'ontime', 'gain', 'lo', 'hi', 'net_gain', 'lo', 'hi', 'primary_ontime_delta', 'lo', 'hi', 'extra_airtime_ms_per_msg', 'lo', 'hi'], rows)
    # pairwise at matched budget
    prow = []
    print('\nPAIRWISE at matched budget (on-time difference; copies/msg difference shows how well the budgets match)')
    for wl in WL:
        for info in infos:
            for b in (1, 3):
                for a_, c_ in (('cond', 'rapid'), ('cond', 'rand'), ('rapid', 'rand'), ('pf', 'rand'), ('cond', 'pf'), ('rapid', 'pf')):
                    sa, sc = _pol(a_, b), _pol(c_, b)
                    d = A.paired(M, wl, info, sa, sc, 'ontime'); dc = A.paired(M, wl, info, sa, sc, 'copies'); dh = A.paired(M, wl, info, sa, sc, 'copy_hops'); de = A.paired(M, wl, info, sa, sc, 'air_per_msg_ms')
                    if d is None: continue
                    prow.append([wl, info, b, a_, c_] + [round(x, 4) for x in d[:3]] + [round(dc[0], 4), round(dh[0], 4), round(de[0], 3)])
                    print(f'  {wl} {info:6s} b={b}  {a_:5s} - {c_:5s}  ontime {fmt(d)}   Δcopies/msg {dc[0]:+.4f}  Δcopy-hops/msg {dh[0]:+.4f}  Δairtime ms/msg {de[0]:+.3f}')
                if info and b == 1:
                    for st in ('cond', 'rapid', 'rand', 'pf'):
                        d = A.paired(M, wl, info, _pol(st, 1), 'lifetime_rule', 'ontime'); dc = A.paired(M, wl, info, _pol(st, 1), 'lifetime_rule', 'copies')
                        if d: prow.append([wl, info, 1, st, 'lifetime_rule'] + [round(x, 4) for x in d[:3]] + [round(dc[0], 4), np.nan, np.nan]); print(f'  {wl} {info:6s} b=1  {st:5s} - LT        ontime {fmt(d)}   Δcopies/msg {dc[0]:+.4f}')
    W('17_exp6_pairwise.csv', ['workload', 'info', 'budget_mult', 'a', 'b', 'd_ontime', 'lo', 'hi', 'd_copies_per_msg', 'd_copyhops_per_msg', 'd_airtime_ms_per_msg'], prow)
    # oracle -> local degradation
    print('\nINFORMATION DEGRADATION: same strategy, local (reported, stale, noisy, with report airtime) vs oracle information')
    drow = []
    for wl in WL:
        for st in ('primary_only', 'lifetime_rule', 'always_copy', 'rand@b1', 'rapid@b1', 'cond@b1', 'rand@b3', 'rapid@b3', 'cond@b3'):
            a = {m['seed']: m for m in M if m['wl'] == wl and m['info'] == 'local' and m['st'] == st}; b = {m['seed']: m for m in M if m['wl'] == wl and m['info'] == 'oracle' and m['st'] == st}
            sd = sorted(set(a) & set(b))
            if len(sd) < 3: continue
            x = np.array([a[s]['ontime'] - b[s]['ontime'] for s in sd]); bs = [x[A.rng.integers(0, len(x), len(x))].mean() for _ in range(2000)]
            c = np.mean([a[s]['copies'] - b[s]['copies'] for s in sd])
            drow.append([wl, st, round(x.mean(), 4), round(np.percentile(bs, 2.5), 4), round(np.percentile(bs, 97.5), 4), round(c, 4)]); print(f'  {wl} {st:14s} Δontime {x.mean():+.3f} [{np.percentile(bs,2.5):+.3f},{np.percentile(bs,97.5):+.3f}]  Δcopies/msg {c:+.3f}')
    W('17_exp5_info_degradation.csv', ['workload', 'strategy', 'd_ontime_local_minus_oracle', 'lo', 'hi', 'd_copies_per_msg'], drow)
    # overhead accounting
    print('\nREPORT OVERHEAD (local info): airtime of the state reports relative to primary data airtime, and per message')
    orow = []
    for wl in WL:
        m_ = [m for m in M if m['wl'] == wl and m['info'] == 'local' and m['st'] == 'primary_only']
        if not m_: continue
        rp = np.mean([m['air_report'] for m in m_]); pr = np.mean([m['air_primary'] for m in m_]); ao = np.mean([m['air_aodv'] for m in m_]); n = np.mean([m['n'] for m in m_]); tot = np.mean([m['air_total'] for m in m_])
        orow.append([wl, round(rp, 3), round(pr, 3), round(ao, 3), round(rp / pr, 3), round(1000 * rp / n, 3)]); print(f'  {wl}: report airtime {rp:.2f}s  primary data {pr:.2f}s  AODV {ao:.2f}s  report/primary {rp/pr:.2f}  report ms per message {1000*rp/n:.2f}')
    W('17_exp5_report_overhead.csv', ['workload', 'air_report_s', 'air_primary_s', 'air_aodv_s', 'report_over_primary', 'report_ms_per_msg'], orow)

def calib(name='b2_mf', WL=('mf24', 'mf96', 'mf144')):
    """item 7: predictive value of conditioning on primary failure.  Evaluated on TEST seeds, on copies chosen AT RANDOM (rand@b1/b3: unbiased sample of copy outcomes)."""
    from sklearn.metrics import roc_auc_score, brier_score_loss, log_loss
    from scipy.stats import spearmanr
    import adm17 as AM, admission as AD
    L = A.load(name); out = []
    print('\nCALIBRATION (item 7)  q_cond = P(copy on time | primary late), q_marg = P(copy on time) [independence estimator]; evaluated on late-primary random copies of TEST seeds')
    for wl in WL:
        for info in ('oracle', 'local'):
            mp = os.path.join(AM.HERE, 'models17', f'{wl}_{info}.json')
            if not os.path.exists(mp): continue
            Md = json.load(open(mp)); R = [d for d in L if d['summary']['workload'] == wl and d['summary']['infomode'] == info and d['summary']['strategy'] in ('rand@b1', 'rand@b3')]
            if not R: continue
            assert all(d['summary']['seed'] in pools.DIAG_TEST for d in R)
            C = [(d['summary']['seed'], r) for d in R for r in d['rows'] if r['copy']]; late = [(s, r) for s, r in C if not AD.ok(r, 'primary_arrival')]
            y = np.array([AD.ok(r, 'extra_arrival') for s, r in late]).astype(int); sd = np.array([s for s, r in late])
            X = AD.mat([r for s, r in late], AD.QB_KEYS); qc = AD._apply(Md['qc'], X); qm = AD._apply(Md['qm'], X); base = np.full(len(y), y.mean())
            if len(set(y)) < 2 or len(y) < 20: print(f'  {wl} {info:6s} n_late_copies={len(y)} too few / single-class: skipped'); continue
            def metrics(p): return roc_auc_score(y, p), brier_score_loss(y, p), log_loss(y, np.clip(p, 1e-6, 1 - 1e-6), labels=[0, 1])
            mc, mm = metrics(qc), metrics(qm)
            # seed-cluster bootstrap of the Brier difference (cond - marg)
            seeds = sorted(set(sd)); d_b = []
            for _ in range(2000):
                pick = A.rng.choice(len(seeds), len(seeds)); idx = np.concatenate([np.flatnonzero(sd == seeds[i]) for i in pick])
                d_b.append(brier_score_loss(y[idx], qc[idx]) - brier_score_loss(y[idx], qm[idx]))
            cand = [r for d in R for r in d['rows'] if r['B'] != '']
            sc = np.array([AM.scores(dict(kind='cond', M=Md), r)[0] for r in cand]); sr_ = np.array([AM.scores(dict(kind='rapid', M=Md), r)[0] for r in cand])
            k = max(1, int(0.25 * len(cand))); ov = len(set(np.argsort(-sc)[:k]) & set(np.argsort(-sr_)[:k])) / k
            out.append([wl, info, len(y), round(y.mean(), 3), round(float(np.mean(qc)), 3), round(float(np.mean(qm)), 3), round(mc[0], 3), round(mm[0], 3), round(mc[1], 4), round(mm[1], 4), round(np.mean(d_b), 5), round(np.percentile(d_b, 2.5), 5), round(np.percentile(d_b, 97.5), 5), round(spearmanr(sc, sr_)[0], 4), round(ov, 3)])
            print(f'  {wl} {info:6s} n_late_copies={len(y):5d} base rate {y.mean():.3f} | mean q_cond {np.mean(qc):.3f} q_marg {np.mean(qm):.3f} | AUC cond {mc[0]:.3f} marg {mm[0]:.3f} | Brier cond {mc[1]:.4f} marg {mm[1]:.4f} diff {np.mean(d_b):+.5f} [{np.percentile(d_b,2.5):+.5f},{np.percentile(d_b,97.5):+.5f}] | rank corr(score cond, rapid) {spearmanr(sc, sr_)[0]:.4f}, top-25% overlap {ov:.2f}')
    W('17_exp7_calibration.csv', ['workload', 'info', 'n_late_copies', 'base_rate', 'mean_q_cond', 'mean_q_marg', 'auc_cond', 'auc_marg', 'brier_cond', 'brier_marg', 'brier_diff_cond_minus_marg', 'lo', 'hi', 'spearman_scores', 'top25_overlap'], out)

if __name__ == '__main__':
    {'b1': b1, 'b2': b2, 'calib': calib}[sys.argv[1]](*sys.argv[2:])
