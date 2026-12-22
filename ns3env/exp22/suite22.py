"""docs/22 suite (exploratory + pre-declared pilot experiments on NEW seed pools 5101-5130).  Job = (seed, strategy, workload, scenario, rep).  One JSON line per job in runs/ns3_22_<name>/results.jsonl (resumable).
Information mode is always LOCAL (flooded 48-B reports incl. the new AODV gateway-state bytes); oracle diagnostics are separate columns f_*o / f_O.
Scenarios (AODV timer settings are stock ns-3 attributes; 'base' = defaults used in docs/13-20):
  base   defaults
  rt1    ActiveRouteTimeout = 1 s  (default 3 s): routes expire sooner at relays -> more AODV routing failures (controlled relay-routing-failure scenario)"""
import sys, os, json, argparse, multiprocessing as mp
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, '..'))
RUNS = os.path.join(H, '..', '..', 'runs')
SIM_MF = 30.0
WORKLOADS = {'single': dict(), 'mf24': dict(mf=dict(rate=24, flows=8, T=SIM_MF)), 'mf96': dict(mf=dict(rate=96, flows=12, T=SIM_MF)), 'mf144': dict(mf=dict(rate=144, flows=12, T=SIM_MF))}
INFO = dict(period=2.0, size=48, sigma_pos=3.0)
def aodv_for(scn):
    from ns import ns
    if scn == 'base': return None
    if scn == 'rt1': return {'ActiveRouteTimeout': ns.TimeValue(ns.Seconds(1.0))}
    if scn == 'hl1': return {'AllowedHelloLoss': ns.UintegerValue(1), 'ActiveRouteTimeout': ns.TimeValue(ns.Seconds(1.0))}      # one lost HELLO already invalidates the neighbour route
    if scn == 'nohello': return {'EnableHello': ns.BooleanValue(False)}
    if scn == 'zone8': return None
    raise ValueError(scn)
def run_kw(scn):
    """extra run_one arguments of a scenario: 'zone8' = localized congestion: background packets (8 per foreground message, raw source-routed) between random pairs of nodes that are inside a zone of radius 200 m around the centre of the area (docs/22)"""
    return dict(r=8, bg_mode='zone') if scn == 'zone8' else {}
def worker(args):
    jobs, out, name = args
    import strat22 as S
    with open(out, 'a') as fh:
        for (seed, st, wl, scn, rep) in jobs:
            kw = dict(WORKLOADS[wl]); kw['info'] = INFO; kw.update(run_kw(scn))
            summ, rows = S.run_one(seed, st, rep=rep, air=True, watch=False, tag=f"{name}_{wl}_{scn}", aodv=aodv_for(scn), **kw)
            summ.update(workload=wl, scenario=scn)
            fh.write(json.dumps(dict(summary=summ, rows=rows)) + "\n"); fh.flush()
def prange(s):
    out = []
    for part in str(s).split(","):
        if "-" in part: a, b = part.split("-"); out += list(range(int(a), int(b) + 1))
        else: out.append(int(part))
    return out
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--name", required=True); ap.add_argument("--seeds", required=True); ap.add_argument("--workloads", default="mf24,mf96")
    ap.add_argument("--strategies", required=True); ap.add_argument("--scenarios", default="base"); ap.add_argument("--reps", default="0"); ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    import pools22; seeds = prange(a.seeds); pools22.check(seeds)
    d = os.path.join(RUNS, f"ns3_22_{a.name}"); os.makedirs(d, exist_ok=True); path = os.path.join(d, "results.jsonl")
    done = set()
    for f in [path] + [os.path.join(d, x) for x in os.listdir(d) if x.startswith('.w')]:
        if os.path.exists(f):
            for ln in open(f):
                try: s = json.loads(ln)['summary']; done.add((s['seed'], s['strategy'], s['workload'], s['scenario'], s['rep']))
                except Exception: pass
    jobs = [(s, st, wl, sc, int(r)) for s in seeds for wl in a.workloads.split(",") for sc in a.scenarios.split(",") for st in a.strategies.split(",") for r in a.reps.split(",") if (s, st, wl, sc, int(r)) not in done]
    print(len(jobs), "jobs to run (", len(done), "already done )", flush=True)
    W = max(1, a.workers); chunks = [jobs[i::W] for i in range(W)]
    outs = [os.path.join(d, f".w{i}.jsonl") for i in range(W)]
    with mp.get_context("spawn").Pool(W) as p: p.map(worker, [(chunks[i], outs[i], a.name) for i in range(W)])
    with open(path, "a") as fh:
        for o in outs:
            if os.path.exists(o):
                fh.write(open(o).read()); os.remove(o)
    print("SUITE22_DONE", a.name, flush=True)
