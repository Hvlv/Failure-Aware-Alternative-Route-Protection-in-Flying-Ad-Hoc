"""docs/18 calibration on FIT2 seeds ONLY (rule pre-declared in docs/18_design_predeclared.md section 5).  python3 fit18.py [fit2]
Writes ns3env/models18/lt2_cal.json and docs/18_fit2_*.csv"""
import sys, os, json, csv
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import pools
HERE = os.path.dirname(os.path.abspath(__file__)); DOCS = os.path.join(HERE, '..', 'docs')
D_ = 2.0
def load(name):
    out = []
    for ln in open(os.path.join(HERE, '..', 'runs', f'ns3_18_{name}', 'results.jsonl')):
        d = json.loads(ln); s = d['summary']; assert s['seed'] in pools.DIAG2_FIT; out.append((s, d['rows']))
    return out
def ok(r, k): return r[k] is not None and r[k] == r[k] and r[k] - r['gen'] <= D_
GRID = dict(E=[('w', 1.0), ('w', 2.0), ('w', 4.0)], Y=[('tau', 0.5), ('tau', 1.0), ('tau', 2.0), ('tau', 4.0)], O=[('tau', 0.5), ('tau', 1.0), ('tau', 2.0)])
def fires(r, f, par):
    if f == 'D': return r['f_up'] == 0
    if f == 'E': return min(r['f_since_rerr_gw'], r['f_since_leftup']) < par
    if f == 'Y': return r['f_up'] == 1 and r['f_age'] < par
    if f == 'O': return r['f_up'] == 1 and r['f_exp'] == r['f_exp'] and r['f_exp'] < par
