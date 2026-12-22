"""docs/17 experiment 2: per-message failure-cause attribution from the raw ns-3 logs (IPTX / TX / RX / MACDROP / POS events).

Outcome classes for one PATH of one message (primary = IP/UDP over AODV, copy = source-routed raw frames); deadline D = 2 s [LIT-like, fixed in docs/13]
  ok                       delivered within D
  late_wait                delivered after D; more than half of the delay elapsed before the first transmission left the source
                           (AODV route discovery / source queue)                                      -> DEADLINE EXPIRATION (route/source wait)
  late_net                 delivered after D; delay accumulated in the network (queueing, contention, MAC retransmissions)   -> DEADLINE EXPIRATION (network)
  lost_noroute             no hop of the packet was ever completed (never ACKed nor given up at the MAC: buffered by AODV / route discovery failed)
  lost_mobility            last event was a retry-limit MAC drop on a link whose endpoints were > R = 300 m apart, OR an IP-layer no-route drop at a node whose AODV next hop was > R away (link broken by motion)
  lost_interference        last MAC drop was a retry-limit drop on a link with endpoints <= R apart (collision / hidden terminal / receiver busy / fading)
  lost_congestion          last MAC drop was queue-lifetime expiry (500 ms) or enqueue failure at a full queue
  lost_routing             IP layer discarded it for lack of a valid route (no route / route error) while the AODV next hop was NOT out of range
  lost_other               last evidence is an ACK at a relay and nothing after it (relay never forwarded it: AODV buffer timeout, or still queued at run end)
Distances come from POS samples every 0.5 s, linearly interpolated (worst-case interpolation error ~ 20 m at 40 m/s).
"""
import gzip, json, os, collections, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); RUNS = os.path.join(HERE, '..', 'runs')
R_DEC = 300.0; D = 2.0; BG = 1_000_000
CAUSES = ['ok', 'late_wait', 'late_net', 'lost_noroute', 'lost_mobility', 'lost_interference', 'lost_congestion', 'lost_routing', 'lost_other']
def parse(path):
    ev = collections.defaultdict(list); pos = collections.defaultdict(list)
    for ln in gzip.open(path, 'rt'):
        f = ln.split(',')
        if f[0] == 'POS': pos[int(f[2])].append((float(f[1]), float(f[3]), float(f[4]), float(f[5]))); continue
        if len(f) < 6: continue
        try: mid = int(f[3])
        except ValueError: continue
        if mid >= BG: continue
        ev[mid].append((f[0], float(f[1]), int(f[2]), int(f[4]) if f[4] != '' else -1, [x.strip() for x in f[5:]]))
    P = {k: np.array(v) for k, v in pos.items()}
    return ev, P
def where(P, node, t):
    a = P[node]; return np.array([np.interp(t, a[:, 0], a[:, j]) for j in (1, 2, 3)])
def dist(P, u, v, t): return float(np.linalg.norm(where(P, u, t) - where(P, v, t)))
def classify(events, path, gen, P, dst=14):
    """events: list of (type,t,node,copy,rest) of ONE message; path 'primary' (copy 0, IP) or 'copy' (copy 1, raw).
    Per-hop evidence: ACKED (MAC delivered the frame hop u->v), MACDROP (frame given up: reason 2 retry limit, 1 queue lifetime, 0 enqueue),
    L3DROP (IP layer discarded it: reason 2 no route, 5 route error; rest = AODV next hop and route state of the discarding node)."""
    cp = 0 if path == 'primary' else 1
    deliver = 'IPDELIVER' if path == 'primary' else 'RAWDELIVER'
    E = [e for e in events if e[3] == cp]
    dl = [e for e in E if e[0] == deliver]
    hop = [e for e in E if e[0] in ('ACKED', 'MACDROP', 'L3DROP')]
    if dl:
        arr = min(e[1] for e in dl); dly = arr - gen
        if dly <= D + 1e-12: return 'ok', dict(delay=dly)
        src_ev = [e[1] for e in hop if e[0] in ('ACKED', 'MACDROP')]
        t0 = min(src_ev) if src_ev else arr          # time the FIRST hop was completed (ACKed or given up): everything before = source-side wait
        return ('late_wait' if (t0 - gen) > 0.5 * dly else 'late_net'), dict(delay=dly, wait0=t0 - gen)
    if not hop: return 'lost_noroute', {}
    e = max(hop, key=lambda x: x[1])
    if e[0] == 'ACKED' and len(e[4]) > 0:               # the receiving relay's IP layer drops BEFORE the sender's MAC trace reports the ACK: look for an L3DROP at the receiver around the ACK
        rxn = int(e[4][0]); l3 = [x for x in hop if x[0] == 'L3DROP' and x[2] == rxn and e[1] - 0.05 <= x[1] <= e[1] + 0.05]
        if l3: e = max(l3, key=lambda x: x[1])
    if e[0] == 'MACDROP':
        reason = int(e[4][0]); rxn = int(e[4][1]) if len(e[4]) > 1 else -1
        if reason == 2:
            if rxn >= 0 and P:
                d = dist(P, e[2], rxn, e[1]); return ('lost_mobility' if d > R_DEC else 'lost_interference'), dict(d=d, node=e[2], rx=rxn)
            return 'lost_interference', {}
        return 'lost_congestion', dict(node=e[2])
    if e[0] == 'L3DROP':
        nh = e[4][2] if len(e[4]) > 2 else '-'; st = e[4][3].strip() if len(e[4]) > 3 else '-'
        if nh.startswith('10.1.0.') and P:
            n = int(nh.split('.')[-1]) - 1
            if n != e[2] and dist(P, e[2], n, e[1]) > R_DEC: return 'lost_mobility', dict(via='routing', state=st)
        return 'lost_routing', dict(state=st)
    # last evidence: an ACK at a relay and nothing after it -> the relay's AODV had no valid route to forward (silent drop + RERR).  rest = [rxnode, nexthop, state]
    if path == 'primary' and len(e[4]) >= 3:
        rxn = int(e[4][0]); nh = e[4][1]; st = e[4][2]
        if nh.startswith('10.1.0.') and P:
            n = int(nh.split('.')[-1]) - 1
            if n != rxn and dist(P, rxn, n, e[1]) > R_DEC: return 'lost_mobility', dict(via='relay-route', state=st)
        return 'lost_routing', dict(state=st, via='relay-route')
    return 'lost_other', {}
def load_cause_runs(name='cause'):
    out = []
    for ln in open(os.path.join(RUNS, f'ns3_17_{name}', 'results.jsonl')):
        d = json.loads(ln); s = d['summary']
        lg = os.path.join(RUNS, f'ns3_17_{name}', 'raw', f"{name}_{s['workload']}_{s['infomode']}_s{s['seed']}_{s['strategy']}.log.gz")
        out.append((s, d['rows'], lg))
    return out
