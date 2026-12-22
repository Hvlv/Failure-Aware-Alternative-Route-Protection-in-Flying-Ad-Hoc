"""docs/25 VAL10 suite (same design as docs/24 TEST9; fresh seeds 5301-5343; efficient resume).  Stage 1: the six original strategies + LT+E1 (lt23:E1@0.5, unchanged).  Stage 2: the random control whose probability is set per (scenario, seed) from the REALISED extra-copy rate of that
seed's LT+E1 run:  p = (E1-triggered extra copies) / (messages eligible for an extra copy).   Output runs/ns3_25_val10/{w*.jsonl, raw/*.log.gz|.mp.gz}."""
import sys, os, json, argparse, multiprocessing as mp
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, '..'))
RUNS = os.path.join(H, '..', '..', 'runs'); OUT = os.path.join(RUNS, 'ns3_25_val10')
WL = {'mf24': dict(mf=dict(rate=24, flows=8, T=30.0)), 'mf96': dict(mf=dict(rate=96, flows=12, T=30.0)), 'mf144': dict(mf=dict(rate=144, flows=12, T=30.0))}
SCEN = [('mf24', 'base'), ('mf24', 'zone8'), ('mf24', 'hm'), ('mf24', 'hl1'), ('mf24', 'nohello'), ('mf96', 'base'), ('mf144', 'base')]
S1 = ['primary_only', 'lifetime_rule', 'lt23:E1@0.5', 'always_copy', 'no_shared_relays', 'spatial_sep', 'better_single']
KEEP = ('msg', 'gen', 'src', 'risk', 'copy', 'extra_trig', 'elig', 'pmiss', 'primary_arrival', 'extra_arrival', 'first_arrival', 'timely_2s', 'qTrue')   # trimmed: only fields used by analysis25
def worker(args):
    jobs, out = args
    import strat23 as S, suite23 as U, pools25
    S.pools22.check = pools25.check          # fresh pool guard (docs/25); strat23/E1/cal23 untouched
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
def run(jobs, W):
    ds = done_set(); jobs = [j for j in jobs if j not in ds]; print(len(jobs), 'jobs', flush=True)
    ch = [jobs[i::W] for i in range(W)]; tag = str(len(os.listdir(OUT)))
    with mp.get_context('spawn').Pool(W) as p: p.map(worker, [(ch[i], os.path.join(OUT, f'w{tag}_{i}.jsonl')) for i in range(W)])
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--stage', type=int, required=True); ap.add_argument('--workers', type=int, default=2); ap.add_argument('--scen', default='all'); a = ap.parse_args()
    import pools25; seeds = list(pools25.VAL10); pools25.check(seeds); os.makedirs(os.path.join(OUT, 'raw'), exist_ok=True)
    sc = SCEN if a.scen == 'all' else [tuple(x.split(':')) for x in a.scen.split(',')]
    if a.stage == 1: run([(s, wl, scn, t) for s in seeds for (wl, scn) in sc for t in S1], a.workers)
    else:
        P = {}
        for x in os.listdir(OUT):
            if x.endswith('.jsonl'):
                for ln in open(os.path.join(OUT, x)):
                    if 'lt23:E1@0.5' not in ln[:600]: continue
                    o = json.loads(ln); s = o['summary']
                    if s['strategy'] == 'lt23:E1@0.5': P[(s['seed'], s['workload'], s['scenario'])] = (sum(1 for r in o['rows'] if r['extra_trig']), sum(1 for r in o['rows'] if r['elig']))
        jobs = []
        for (wl, scn) in sc:
            for s in seeds:
                if (s, wl, scn) not in P: print('missing E1 run', s, wl, scn); continue
                e, el = P[(s, wl, scn)]; jobs.append((s, wl, scn, f"lt23:RND@{(e / el if el else 0.0):.4f}"))
        run(jobs, a.workers)
    print('SUITE24_DONE stage', a.stage, flush=True)
