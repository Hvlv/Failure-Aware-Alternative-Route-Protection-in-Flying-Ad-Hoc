"""Per-message trace report (docs/21): where do primary messages stop, does the LT flag see them, and why does the backup not help more.
Reads ONLY existing exploratory logs: runs/ns3_17_cause6 (DIAG FIT seeds 5001-5010, ORACLE information, workloads single/mf24/mf96, all six strategies).
No simulation is run; the final-evaluation seeds 1001-1030 are not touched (they kept no raw logs).
 python3 analysis_trace.py
"""
import sys, os, csv, collections
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import causes as C, pools
DOCS = os.path.join(os.path.dirname(__file__), '..', 'docs')
FAIL = ['lost_mobility', 'lost_routing', 'lost_noroute', 'lost_congestion', 'lost_interference', 'late_wait', 'late_net', 'lost_other']

def ontime(arr, gen): return bool(arr is not None and arr - gen <= C.D)

def load():
    recs = {}; traces = {}
    for s, rows, lg in C.load_cause_runs('cause6'):
        assert s['seed'] in pools.DIAG_FIT, 'only DIAG FIT seeds allowed'
        ev, P = C.parse(lg)
        for r in rows:
            e = ev.get(r['msg'], []); gen = r['gen']
            pc, pinfo = C.classify(e, 'primary', gen, P)
            cc = C.classify(e, 'copy', gen, P)[0] if r['copy'] else None
            hops_done = len({(x[2], x[4][0] if x[4] else None) for x in e if x[0] == 'ACKED' and x[3] == 0})
            Pn = [x for x in r['P'].split('-') if x] if r['P'] else []
            Bn = [x for x in r['B'].split('-') if x] if r['B'] else []
            key = (s['workload'], s['seed'], r['msg'])
            recs.setdefault(key, {})[s['strategy']] = dict(
                pc=pc, cc=cc, risk=bool(r['risk']), copy=bool(r['copy']), why=r['why'], hopsP=max(len(Pn) - 1, 0), hopsB=max(len(Bn) - 1, 0),
                hops_done=hops_done, p_ok=ontime(r['primary_arrival'], gen), c_ok=ontime(r['extra_arrival'], gen), any_ok=ontime(r['first_arrival'], gen),
                p_delay=(r['primary_arrival'] - gen) if r['primary_arrival'] is not None else None,
                c_delay=(r['extra_arrival'] - gen) if r['extra_arrival'] is not None else None, src=r['src'], AM=r['AM'], P=r['P'], B=r['B'])
            if s['strategy'] == 'primary_only' and s['workload'] == 'mf24' and s['seed'] == 5001:
                traces[r['msg']] = (gen, pc, [(x[0], round(x[1] - gen, 3), x[2], x[3], ' '.join(x[4])) for x in sorted(e, key=lambda y: y[1])][:30], r['src'], r['P'])
    return recs, traces

def pct(a, b): return round(a / b, 3) if b else None

