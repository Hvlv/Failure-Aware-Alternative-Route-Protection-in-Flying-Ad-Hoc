"""docs/27 BS+E1 suite: fresh seeds 5401-5443, the seven VAL10 scenarios, settings identical to suite25.  Strategies: lt23:E1@0.5 (reference), lt23:BSE1@0.5 (replacement under the same trigger), better_single (LT trigger, replacement).
Output runs/ns3_27_bse1/w*.jsonl (resumable)."""
import sys, os, json, argparse, multiprocessing as mp
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, '..'))
RUNS = os.path.join(H, '..', '..', 'runs'); OUT = os.path.join(RUNS, 'ns3_27_bse1')
WL = {'mf24': dict(mf=dict(rate=24, flows=8, T=30.0)), 'mf96': dict(mf=dict(rate=96, flows=12, T=30.0)), 'mf144': dict(mf=dict(rate=144, flows=12, T=30.0))}
SCEN = [('mf24', 'base'), ('mf24', 'zone8'), ('mf24', 'hm'), ('mf24', 'hl1'), ('mf24', 'nohello'), ('mf96', 'base'), ('mf144', 'base')]
S27 = ['lt23:E1@0.5', 'lt23:BSE1@0.5', 'better_single']
KEEP = ('msg', 'gen', 'src', 'risk', 'copy', 'replaced', 'extra_trig', 'elig', 'pmiss', 'primary_arrival', 'extra_arrival', 'first_arrival', 'timely_2s', 'qTrue')
def worker(args):
    jobs, out = args
    import strat26 as S, suite23 as U, pools26
    S.pools22.check = pools26.check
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
    ap = argparse.ArgumentParser(); ap.add_argument('--workers', type=int, default=2); ap.add_argument('--stage', type=int, default=1); ap.add_argument('--scen', default='all'); a = ap.parse_args()
    import pools26; seeds = list(pools26.BSE); pools26.check(seeds); os.makedirs(os.path.join(OUT, 'raw'), exist_ok=True)
    sc = SCEN if a.scen == 'all' else [tuple(x.split(':')) for x in a.scen.split(',')]
    ap2 = a.stage
    ds = done_set()
    if ap2 == 1: jobs = [(s, wl, scn, t) for s in seeds for (wl, scn) in sc for t in S27 if (s, wl, scn, t) not in ds]
    else:      # stage 2 (amendment A1): budget-matched random REPLACEMENT; p = realised E1-triggered replacements / eligible messages of the BS+E1 run of the same (scenario, seed)
        P = {}
        for x in os.listdir(OUT):
            if x.endswith('.jsonl'):
                for ln in open(os.path.join(OUT, x)):
                    if 'lt23:BSE1@0.5' not in ln[:600]: continue
                    o = json.loads(ln); s_ = o['summary']
                    if s_['strategy'] == 'lt23:BSE1@0.5': P[(s_['seed'], s_['workload'], s_['scenario'])] = (sum(1 for r in o['rows'] if r['extra_trig']), sum(1 for r in o['rows'] if r['elig']))
        jobs = []
        for (wl, scn) in sc:
            for s in seeds:
                e, el = P[(s, wl, scn)]; t = f"lt23:BSRND@{(e / el if el else 0.0):.4f}"
                if (s, wl, scn, t) not in ds: jobs.append((s, wl, scn, t))
    print(len(jobs), 'jobs', flush=True)
    W = a.workers; ch = [jobs[i::W] for i in range(W)]; tag = str(len(os.listdir(OUT)))
    with mp.get_context('spawn').Pool(W) as p: p.map(worker, [(ch[i], os.path.join(OUT, f'w{tag}_{i}.jsonl')) for i in range(W)])
    print('SUITE27_DONE', flush=True)
