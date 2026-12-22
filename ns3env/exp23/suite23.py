"""docs/23 suite: primary_only runs with read-only MAC/queue/channel instrumentation (exp23/fanet_ns3.hpp) for delay-predictor validation.
Job = (seed, workload, scenario, period).  Output: runs/ns3_23_<name>/results.jsonl (summary + per-message rows incl. the ORIGINAL predictor's inputs/outputs P, TP, qHat)
and raw/<tag>_s<seed>_primary_only.{log,mp}.gz (per-hop IP trace + per-MPDU service records + 0.1 s node snapshots).
Scenarios:  base | zone8 (localized congestion, docs/22) | hm (high mobility: speeds 30-60 m/s instead of 10-40) | hl1 / nohello (AODV timer scenarios of docs/22, used for routing-failure / route-discovery delays)"""
import sys, os, json, argparse, multiprocessing as mp
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, '..'))
RUNS = os.path.join(H, '..', '..', 'runs')
SIM_MF = 30.0
WORKLOADS = {'mf24': dict(mf=dict(rate=24, flows=8, T=SIM_MF)), 'mf96': dict(mf=dict(rate=96, flows=12, T=SIM_MF))}
def scn_kw(scn):
    from ns import ns
    if scn in ('base',): return {}
    if scn == 'zone8': return dict(r=8, bg_mode='zone')
    if scn == 'hm': return dict(bkw=dict(speedMin=30.0, speedMax=60.0))
    if scn == 'hl1': return dict(aodv={'AllowedHelloLoss': ns.UintegerValue(1), 'ActiveRouteTimeout': ns.TimeValue(ns.Seconds(1.0))})
    if scn == 'nohello': return dict(aodv={'EnableHello': ns.BooleanValue(False)})
    raise ValueError(scn)
def worker(args):
    jobs, out, name = args
    import strat23 as S
    for (seed, wl, scn, per) in jobs:
        INFO = dict(period=per, size=48, sigma_pos=3.0)
        kw = dict(WORKLOADS[wl]); kw.update(scn_kw(scn))
        tag = f"{name}_{wl}_{scn}_p{per:g}"
        summ, rows = S.run_one(seed, 'primary_only', info=INFO, air=True, trace=True, mp=True, logdir=os.path.join(os.path.dirname(out), 'raw'), tag=tag, **kw)
        summ.update(workload=wl, scenario=scn, period=per)
        with open(out, 'a') as fh: fh.write(json.dumps(dict(summary=summ, rows=rows)) + "\n")
def prange(s):
    o = []
    for p in str(s).split(","):
        if "-" in p: a, b = p.split("-"); o += list(range(int(a), int(b) + 1))
        else: o.append(int(p))
    return o
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--name", required=True); ap.add_argument("--seeds", required=True); ap.add_argument("--jobs", required=True, help="workload:scenario:period,... e.g. mf24:base:2,mf96:base:2"); ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    import pools23; seeds = prange(a.seeds); pools23.check(seeds)
    d = os.path.join(RUNS, f"ns3_23_{a.name}"); os.makedirs(d, exist_ok=True); os.makedirs(os.path.join(d, 'raw'), exist_ok=True)
    done = set()
    for f in [os.path.join(d, x) for x in os.listdir(d) if x.endswith('.jsonl')]:
        for ln in open(f):
            try: s = json.loads(ln)['summary']; done.add((s['seed'], s['workload'], s['scenario'], float(s['period'])))
            except Exception: pass
    specs = [(j.split(':')[0], j.split(':')[1], float(j.split(':')[2])) for j in a.jobs.split(",")]
    jobs = [(s, wl, sc, per) for s in seeds for (wl, sc, per) in specs if (s, wl, sc, per) not in done]
    print(len(jobs), "jobs to run (", len(done), "already done )", flush=True)
    W = max(1, a.workers); chunks = [jobs[i::W] for i in range(W)]
    outs = [os.path.join(d, f"w{i}.jsonl") for i in range(W)]
    with mp.get_context("spawn").Pool(W) as p: p.map(worker, [(chunks[i], outs[i], a.name) for i in range(W)])
    print("SUITE23_DONE", a.name, flush=True)
