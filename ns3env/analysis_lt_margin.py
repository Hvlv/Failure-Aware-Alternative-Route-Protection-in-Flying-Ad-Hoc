"""Offline replay (diagnostic, DIAG FIT seeds only; NOT a tuned rule): if the trigger were 'predicted primary lifetime LP < tau' instead of the pure
risk flag, how many copies would it spend and how many rescues would it catch?  Uses the always_copy runs (every candidate message is copied there).
 python3 analysis_lt_margin.py cause6"""
import sys, os, json, csv
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import pools
DOCS = os.path.join(os.path.dirname(__file__), '..', 'docs')
def main(names):
    rows = {}
    for nm in names:
        for ln in open(os.path.join(os.path.dirname(__file__), '..', 'runs', f'ns3_17_{nm}', 'results.jsonl')):
            d = json.loads(ln); s = d['summary']
            if s['strategy'] != 'always_copy': continue
            assert s['seed'] in pools.DIAG_FIT
            rows[(s['workload'], s['seed'])] = d['rows']
    out = []
    taus = [0.0, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 1e9]
    for wl in ['single', 'mf24', 'mf96', 'mf144']:
        R = [r for (w, sd), rr in rows.items() if w == wl for r in rr]
        if not R: continue
        n = len(R)
        cand = [r for r in R if r['copy']]
        ok = lambda r: r['primary_arrival'] is not None and r['primary_arrival'] - r['gen'] <= 2.0
        anyok = lambda r: r['first_arrival'] is not None and r['first_arrival'] - r['gen'] <= 2.0
        resc = lambda r: (not ok(r)) and anyok(r)
        tot = sum(resc(r) for r in cand) / n
        lt = [r for r in cand if r['risk']]
        out.append([wl, 'LT risk flag', round(len(lt) / n, 4), round(sum(resc(r) for r in lt) / n, 4), round(sum(resc(r) for r in lt) / max(len(lt), 1), 3), round(sum(resc(r) for r in lt) / max(tot * n, 1), 3)])
        for t in taus:
            sel = [r for r in cand if (r['risk'] or (r['LP'] == r['LP'] and r['LP'] < t))]
            out.append([wl, f'risk OR LP<{t:g}s' if t < 1e8 else 'always_copy', round(len(sel) / n, 4), round(sum(resc(r) for r in sel) / n, 4), round(sum(resc(r) for r in sel) / max(len(sel), 1), 3), round(sum(resc(r) for r in sel) / max(tot * n, 1), 3)])
    print('wl      trigger                 copies/msg  rescues/msg  P(rescue|copy)  share of oracle rescues caught')
    for r in out: print(f'{r[0]:7} {r[1]:22} {r[2]:10.4f} {r[3]:12.4f} {r[4]:14.3f} {r[5]:12.3f}')
    with open(os.path.join(DOCS, '17_lt_margin_replay.csv'), 'w', newline='') as fh: w = csv.writer(fh); w.writerow(['wl','trigger','copies_per_msg','rescues_per_msg','P_rescue_given_copy','share_oracle_rescues']); w.writerows(out)
if __name__ == '__main__': main(sys.argv[1:] or ['cause6', 'cause'])
