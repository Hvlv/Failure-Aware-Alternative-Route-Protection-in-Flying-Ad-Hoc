"""docs/21 part 2: why do AODV entries fail at relays / at the source, and is the network physically connected when they do?
Exploratory, descriptive. Reads ONLY stored raw logs of runs/ns3_17_cause6 (DIAG FIT seeds 5001-5010, primary_only runs).  No simulation.
 python3 analysis_relay21.py
Definitions
  physical path  = a chain of nodes whose consecutive distances are <= R = 300 m at the given instant (interpolated POS samples), source -> gateway 14.
  physical path at gen / at drop = tested at the message's generation time / at the time of the drop, from the discarding node.
  route seen valid  = the discarding relay had a MAC-acknowledged transmission of ANY foreground message in the previous w seconds (so it had a working route entry recently).
"""
import sys, os, csv, collections
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import causes as C, pools
DOCS = os.path.join(os.path.dirname(__file__), '..', 'docs')
GW = 14

def connected(P, src, t, nodes, R=C.R_DEC):
    pts = {n: C.where(P, n, t) for n in nodes}
    seen = {src}; q = [src]
    while q:
        u = q.pop()
        for v in nodes:
            if v not in seen and np.linalg.norm(pts[u] - pts[v]) <= R: seen.add(v); q.append(v)
    return GW in seen

def pct(a, b): return round(a / b, 3) if b else None

def main():
    rows_out = []
    for s, rows, lg in C.load_cause_runs('cause6'):
        if s['strategy'] != 'primary_only': continue
        assert s['seed'] in pools.DIAG_FIT
        ev, P = C.parse(lg); nodes = sorted(P)
        acks = collections.defaultdict(list)       # node -> times of MAC-acked transmissions (any foreground message, primary path)
        for m, e in ev.items():
            for x in e:
                if x[0] == 'ACKED' and x[3] == 0: acks[x[2]].append(x[1])
        for k in acks: acks[k].sort()
        for r in rows:
            e = ev.get(r['msg'], []); gen = r['gen']
            pc, info = C.classify(e, 'primary', gen, P)
            if pc == 'ok': continue
            rec = dict(wl=s['workload'], seed=s['seed'], msg=r['msg'], cls=pc, src=r['src'], gen=gen)
            rec['phys_gen'] = connected(P, r['src'], gen, nodes)
            rec['phys_gen_win'] = any(connected(P, r['src'], gen + dt, nodes) for dt in (0.0, 0.5, 1.0, 1.5, 2.0))   # a path existed at some instant inside the deadline
            if pc == 'lost_routing':
                hop = [x for x in e if x[3] == 0 and x[0] in ('L3DROP',)]
                drops = sorted(hop, key=lambda x: x[1])
                last = None
                if drops: last = drops[-1]
                else:
                    ack = sorted([x for x in e if x[3] == 0 and x[0] == 'ACKED'], key=lambda x: x[1])
                    if ack and len(ack[-1][4]) >= 3: last = ack[-1]
                if last is not None:
                    node = int(last[4][0]) if last[0] == 'ACKED' else last[2]
                    t = last[1]; st = (last[4][3].strip() if last[0] == 'L3DROP' and len(last[4]) > 3 else (last[4][2] if len(last[4]) > 2 else '-'))
                    rec.update(drop_node=node, drop_t=t - gen, state=st, phys_drop=connected(P, node, t, nodes))
                    a = acks.get(node, [])
                    prev = [x for x in a if t - 5.0 <= x < t - 0.0]
                    rec['relay_seen_ok_5s'] = bool(prev)
                    rec['relay_seen_ok_1s'] = any(t - 1.0 <= x < t for x in a)
            rows_out.append(rec)
    # tables
    O = []
    for wl in ['single', 'mf24', 'mf96', 'all']:
        R = [x for x in rows_out if wl == 'all' or x['wl'] == wl]
        for c in ['lost_noroute', 'lost_routing', 'lost_mobility', 'late_wait']:
            A = [x for x in R if x['cls'] == c]
            if not A: continue
            O.append([wl, c, len(A), pct(sum(x['phys_gen'] for x in A), len(A)), pct(sum(x['phys_gen_win'] for x in A), len(A))])
    h1 = ['workload', 'cause', 'n', 'physical_path_at_generation', 'physical_path_at_some_instant_within_deadline']
    S = collections.Counter(); T2 = []
    for wl in ['single', 'mf24', 'mf96', 'all']:
        A = [x for x in rows_out if (wl == 'all' or x['wl'] == wl) and x['cls'] == 'lost_routing' and 'state' in x]
        if not A: continue
        st = collections.Counter(x['state'] for x in A)
        T2.append([wl, len(A), pct(st.get('IN_SEARCH', 0), len(A)), pct(st.get('DOWN', 0), len(A)), pct(st.get('UP', 0), len(A)),
                   pct(sum(v for k, v in st.items() if k not in ('IN_SEARCH', 'DOWN', 'UP')), len(A)),
                   pct(sum(x['phys_drop'] for x in A), len(A)), pct(sum(x['relay_seen_ok_1s'] for x in A), len(A)), pct(sum(x['relay_seen_ok_5s'] for x in A), len(A)),
                   round(float(np.median([x['drop_t'] for x in A])), 3)])
    h2 = ['workload', 'n_routing_failures_with_drop_evidence', 'state_IN_SEARCH', 'state_DOWN', 'state_UP', 'state_other', 'physical_path_from_relay_to_gateway_at_drop',
          'relay_forwarded_ok_in_previous_1s', 'relay_forwarded_ok_in_previous_5s', 'median_drop_time_after_generation_s']
    for f, (h, R) in {'21_relay_t1_physical_connectivity.csv': (h1, O), '21_relay_t2_relay_state_at_drop.csv': (h2, T2)}.items():
        with open(os.path.join(DOCS, f), 'w', newline='') as fh:
            w = csv.writer(fh); w.writerow(h); w.writerows(R)
        print('\n' + f); print(','.join(h))
        for r in R: print(','.join(str(x) for x in r))
    allst = collections.Counter(x['state'] for x in rows_out if x['cls'] == 'lost_routing' and 'state' in x); print('\nstates:', dict(allst))
if __name__ == '__main__':
    main()
