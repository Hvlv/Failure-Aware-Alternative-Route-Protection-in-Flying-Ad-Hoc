"""docs/17 paired analysis helpers.  Every comparison is PAIRED by seed (same mobility, same traffic); CI = 95% percentile bootstrap over seeds (2000 resamples)."""
import json, os, glob, collections, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); RUNS = os.path.join(HERE, '..', 'runs')
CLS = ('macctl', 'primary', 'aodv', 'arp', 'copy', 'bg', 'report', 'other')
rng = np.random.default_rng(20261214)
def load(name):
    out = []
    for f in sorted(glob.glob(os.path.join(RUNS, f'ns3_17_{name}', 'results.jsonl'))):
        out += [json.loads(l) for l in open(f)]
    return out
def run_metrics(d):
    s, rows = d['summary'], d['rows']; n = len(rows)
    ot = lambda r, k: r.get(k) is not None and r[k] - r['gen'] <= 2.0 + 1e-12
    m = dict(seed=s['seed'], wl=s['workload'], info=s['infomode'], st=s['strategy'], n=n,
             ontime=float(np.mean([ot(r, 'first_arrival') for r in rows])), prim_ot=float(np.mean([ot(r, 'primary_arrival') for r in rows])),
             copies=s['copies'] / n, copy_hops=sum(len([x for x in r['B'].split('-') if x]) - 1 for r in rows if r['copy']) / n,
             rescued=float(np.mean([ot(r, 'first_arrival') and not ot(r, 'primary_arrival') for r in rows])),
             spoiled=float(np.mean([ot(r, 'primary_arrival') and not ot(r, 'first_arrival') for r in rows])))   # primary would have been on time, first arrival wasn't (impossible by min(); kept as sanity = 0)
    for c in CLS: m['air_' + c] = s.get('air_' + c, 0.0); m['tx_' + c] = s.get('tx_' + c, 0)
    m['air_total'] = sum(m['air_' + c] for c in CLS); m['air_per_msg_ms'] = 1000 * m['air_total'] / n
    return m
def table(name):
    return [run_metrics(d) for d in load(name)]
def paired(M, wl, info, st, ref, key, ref_info=None, B=2000):
    """mean over seeds of (st - ref) for `key`, with CI.  ref_info allows pairing a local-info run with an oracle-info reference."""
    a = {m['seed']: m[key] for m in M if m['wl'] == wl and m['info'] == info and m['st'] == st}
    b = {m['seed']: m[key] for m in M if m['wl'] == wl and m['info'] == (ref_info or info) and m['st'] == ref}
    sd = sorted(set(a) & set(b))
    if len(sd) < 3: return None
    x = np.array([a[s] - b[s] for s in sd]); bs = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(B)]
    return float(x.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)), len(sd)
def mean(M, wl, info, st, key):
    v = [m[key] for m in M if m['wl'] == wl and m['info'] == info and m['st'] == st]
    return float(np.mean(v)) if v else float('nan')
