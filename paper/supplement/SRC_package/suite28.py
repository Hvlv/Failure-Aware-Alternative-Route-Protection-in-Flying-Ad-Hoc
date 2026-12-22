"""docs/28 source-routing control suite: fresh seeds 5501-5520, the seven BSE scenarios, six arms (see docs/28_srctrl_design_predeclared.md).  Output runs/ns3_28_srctrl/w*.jsonl (resumable, seed-major job order)."""
import sys, os, json, argparse, multiprocessing as mp
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, '..'))
RUNS = os.path.join(H, '..', '..', 'runs'); OUT = os.path.join(RUNS, 'ns3_28_srctrl')
WL = {'mf24': dict(mf=dict(rate=24, flows=8, T=30.0)), 'mf96': dict(mf=dict(rate=96, flows=12, T=30.0)), 'mf144': dict(mf=dict(rate=144, flows=12, T=30.0))}
SCEN = [('mf24', 'base'), ('mf24', 'zone8'), ('mf24', 'hm'), ('mf24', 'hl1'), ('mf24', 'nohello'), ('mf96', 'base'), ('mf144', 'base')]
S28 = ['primary_only', 'lt23:SRPO@0.5', 'lt23:E1@0.5', 'lt23:BSE1@0.5', 'lt23:SRE1@0.5', 'lt23:SRBSE1@0.5']
KEEP = ('msg', 'gen', 'src', 'risk', 'copy', 'replaced', 'extra_trig', 'elig', 'pmiss', 'primary_arrival', 'extra_arrival', 'first_arrival', 'timely_2s', 'sr_primary', 'Psrc')
def worker(args):
    jobs, out = args
    import strat28 as S, suite23 as U, pools28
    S.pools22.check = pools28.check
    for (seed, wl, scn, strat) in jobs:
        kw = dict(WL[wl]); kw.update(U.scn_kw(scn))
        summ, rows = S.run_one(seed, strat, info=dict(period=2.0, size=48, sigma_pos=3.0), air=True, trace=True, mp=True, logdir=os.path.join(OUT, 'raw'), tag=f'{wl}_{scn}', **kw)
        summ.update(workload=wl, scenario=scn)
        with open(out, 'a') as fh: fh.write(json.dumps(dict(summary=summ, rows=[{k: r.get(k) for k in KEEP} for r in rows])) + "\n")
def done_set():
    d = set()
    for x in os.listdir(OUT):
        if x.endswith('.jsonl'):
            for ln in open(os.path.join(OUT, x)):
                try: s = json.loads(ln)['summary']; d.add((s['seed'], s['workload'], s['scenario'], s['strategy']))
                except Exception: pass
    return d
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--workers', type=int, default=2); a = ap.parse_args()
    import pools28; seeds = list(pools28.SRC); pools28.check(seeds); os.makedirs(os.path.join(OUT, 'raw'), exist_ok=True)
    ds = done_set(); jobs = [(s, wl, scn, t) for s in seeds for (wl, scn) in SCEN for t in S28 if (s, wl, scn, t) not in ds]
    print(len(jobs), 'jobs', flush=True)
    W = a.workers; ch = [jobs[i::W] for i in range(W)]; tag = str(len(os.listdir(OUT)))
    with mp.get_context('spawn').Pool(W) as p: p.map(worker, [(ch[i], os.path.join(OUT, f'w{tag}_{i}.jsonl')) for i in range(W)])
    print('SUITE28_DONE', flush=True)
