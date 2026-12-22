"""docs/17 experiment 2 analysis.  python analysis_causes.py [run_name]  ->  docs/17_exp2_*.csv + prints"""
import sys, os, json, collections, numpy as np, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import causes as C
DOCS = os.path.join(C.HERE, '..', 'docs')
rng = np.random.default_rng(20261214)
def boot(vals_by_seed, fn, B=2000):
    seeds = sorted(vals_by_seed); est = fn([x for s in seeds for x in vals_by_seed[s]])
    bs = []
    for _ in range(B):
        pick = rng.choice(len(seeds), len(seeds)); bs.append(fn([x for i in pick for x in vals_by_seed[seeds[i]]]))
    return est, tuple(np.nanpercentile(bs, [2.5, 97.5]))
def main(name='cause'):
    TAG = '' if name == 'cause' else '_' + name
    globals()['TAG'] = TAG
    runs = C.load_cause_runs(name); recs = []          # one record per (workload, strategy, seed, msg)
    dret = collections.defaultdict(list)
    for s, rows, lg in runs:
        ev, P = C.parse(lg)
        for r in rows:
            e = ev.get(r['msg'], []); gen = r['gen']
            pc, pi = C.classify(e, 'primary', gen, P)
            cc, ci = (C.classify(e, 'copy', gen, P) if r['copy'] else (None, {}))
            if pc in ('lost_mobility', 'lost_interference') and 'd' in pi: dret[s['workload']].append(pi['d'])
            Pn = [x for x in r['P'].split('-') if x] if r['P'] else []; Bn = [x for x in r['B'].split('-') if x] if r['B'] else []
            q0 = float(r['qHat'].split(';')[0]) if r['qHat'] else 0.0
            recs.append(dict(wl=s['workload'], st=s['strategy'], seed=s['seed'], msg=r['msg'], gen=r['gen'], pc=pc, cc=cc, hasP=bool(Pn), copy=bool(r['copy']),
                             shared=len(set(Pn[1:-1]) & set(Bn[1:-1])) if (Pn and Bn) else -1, q0=q0, hopsP=len(Pn) - 1, hopsB=len(Bn) - 1,
                             pdelay=pi.get('delay'), cdelay=ci.get('delay')))
    out = []
    WLS = ['single', 'bg64', 'bg128', 'bg256', 'bg128_flows', 'mf24', 'mf48', 'mf96', 'mf144']
    # --- T1: primary outcome classes (primary_only runs) and copy classes (always_copy runs)
    print('\nT1  share of messages by outcome class of the PRIMARY path (primary_only runs; messages without any route are class lost_noroute)')
    print('wl           ' + ' '.join(f'{c[:10]:>10}' for c in C.CAUSES))
    T1 = []
    for wl in WLS:
        R = [x for x in recs if x['wl'] == wl and x['st'] == 'primary_only']
        if not R: continue
        row = [np.mean([x['pc'] == c for x in R]) for c in C.CAUSES]; T1.append([wl] + [round(v, 4) for v in row])
        print(f'{wl:12} ' + ' '.join(f'{v:10.3f}' for v in row))
    # --- T2: externality: primary on-time rate with and without copies
    print('\nT2  primary-path on-time rate: primary_only vs always_copy (same seeds)  [externality of copying on the primaries]')
    T2 = []
    for wl in WLS:
        A = collections.defaultdict(dict)
        for st in ('primary_only', 'always_copy'):
            for sd in sorted({x['seed'] for x in recs if x['wl'] == wl}):
                R = [x for x in recs if x['wl'] == wl and x['st'] == st and x['seed'] == sd]
                if R: A[st][sd] = np.mean([x['pc'] == 'ok' for x in R])
        d = {sd: [A['always_copy'][sd] - A['primary_only'][sd]] for sd in A['always_copy'] if sd in A['primary_only']}
        if not d: continue
        est, ci = boot(d, lambda v: float(np.mean(v)))
        T2.append([wl, round(np.mean(list(A['primary_only'].values())), 4), round(np.mean(list(A['always_copy'].values())), 4), round(est, 4), round(ci[0], 4), round(ci[1], 4)])
        print(f'{wl:12} primary_only {T2[-1][1]:.3f}  always_copy {T2[-1][2]:.3f}  diff {est:+.3f} [{ci[0]:+.3f},{ci[1]:+.3f}]')
    # --- T3: joint failures vs independence (run-stratified expectation)
    print('\nT3  always_copy runs, messages whose copy was sent: P(copy fails | primary fails) vs P(copy fails | primary ok); joint/independent ratio (run-stratified)')
    T3 = []
    for wl in WLS:
        R = [x for x in recs if x['wl'] == wl and x['st'] == 'always_copy' and x['copy']]
        if not R: continue
        by = collections.defaultdict(list)
        for x in R: by[x['seed']].append((x['pc'] != 'ok', x['cc'] != 'ok'))
        def ratio(v):
            a = np.array(v); pf, qf = a[:, 0].mean(), a[:, 1].mean(); return (a[:, 0] & a[:, 1]).mean() / max(pf * qf, 1e-9)
        def cond(v):
            a = np.array(v); m = a[:, 0]; return a[m, 1].mean() if m.any() else np.nan
        def cond_ok(v):
            a = np.array(v); m = ~a[:, 0]; return a[m, 1].mean() if m.any() else np.nan
        # run-stratified ratio: sum observed joint / sum expected where expected uses each run's own pf*qf
        def strat(vals):
            return None
        rr = {s: v for s, v in by.items()}
        def strat_ratio(flat):   # flat list of (pf_flag,qf_flag,seed)  -> use seed groups
            return None
        obs = sum(sum(1 for a, b in v if a and b) for v in by.values()); exp = sum(len(v) * np.mean([a for a, b in v]) * np.mean([b for a, b in v]) for v in by.values())
        def sr(seeds_pick):
            o = e = 0
            for s in seeds_pick:
                v = by[s]; o += sum(1 for a, b in v if a and b); e += len(v) * np.mean([a for a, b in v]) * np.mean([b for a, b in v])
            return o / max(e, 1e-9)
        sd = sorted(by); bs = [sr([sd[i] for i in rng.choice(len(sd), len(sd))]) for _ in range(2000)]
        est_c, ci_c = boot(by, cond); est_o, ci_o = boot(by, cond_ok)
        T3.append([wl, len(R), round(est_c, 3), round(ci_c[0], 3), round(ci_c[1], 3), round(est_o, 3), round(sr(sd), 3), round(np.percentile(bs, 2.5), 3), round(np.percentile(bs, 97.5), 3)])
        print(f'{wl:12} n={len(R):5d}  P(copy fail|primary fail) {est_c:.3f} [{ci_c[0]:.3f},{ci_c[1]:.3f}]  P(copy fail|primary ok) {est_o:.3f}  joint/indep {sr(sd):.2f} [{np.percentile(bs,2.5):.2f},{np.percentile(bs,97.5):.2f}]')
    # --- T4: cause pairs (primary class x copy class) among joint-failure-eligible messages
    print('\nT4  copy-path outcome class given the cause of the primary failure (always_copy, copy sent, primary NOT on time); rows = primary cause, shares of copy outcome')
    print('workload     primary cause     n   ' + ' '.join(f'{c[:9]:>9}' for c in C.CAUSES))
    T4 = []
    for wl in WLS:
        R = [x for x in recs if x['wl'] == wl and x['st'] == 'always_copy' and x['copy'] and x['pc'] != 'ok']
        for pcz in C.CAUSES[1:]:
            Q = [x for x in R if x['pc'] == pcz]
            if len(Q) < 15: continue
            sh = [np.mean([x['cc'] == c for x in Q]) for c in C.CAUSES]; T4.append([wl, pcz, len(Q)] + [round(v, 3) for v in sh])
            print(f'{wl:12} {pcz:16} {len(Q):5d} ' + ' '.join(f'{v:9.3f}' for v in sh))
    # --- T5: shared-resource strata
    print('\nT5  P(copy fails | primary fails) by resource sharing  (shared = interior relays common to P and B; q0 = source MAC-queue length at decision)')
    T5 = []
    for wl in WLS:
        R = [x for x in recs if x['wl'] == wl and x['st'] == 'always_copy' and x['copy'] and x['pc'] != 'ok']
        if len(R) < 40: continue
        for nm, f in (('shared relay >=1', lambda x: x['shared'] >= 1), ('no shared relay', lambda x: x['shared'] == 0), ('src queue >=3', lambda x: x['q0'] >= 3), ('src queue <3', lambda x: x['q0'] < 3)):
            Q = [x for x in R if f(x)]
            if len(Q) >= 15: T5.append([wl, nm, len(Q), round(np.mean([x['cc'] != 'ok' for x in Q]), 3)])
        print(wl, [(a[1], a[2], a[3]) for a in T5 if a[0] == wl])

    # --- T6: paired cause-share contrast (always_copy - primary_only): same seed = same mobility; only the extra (copy) traffic differs
    print('\nT6  CAUSAL CONTRAST for the PRIMARY path: change in share of messages per outcome class when copies are added (paired by seed; same mobility, only extra load differs)')
    T6 = []
    for wl in WLS:
        sh = {}
        for st in ('primary_only', 'always_copy'):
            for sd in sorted({x['seed'] for x in recs if x['wl'] == wl}):
                R = [x for x in recs if x['wl'] == wl and x['st'] == st and x['seed'] == sd]
                if R: sh[(st, sd)] = {c: np.mean([x['pc'] == c for x in R]) for c in C.CAUSES}
        seeds_ = sorted({sd for (st, sd) in sh if st == 'always_copy'} & {sd for (st, sd) in sh if st == 'primary_only'})
        row = [wl]; txt = []
        for c in C.CAUSES[1:]:
            dd = {sd: [sh[('always_copy', sd)][c] - sh[('primary_only', sd)][c]] for sd in seeds_}
            est, ci = boot(dd, lambda v: float(np.mean(v))); row += [round(est, 4), round(ci[0], 4), round(ci[1], 4)]
            if ci[0] > 0 or ci[1] < 0: txt.append(f'{c} {est:+.3f}')
        T6.append(row); print(f'{wl:12} significant changes: ' + (', '.join(txt) if txt else 'none'))


    # --- T7: is the joint-failure excess explained by a COMMON LOAD STATE?  stratify by the network-wide message rate in the +-0.5 s window around the decision
    print('\nT7  joint/independent ratio WITHIN strata of the local network health (leave-one-out primary-failure rate of the other messages within +-1 s); terciles; run-stratified expectation')
    T7 = []
    for wl in WLS[5:]:
        R = [x for x in recs if x['wl'] == wl and x['st'] == 'always_copy']
        if not R: continue
        by_run = collections.defaultdict(list)
        for x in R: by_run[x['seed']].append(x)
        for sd, L_ in by_run.items():
            L_.sort(key=lambda x: x['gen']); g = np.array([x['gen'] for x in L_]); f = np.array([x['pc'] != 'ok' for x in L_], float); cs = np.concatenate([[0], np.cumsum(f)])
            lo_ = np.searchsorted(g, g - 1.0, side='left'); hi_ = np.searchsorted(g, g + 1.0, side='right')
            for i, x in enumerate(L_):                       # leave-one-out primary-failure rate of all OTHER messages within +-1 s (network 'health' around this decision)
                nn = hi_[i] - lo_[i] - 1; x['win'] = float((cs[hi_[i]] - cs[lo_[i]] - f[i]) / nn) if nn > 0 else float('nan')
        allw = np.array([x['win'] for x in R if x['win'] == x['win']]); cuts = np.quantile(allw, [1 / 3, 2 / 3])
        for x in R: x['tier'] = int(np.searchsorted(cuts, x['win'], side='right')) if x['win'] == x['win'] else -1
        out_ = []
        for tier in range(3):
            o = e = n = 0
            cells = {}
            for sd, L_ in by_run.items():
                Q = [x for x in L_ if x['copy'] and x['tier'] == tier]
                if len(Q) < 5: continue
                pf = np.mean([x['pc'] != 'ok' for x in Q]); qf = np.mean([x['cc'] != 'ok' for x in Q])
                cells[sd] = (len(Q), sum(1 for x in Q if x['pc'] != 'ok' and x['cc'] != 'ok'), len(Q) * pf * qf, pf, qf)
            if not cells: continue
            o = sum(c[1] for c in cells.values()); e = sum(c[2] for c in cells.values()); n = sum(c[0] for c in cells.values())
            sdl = sorted(cells); bs = []
            for _ in range(1000):
                pk = [sdl[i] for i in rng.choice(len(sdl), len(sdl))]; bs.append(sum(cells[k][1] for k in pk) / max(sum(cells[k][2] for k in pk), 1e-9))
            pfm = np.mean([c[3] for c in cells.values()]); qfm = np.mean([c[4] for c in cells.values()])
            T7.append([wl, tier, round(float(cuts[0]) if tier == 0 else (float(cuts[1]) if tier == 1 else float(allw.max())), 3), n, round(pfm, 3), round(qfm, 3), round(o / max(e, 1e-9), 3), round(np.percentile(bs, 2.5), 3), round(np.percentile(bs, 97.5), 3)])
            print(f'{wl:12} health tercile {tier} (<= {T7[-1][2]:.2f})  n={n:6d}  P(primary fail) {pfm:.3f}  P(copy fail) {qfm:.3f}  joint/indep {o / max(e, 1e-9):.2f} [{np.percentile(bs, 2.5):.2f},{np.percentile(bs, 97.5):.2f}]')

    print('\nretry-limit-drop link distances (m) at drop time (quantiles 10/50/90) by workload:', {k: np.round(np.nanpercentile(v, [10, 50, 90]), 0).tolist() for k, v in dret.items() if v})
    for fn, hdr, rows_ in (('t1_primary_classes', ['workload'] + C.CAUSES, T1), ('t2_externality', ['workload', 'primary_only_ok', 'always_copy_primary_ok', 'diff', 'ci_lo', 'ci_hi'], T2),
                           ('t3_joint_vs_independent', ['workload', 'n_copied', 'p_copyfail_given_primaryfail', 'ci_lo', 'ci_hi', 'p_copyfail_given_primaryok', 'joint_over_indep', 'ci_lo', 'ci_hi'], T3),
                           ('t4_cause_pairs', ['workload', 'primary_cause', 'n'] + C.CAUSES, T4), ('t5_shared_resources', ['workload', 'stratum', 'n', 'p_copy_fail'], T5), ('t7_joint_by_load_tercile', ['workload', 'tercile', 'health_upper_bound', 'n', 'p_primary_fail', 'p_copy_fail', 'joint_over_indep', 'lo', 'hi'], T7), ('t6_cause_shift_with_copies', ['workload'] + sum([[c, 'lo', 'hi'] for c in C.CAUSES[1:]], []), T6)):
        with open(os.path.join(DOCS, f'17_exp2_{fn}{TAG}.csv'), 'w', newline='') as fh: w = csv.writer(fh); w.writerow(hdr); w.writerows(rows_)
    json.dump(dict(retry_dist={k: [float(x) for x in v] for k, v in dret.items()}), open(os.path.join(DOCS, f'17_exp2_retry_dist{TAG}.json'), 'w'))
if __name__ == '__main__': main(*(sys.argv[1:2] or ['cause']))