def main(name='fit2'):
    runs = load(name); WL = ['mf24', 'mf96', 'mf144']
    def rows_of(st, wls=WL): return [r for s, rr in runs if s['strategy'] == st and s['workload'] in wls for r in rr]
    print('=== feature occurrence (primary_only runs, local info): share of messages with the feature, and P(primary misses deadline | feature)')
    P0 = rows_of('primary_only', WL + ['single']); tab0 = []
    def line(lab, sel):
        n = sum(sel); fail = np.mean([not ok(r, 'primary_arrival') for r, k in zip(P0, sel) if k]) if n else float('nan'); return [lab, n, round(n / len(P0), 4), round(fail, 3)]
    base_fail = np.mean([not ok(r, 'primary_arrival') for r in P0]); print(f'all messages n={len(P0)} P(primary miss)={base_fail:.3f}')
    tab0.append(['all', len(P0), 1.0, round(base_fail, 3)])
    for f, par in [('D', None)] + [(f, v) for f in GRID for _, v in GRID[f]]:
        sel = [bool(fires(r, f, par)) for r in P0]; l = line(f'{f}' + ('' if par is None else f'({par})'), sel); tab0.append(l); print(f'  {l[0]:8} n={l[1]:6d} share={l[2]:.4f}  P(primary miss | feature)={l[3]}')
    print('  already flagged by the original LT risk: share %.4f, P(primary miss | LT flag) %.3f; among NOT flagged P(primary miss)=%.3f' % (np.mean([r['risk'] for r in P0]), np.mean([not ok(r, 'primary_arrival') for r in P0 if r['risk']]), np.mean([not ok(r, 'primary_arrival') for r in P0 if not r['risk']])))
    # calibration: all-copy runs at theta=1
    A1 = rows_of('lt2:th1:all'); cand = [r for r in A1 if r['copy'] and not r['risk']]
    resc = lambda r: (not ok(r, 'primary_arrival')) and ok(r, 'extra_arrival')
    print(f'\n=== calibration set: {len(cand)} LT-unflagged messages with a feasible backup (theta=1, workloads {WL} pooled); base rescue rate {np.mean([resc(r) for r in cand]):.3f}')
    keep = {}; rows_c = []; base = float(np.mean([resc(r) for r in cand])); LIFT = 1.25
    for f in ['D', 'E', 'Y', 'O']:
        best = None; diag = None; any1 = False
        for par in ([None] if f == 'D' else [v for _, v in GRID[f]]):
            sel = [r for r in cand if fires(r, f, par)]; n = len(sel); nr = sum(resc(r) for r in sel); prec = nr / n if n else float('nan')
            qual1 = n >= 100 and prec >= 0.5                                   # rule 1 (docs/18 section 5, as first declared)
            qual = n >= 100 and prec >= LIFT * base                            # rule 2 = amendment A1 (docs/18 section 5b): marginal rescue rate >= 1.25 x the rescue rate of a randomly added copy
            rows_c.append([f, par, n, nr, round(prec, 3), round(prec / base, 3) if n else None, qual1, qual]); print(f'  {f} {par!s:5} flagged={n:5d} rescues={nr:5d} marginal precision={prec:.3f} lift={prec / base if n else float("nan"):.2f} rule1={"Y" if qual1 else "-"} rule2={"Y" if qual else "-"}')
            if qual and (best is None or nr > best[1]): best = (par, nr, prec, n)
            if n >= 100 and (diag is None or prec > diag[2]): diag = (par, nr, prec, n)
            any1 = any1 or qual1
        key = {'E': 'w', 'Y': 'tau', 'O': 'tau'}.get(f)
        pick = best or diag
        keep[f] = dict(keep=best is not None, rule1_would_keep=any1, **({key: pick[0]} if (pick is not None and key) else {}), rescues=(pick[1] if pick else 0), precision=(round(pick[2], 3) if pick else None), flagged=(pick[3] if pick else 0))
    print('kept (rule 2):', {k: v for k, v in keep.items() if v['keep']} or 'NO FEATURE QUALIFIES', '| kept under rule 1:', [k for k, v in keep.items() if v['rule1_would_keep']] or 'none')
    cal = dict(features=keep, rand={}, fit_pool='DIAG2_FIT 5031-5040', rule='docs/18 section 5')
    # random-control probabilities: extra copies per message of T at theta 1 and 0, expressed per LT-unflagged candidate message, per workload
    cal_tmp = cal
    for key, st in [('1', 'lt2:th1:all'), ('2', 'lt2:th0:all')]:
        cal['rand'][key] = {}
        for wl in WL + ['single']:
            R = rows_of(st, [wl]); c_ = [r for r in R if r['copy'] and not r['risk']]
            if not c_: cal['rand'][key][wl] = 0.0; continue
            fired = [any(fires(r, f, keep[f].get({'E': 'w', 'Y': 'tau', 'O': 'tau'}.get(f))) for f in keep if keep[f]['keep']) for r in c_]      # T = kept features
            cal['rand'][key][wl] = round(float(np.mean(fired)), 4)
    print('random-control probabilities (share of LT-unflagged candidate messages the trigger T adds):', cal['rand'])
    os.makedirs(os.path.join(HERE, 'models18'), exist_ok=True); json.dump(cal, open(os.path.join(HERE, 'models18', 'lt2_cal.json'), 'w'), indent=1)
    # theta counterfactual: theta=0 all-copy run, candidates grouped by A_M
    print('\n=== theta_M counterfactual (theta=0 all-copy run, LT-risk-flagged messages that have a feasible backup): rescue rate by A_M of the best backup')
    A0 = [r for r in rows_of('lt2:th0:all') if r['copy'] and r['risk']]; tabt = []
    for lo, hi in [(0, 0.5), (0.5, 1.0), (1.0, 2.0), (2.0, 4.0), (4.0, 1e9)]:
        g = [r for r in A0 if lo <= r['AM'] < hi]
        if g: tabt.append(['flagged', lo, hi, len(g), round(np.mean([ok(r, 'extra_arrival') for r in g]), 3), round(np.mean([resc(r) for r in g]), 3), round(np.mean([not ok(r, 'primary_arrival') for r in g]), 3)]); print(f'  A_M in [{lo},{hi}): n={len(g):5d} copy on time={tabt[-1][4]:.3f} rescue={tabt[-1][5]:.3f} primary missed={tabt[-1][6]:.3f}')
    tot_f = sum(1 for s, rr in runs if s['strategy'] == 'lifetime_rule' and s['workload'] in WL for r in rr if r['risk'])
    print(f'  (LT-flagged messages in the lifetime_rule runs: {tot_f}; those with best A_M < 1 s are the ones the 1 s gate rejects)')
    for fn, hdr, rows in [('18_fit2_feature_occurrence', ['feature', 'n', 'share', 'p_primary_miss'], tab0), ('18_fit2_calibration', ['feature', 'param', 'flagged', 'rescues', 'marginal_precision', 'lift_vs_random_copy', 'qualifies_rule1', 'qualifies_rule2'], rows_c), ('18_fit2_theta_counterfactual', ['group', 'AM_lo', 'AM_hi', 'n', 'copy_on_time', 'rescue', 'primary_missed'], tabt)]:
        with open(os.path.join(DOCS, fn + '.csv'), 'w', newline='') as fh: w = csv.writer(fh); w.writerow(hdr); w.writerows(rows)
def rand_b(name='fit2'):
    """Amendment A3: matched random-control probabilities from the T variants' OWN FIT2 runs."""
    runs = load(name); cal = json.load(open(os.path.join(HERE, 'models18', 'lt2_cal.json'))); cal['rand']['1b'] = {}; cal['rand']['2b'] = {}
    for key, st_t, st_all in [('1b', 'lt2:th1:T', 'lt2:th1:all'), ('2b', 'lt2:th0:T', 'lt2:th0:all')]:
        for wl in ['mf24', 'mf96', 'mf144', 'single']:
            T = [r for s, rr in runs if s['strategy'] == st_t and s['workload'] == wl for r in rr]; Al = [r for s, rr in runs if s['strategy'] == st_all and s['workload'] == wl for r in rr]
            if not T or not Al: continue
            extra = sum(bool(r.get('extra_trig')) for r in T) / len(T); cand = sum(1 for r in Al if r['copy'] and not r['risk']) / len(Al)
            cal['rand'][key][wl] = round(extra / cand, 4); print(f'{key} {wl}: extra copies/msg of {st_t} {extra:.4f}; LT-unflagged candidate share {cand:.4f} -> p = {extra / cand:.4f}')
    json.dump(cal, open(os.path.join(HERE, 'models18', 'lt2_cal.json'), 'w'), indent=1)
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'rand_b': rand_b()
    else: main(*sys.argv[1:])