def main():
    recs, traces = load()
    mism = sum(1 for v in recs.values() for x in v.values() if (x['pc'] == 'ok') != x['p_ok'])
    print('consistency: class ok vs on-time flag mismatches =', mism, 'of', sum(len(v) for v in recs.values()))
    WL = ['single', 'mf24', 'mf96']
    # T1 where primary messages stop (primary_only runs)
    T1 = []
    for w in WL + ['all']:
        R = [v['primary_only'] for k, v in recs.items() if (w == 'all' or k[0] == w) and 'primary_only' in v]
        F = [x for x in R if x['pc'] in FAIL and not x['p_ok']]
        row = [w, len(R), len(F), pct(len(F), len(R))]
        for c in FAIL: row.append(pct(sum(x['pc'] == c for x in F), len(F)))
        T1.append(row)
    h1 = ['workload', 'messages', 'failed', 'fail_rate'] + ['share_' + c for c in FAIL]
    # T2 where along the path (hops completed before it stopped), by cause, lost_* only
    T2 = []
    for c in ['lost_mobility', 'lost_routing', 'lost_noroute', 'lost_congestion', 'lost_interference', 'lost_other']:
        F = [v['primary_only'] for k, v in recs.items() if 'primary_only' in v and v['primary_only']['pc'] == c]
        if not F: continue
        T2.append([c, len(F), pct(sum(x['hops_done'] == 0 for x in F), len(F)), pct(sum(x['hops_done'] == 1 for x in F), len(F)),
                   pct(sum(x['hops_done'] == 2 for x in F), len(F)), pct(sum(x['hops_done'] >= 3 for x in F), len(F)),
                   round(float(np.mean([x['hopsP'] for x in F])), 2)])
    h2 = ['cause', 'n', 'stopped_before_any_hop', 'after_1_hop', 'after_2_hops', 'after_3plus_hops', 'mean_planned_hops']
    # T3 waterfall of primary_only failures: flagged by LT -> backup sent by LT -> rescued by LT ; and rescued by always_copy
    T3 = []
    for w in WL + ['all']:
        for c in FAIL + ['ALL_FAILURES']:
            rows = []
            for k, v in recs.items():
                if w != 'all' and k[0] != w: continue
                if not all(s in v for s in ('primary_only', 'lifetime_rule', 'always_copy')): continue
                po = v['primary_only']
                if po['p_ok']: continue
                if c != 'ALL_FAILURES' and po['pc'] != c: continue
                rows.append((po, v['lifetime_rule'], v['always_copy']))
            n = len(rows)
            if n < 5: continue
            flagged = sum(po['risk'] for po, lt, ac in rows)
            lt_sent = sum(lt['copy'] for po, lt, ac in rows)
            lt_resc = sum(lt['copy'] and lt['c_ok'] and not lt['p_ok'] for po, lt, ac in rows)
            lt_any = sum(lt['any_ok'] for po, lt, ac in rows)
            nc = [lt for po, lt, ac in rows if not lt['copy']]
            lt_nocopy_ok = pct(sum(x['any_ok'] for x in nc), len(nc))
            ac_sent = sum(ac['copy'] for po, lt, ac in rows)
            ac_resc = sum(ac['any_ok'] for po, lt, ac in rows)
            T3.append([w, c, n, pct(flagged, n), pct(lt_sent, n), pct(lt_any, n), lt_nocopy_ok, pct(ac_sent, n), pct(ac_resc, n)])
    h3 = ['workload', 'primary_failure_cause', 'n_failed_primary_only', 'LT_flagged', 'LT_sent_copy', 'LT_run_on_time', 'LT_run_on_time_when_no_copy_sent', 'AC_sent_copy', 'AC_run_on_time']
    # T4 switched vs not switched (LT runs, flagged messages): what happened to the primary and the copy
    T4 = []
    for w in WL + ['all']:
        L = [v['lifetime_rule'] for k, v in recs.items() if (w == 'all' or k[0] == w) and 'lifetime_rule' in v and v['lifetime_rule']['risk']]
        if not L: continue
        cp = [x for x in L if x['copy']]; nc = [x for x in L if not x['copy']]
        ok_rate = lambda A: pct(sum(x['any_ok'] for x in A), len(A))
        both = [x for x in cp if x['p_ok'] and x['c_ok']]
        resc = [x for x in cp if (not x['p_ok']) and x['c_ok']]
        cfail = [x for x in cp if not x['c_ok']]
        dl = [x['c_delay'] - x['p_delay'] for x in both if x['p_delay'] is not None and x['c_delay'] is not None]
        T4.append([w, len(L), len(cp), len(nc), ok_rate(cp), ok_rate(nc), pct(len(resc), len(cp)), pct(sum(x['p_ok'] for x in cp), len(cp)),
                   pct(len(cfail), len(cp)), round(float(np.median(dl)), 4) if dl else None])
    h4 = ['workload', 'flagged', 'copy_sent', 'no_copy', 'on_time_when_copied', 'on_time_when_not_copied', 'rescued_share_of_copies',
          'primary_would_have_been_ok_share', 'copy_failed_share', 'median_copy_minus_primary_delay_s_when_both_ok']
    # T5 why LT did not send a copy for flagged messages
    why = collections.Counter(); tot = 0
    for k, v in recs.items():
        if 'lifetime_rule' in v and v['lifetime_rule']['risk'] and not v['lifetime_rule']['copy']:
            why[v['lifetime_rule']['why']] += 1; tot += 1
    T5 = [[w, n, pct(n, tot)] for w, n in why.most_common()]
    h5 = ['reason', 'flagged_without_copy', 'share']
    # T6 example traces (mf24 seed 5001, primary_only): up to 2 per cause
    T6 = []; seen = collections.Counter()
    for m in sorted(traces):
        gen, pc, evs, src, P = traces[m]
        if pc == 'ok' or seen[pc] >= 2: continue
        seen[pc] += 1
        for et, t, node, cp_, rest in evs: T6.append(['mf24', 5001, m, pc, src, P, et, t, node, cp_, rest])
    h6 = ['workload', 'seed', 'msg', 'primary_outcome', 'source_node', 'planned_path', 'event', 't_since_generation_s', 'node', 'copy_flag', 'detail']

    # T7 failures at messages generated while NO geometric path source->gateway existed (planned path empty in the view graph): no copy can exist
    T7 = []
    for w in WL + ['all']:
        rows = [(v['primary_only'], v['always_copy']) for k, v in recs.items() if (w == 'all' or k[0] == w) and 'primary_only' in v and 'always_copy' in v and not v['primary_only']['p_ok']]
        if not rows: continue
        nop = [(po, ac) for po, ac in rows if po['hopsP'] == 0]; hasp = [(po, ac) for po, ac in rows if po['hopsP'] > 0]
        T7.append([w, len(rows), pct(len(nop), len(rows)), pct(sum(ac['any_ok'] for po, ac in nop), len(nop)), pct(sum(ac['any_ok'] for po, ac in hasp), len(hasp))])
    h7 = ['workload', 'primary_failures', 'share_without_any_path_in_view_graph', 'always_copy_on_time_in_that_group', 'always_copy_on_time_when_a_path_existed']
    outs = {'21_trace_t1_failure_mix.csv': (h1, T1), '21_trace_t2_stop_position.csv': (h2, T2), '21_trace_t3_waterfall.csv': (h3, T3),
            '21_trace_t4_switched_vs_not.csv': (h4, T4), '21_trace_t5_no_copy_reasons.csv': (h5, T5), '21_trace_t6_example_traces.csv': (h6, T6), '21_trace_t7_no_path_at_generation.csv': (h7, T7)}
    for f, (h, R) in outs.items():
        with open(os.path.join(DOCS, f), 'w', newline='') as fh:
            w_ = csv.writer(fh); w_.writerow(h); w_.writerows(R)
        print('\n' + f); print(','.join(h))
        for r in R[:40 if 't6' not in f else 3]: print(','.join(str(x) for x in r))
    return

if __name__ == '__main__':
    main()
