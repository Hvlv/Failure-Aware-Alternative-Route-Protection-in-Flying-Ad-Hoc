"""LT diagnosis (docs/17 follow-up): why does the lifetime rule not capture more of the available gain?
Uses ONLY the DIAG FIT seeds (5001-5010) cause runs: primary_only + always_copy, oracle info, with per-message failure-cause labels.
 python3 analysis_lt.py cause"""
import sys, os, collections, json, csv
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import causes as C, pools
DOCS = os.path.join(os.path.dirname(__file__), '..', 'docs')
def main(name='cause'):
    runs = C.load_cause_runs(name); recs = []
    for s, rows, lg in runs:
        assert s['seed'] in pools.DIAG_FIT
        ev, P = C.parse(lg)
        for r in rows:
            e = ev.get(r['msg'], []); gen = r['gen']
            pc, _ = C.classify(e, 'primary', gen, P)
            cc, _ = C.classify(e, 'copy', gen, P) if r['copy'] else (None, {})
            Pn = [x for x in r['P'].split('-') if x] if r['P'] else []; Bn = [x for x in r['B'].split('-') if x] if r['B'] else []
            recs.append(dict(wl=s['workload'], st=s['strategy'], seed=s['seed'], msg=r['msg'], pc=pc, cc=cc, risk=bool(r['risk']), copy=bool(r['copy']),
                             cand=bool(Bn), hopsP=len(Pn)-1, hopsB=len(Bn)-1, LP=r['LP'], LB=r['LB'], AM=r['AM'],
                             shared=len(set(Pn[1:-1]) & set(Bn[1:-1])) if (Pn and Bn) else -1,
                             p_ok=bool(r['primary_arrival'] is not None and r['primary_arrival']-r['gen'] <= 2.0),
                             any_ok=bool(r['first_arrival'] is not None and r['first_arrival']-r['gen'] <= 2.0)))
    out = {}
    print('\nL1  recall/precision of the LT risk flag against what actually happens to the primary (primary_only runs)')
    print('wl         n_msg  fail_rate  flagged  recall(fail flagged)  precision(flagged fail)  fail_share_with_candidate')
    L1 = []
    for wl in ['single', 'mf24', 'mf96', 'mf144']:
        R = [x for x in recs if x['wl'] == wl and x['st'] == 'primary_only']
        if not R: continue
        fail = np.array([not x['p_ok'] for x in R]); flag = np.array([x['risk'] for x in R]); cand = np.array([x['cand'] for x in R])
        rec = (fail & flag).sum() / max(fail.sum(), 1); prec = (fail & flag).sum() / max(flag.sum(), 1)
        row = [wl, len(R), round(fail.mean(), 3), round(flag.mean(), 3), round(rec, 3), round(prec, 3), round((fail & cand).sum() / max(fail.sum(), 1), 3)]
        L1.append(row); print(f'{wl:10} {row[1]:6d} {row[2]:9.3f} {row[3]:8.3f} {row[4]:20.3f} {row[5]:23.3f} {row[6]:26.3f}')
    print('\nL2  recall of the LT flag BY failure cause of the primary (share of failures of that cause that LT flagged)')
    cls = ['lost_mobility', 'lost_noroute', 'lost_routing', 'lost_congestion', 'lost_interference', 'late_wait', 'late_net']
    print('wl        ' + ' '.join(f'{c[5:14]:>13}' for c in cls)); L2 = []
    for wl in ['single', 'mf24', 'mf96', 'mf144']:
        R = [x for x in recs if x['wl'] == wl and x['st'] == 'primary_only']
        row = []
        for c in cls:
            k = [x for x in R if x['pc'] == c]
            row.append((np.mean([x['risk'] for x in k]) if k else float('nan'), len(k)))
        L2.append([wl] + [f'{a:.3f}({n})' for a, n in row]); print(f'{wl:10}' + ' '.join(f'{a:7.3f}({n:3d})' for a, n in row))
    print('\nL3  where the always_copy gain comes from: rescued messages (primary late/lost, any copy on time) split by LT flag and by primary failure cause')
    L3 = []
    for wl in ['single', 'mf24', 'mf96', 'mf144']:
        R = [x for x in recs if x['wl'] == wl and x['st'] == 'always_copy' and x['copy']]
        resc = [x for x in R if (not x['p_ok']) and x['any_ok']]
        if not resc: continue
        n = len(resc); fl = np.mean([x['risk'] for x in resc])
        byc = collections.Counter(x['pc'] for x in resc)
        row = [wl, len(R), n, round(fl, 3)] + [round(byc.get(c, 0) / n, 3) for c in cls]
        L3.append(row); print(f'{wl:8} copies={len(R):5d} rescued={n:4d}  share_flagged_by_LT={fl:.3f}  ' + ' '.join(f'{c[5:12]}={byc.get(c,0)/n:.2f}' for c in cls))
    print('\nL4  path properties: flagged vs unflagged primaries (primary_only) and rescued vs not (always_copy): hops, lifetime of primary (LP), backup (LB), shared relays')
    L4 = []
    for wl in ['single', 'mf24', 'mf96', 'mf144']:
        for tag, sel in [('flagged', lambda x: x['risk']), ('unflagged_fail', lambda x: (not x['risk']) and not x['p_ok']), ('unflagged_ok', lambda x: (not x['risk']) and x['p_ok'])]:
            k = [x for x in recs if x['wl'] == wl and x['st'] == 'primary_only' and sel(x)]
            if not k: continue
            lp = [x['LP'] for x in k if x['LP'] == x['LP']]
            row = [wl, tag, len(k), round(np.mean([x['hopsP'] for x in k]), 2), round(float(np.median(lp)), 2) if lp else None, round(np.mean([x['cand'] for x in k]), 3)]
            L4.append(row); print(f'{wl:8} {tag:15} n={len(k):5d} hopsP={row[3]:5.2f} medLP={row[4]} has_backup_candidate={row[5]}')
    print('\nL5  ceiling, per message, from the always_copy runs (every message with a feasible backup is copied there): rescue = primary missed deadline AND a copy arrived on time')
    L5 = []
    for wl in ['single', 'mf24', 'mf96', 'mf144']:
        ac = [x for x in recs if x['wl'] == wl and x['st'] == 'always_copy']; po = [x for x in recs if x['wl'] == wl and x['st'] == 'primary_only']
        if not ac: continue
        n = len(ac); cp = [x for x in ac if x['copy']]; resc = [x for x in cp if (not x['p_ok']) and x['any_ok']]
        pf_cand = [x for x in cp if not x['p_ok']]
        row = [wl, n, round(len(cp)/n, 3), round(len(resc)/n, 4), round(sum(x['risk'] for x in resc)/n, 4), round(len(resc)/max(len(pf_cand), 1), 3),
               round(np.mean([x['any_ok'] for x in ac]) - np.mean([x['any_ok'] for x in po]), 4) if po else None]
        L5.append(row); print(f'{wl:8} candidates={row[2]:.3f}/msg  oracle-rescue(gain)={row[3]:+.4f}  of which LT-flagged={row[4]:+.4f}  P(rescue|primary failed,candidate)={row[5]:.3f}  net always_copy vs primary_only={row[6]}')
    for fn, hdr, rows in [('lt_l1', ['wl','n','fail_rate','flagged','recall','precision','fail_share_with_candidate'], L1), ('lt_l2', ['wl']+cls, L2), ('lt_l3', ['wl','copies','rescued','share_flagged']+cls, L3), ('lt_l4', ['wl','group','n','hopsP','medLP','has_backup'], L4), ('lt_l5', ['wl','n','cand_per_msg','oracle_rescue','of_which_LT_flagged','P_rescue_given_fail_cand','net_always_copy_gain'], L5)]:
        with open(os.path.join(DOCS, f'17_{fn}.csv'), 'w', newline='') as fh: w = csv.writer(fh); w.writerow(hdr); w.writerows(rows)
if __name__ == '__main__': main(*sys.argv[1:])
