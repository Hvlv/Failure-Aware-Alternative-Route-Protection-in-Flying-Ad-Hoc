"""Path-level comparison of the six strategies on the DIAG FIT seeds (docs/17 follow-up).
All strategies share the same risk trigger, so on a flagged message they differ only in WHICH backup (or replacement) path they pick.
 python3 analysis_paths.py cause6"""
import sys, os, collections, csv
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import causes as C, pools
DOCS = os.path.join(os.path.dirname(__file__), '..', 'docs')
ST = ['primary_only', 'lifetime_rule', 'always_copy', 'no_shared_relays', 'spatial_sep', 'better_single']
def seedboot(by_seed, B=2000, rng=np.random.default_rng(5)):
    ks = sorted(by_seed); v = np.array([by_seed[k] for k in ks]); 
    m = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(B)]
    return v.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)
def main(name='cause6'):
    recs = []
    for s, rows, lg in C.load_cause_runs(name):
        assert s['seed'] in pools.DIAG_FIT
        ev, P = C.parse(lg)
        for r in rows:
            e = ev.get(r['msg'], []); gen = r['gen']
            pc, _ = C.classify(e, 'primary', gen, P); cc, _ = C.classify(e, 'copy', gen, P) if r['copy'] else (None, {})
            Pn = [x for x in r['P'].split('-') if x] if r['P'] else []; Bn = [x for x in r['B'].split('-') if x] if r['B'] else []
            recs.append(dict(wl=s['workload'], st=s['strategy'], seed=s['seed'], msg=r['msg'], pc=pc, cc=cc, risk=bool(r['risk']), copy=bool(r['copy']), repl=bool(r.get('replaced')),
                cand=bool(Bn), hopsP=len(Pn)-1, hopsB=len(Bn)-1, AM=r['AM'], LB=r['LB'], LP=r['LP'],
                shared=len(set(Pn[1:-1]) & set(Bn[1:-1])) if (Pn and Bn) else -1,
                p_ok=bool(r['primary_arrival'] is not None and r['primary_arrival']-r['gen'] <= 2.0),
                any_ok=bool(r['first_arrival'] is not None and r['first_arrival']-r['gen'] <= 2.0),
                c_ok=bool(r['extra_arrival'] is not None and r['extra_arrival']-r['gen'] <= 2.0)))
    WL = [w for w in ['single', 'mf24', 'mf96'] if any(x['wl'] == w for x in recs)]
    by = {(w, s): [x for x in recs if x['wl'] == w and x['st'] == s] for w in WL for s in ST}
    print('\nP1  all messages: on-time gain vs primary_only (seed-paired, 95% CI over seeds) and copies/message, with the share of the always_copy gain that each strategy captures')
    P1 = []
    for w in WL:
        base = collections.defaultdict(list)
        for x in by[(w, 'primary_only')]: base[x['seed']].append(x['any_ok'])
        bm = {k: np.mean(v) for k, v in base.items()}
        gac = None
        for s in ST:
            R = by[(w, s)]
            if not R: continue
            sd = collections.defaultdict(list)
            for x in R: sd[x['seed']].append(x['any_ok'])
            g = {k: np.mean(v) - bm[k] for k, v in sd.items()}
            m, lo, hi = seedboot(g); cp = np.mean([x['copy'] for x in R])
            if s == 'always_copy': gac = m
            P1.append([w, s, round(m, 4), round(lo, 4), round(hi, 4), round(cp, 4)])
        for r in P1:
            if r[0] == w: r.append(round(r[2] / gac, 3) if gac else None)
    for r in P1: print(f'{r[0]:7} {r[1]:17} gain {r[2]:+.4f} [{r[3]:+.4f},{r[4]:+.4f}]  copies/msg {r[5]:.3f}  share of always_copy gain {r[6]}')
    print('\nP2  flagged messages (identical trigger for all strategies except always_copy): backup/replacement properties and what happened to it')
    P2 = []
    for w in WL:
        for s in ST[1:]:
            R = [x for x in by[(w, s)] if x['risk']]; C_ = [x for x in R if x['copy']]
            if not R: continue
            fl_po = [x for x in by[(w, 'primary_only')] if x['risk']]
            row = [w, s, len(R), round(len(C_)/len(R), 3), round(np.mean([x['hopsB'] for x in C_]), 2) if C_ else None,
                   round(np.nanmean([x['AM'] for x in C_]), 2) if C_ else None, round(np.mean([x['shared'] > 0 for x in C_]), 3) if C_ else None,
                   round(np.mean([x['c_ok'] for x in C_]), 3) if C_ else None, round(np.mean([x['any_ok'] for x in R]), 3), round(np.mean([x['any_ok'] for x in fl_po]), 3)]
            P2.append(row); print(f'{w:7} {s:17} flagged={row[2]:5d} copied={row[3]:.3f} hopsB={row[4]} A_M={row[5]} shared>0={row[6]} copy_on_time={row[7]}  flagged_ontime={row[8]} (primary_only on the same flagged msgs {row[9]})')
    print('\nP3  why chosen backups fail: cause class of the copy (or of the replacement) among copies that did not arrive on time')
    P3 = []
    cls = ['lost_noroute', 'lost_mobility', 'lost_interference', 'lost_congestion', 'lost_routing', 'late_wait', 'late_net', 'lost_other']
    for w in WL:
        for s in ST[1:]:
            C_ = [x for x in by[(w, s)] if x['copy'] and not x['c_ok'] and x['cc']]
            if len(C_) < 5: continue
            cnt = collections.Counter(x['cc'] for x in C_); P3.append([w, s, len(C_)] + [round(cnt.get(c, 0)/len(C_), 3) for c in cls])
            print(f'{w:7} {s:17} failed_copies={len(C_):5d} ' + ' '.join(f'{c[5:11]}={cnt.get(c,0)/len(C_):.2f}' for c in cls))
    print('\nP4  head-to-head on messages flagged and copied by BOTH LT and the other strategy (same seed+message): copy outcomes, LT_only = LT copy on time and other not')
    P4 = []
    for w in WL:
        L = {(x['seed'], x['msg']): x for x in by[(w, 'lifetime_rule')] if x['copy']}
        for s in ['no_shared_relays', 'spatial_sep', 'better_single', 'always_copy']:
            O = {(x['seed'], x['msg']): x for x in by[(w, s)] if x['copy']}
            k = set(L) & set(O)
            if not k: continue
            lt_only = sum(L[i]['any_ok'] and not O[i]['any_ok'] for i in k); ot_only = sum(O[i]['any_ok'] and not L[i]['any_ok'] for i in k)
            same_path = np.mean([L[i]['hopsB'] == O[i]['hopsB'] and L[i]['shared'] == O[i]['shared'] for i in k])
            P4.append([w, s, len(k), lt_only, ot_only, round(np.mean([L[i]['any_ok'] for i in k]), 3), round(np.mean([O[i]['any_ok'] for i in k]), 3), round(same_path, 3)])
            print(f'{w:7} vs {s:17} common={len(k):5d} LT_only_ontime={lt_only:4d} other_only_ontime={ot_only:4d} ontime LT {P4[-1][5]} other {P4[-1][6]}  same-hops&sharing {P4[-1][7]}')
    print('\nP5  does sharing relays with the primary hurt LT?  LT copy on-time rate by number of shared relays (flagged, copied)')
    P5 = []
    for w in WL:
        R = [x for x in by[(w, 'lifetime_rule')] if x['copy']]
        for lab, f in [('0 shared', lambda x: x['shared'] == 0), ('>=1 shared', lambda x: x['shared'] >= 1)]:
            k = [x for x in R if f(x)]
            if k: P5.append([w, lab, len(k), round(np.mean([x['c_ok'] for x in k]), 3), round(np.mean([x['any_ok'] for x in k]), 3)]); print(f'{w:7} {lab:11} n={len(k):5d} copy_on_time={P5[-1][3]} message_on_time={P5[-1][4]}')
    for fn, hdr, rows in [('paths_p1', ['wl','strategy','gain','lo','hi','copies_per_msg','share_of_AC_gain'], P1), ('paths_p2', ['wl','strategy','flagged','copied','hopsB','A_M','shared_gt0','copy_on_time','flagged_ontime','flagged_ontime_primary_only'], P2),
                          ('paths_p3', ['wl','strategy','failed_copies']+cls, P3), ('paths_p4', ['wl','vs','common','LT_only','other_only','LT_ontime','other_ontime','same_path'], P4), ('paths_p5', ['wl','group','n','copy_on_time','msg_on_time'], P5)]:
        with open(os.path.join(DOCS, f'17_{fn}.csv'), 'w', newline='') as fh: w_ = csv.writer(fh); w_.writerow(hdr); w_.writerows(rows)
if __name__ == '__main__': main(*sys.argv[1:])
