"""docs/23 integration suite: LT variants with the validated E1 trigger.  job = (seed, workload, scenario, strategy).  Output runs/ns3_23_<name>/w*.jsonl (summary + compact rows)."""
import sys, os, json, argparse, multiprocessing as mp
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, '..'))
RUNS = os.path.join(H, '..', '..', 'runs')
KEEP = ('msg', 'src', 'risk', 'copy', 'extra_trig', 'elig', 'pmiss', 'primary_arrival', 'extra_arrival', 'first_arrival', 'timely_2s', 'f_D', 'f_RL', 'Psrc')
def worker(args):
    jobs, out = args
    import strat23 as S, suite23 as U
    for (seed, wl, scn, strat) in jobs:
        kw = dict(U.WORKLOADS[wl]); kw.update(U.scn_kw(scn))
        summ, rows = S.run_one(seed, strat, info=dict(period=2.0, size=48, sigma_pos=3.0), air=True, trace=False, mp=True, **kw)
        summ.update(workload=wl, scenario=scn)
        with open(out, 'a') as fh: fh.write(json.dumps(dict(summary=summ, rows=[{k: r.get(k) for k in KEEP} for r in rows])) + "\n")
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--name', required=True); ap.add_argument('--seeds', required=True); ap.add_argument('--scen', required=True, help='wl:scn,...'); ap.add_argument('--strats', required=True); ap.add_argument('--workers', type=int, default=2)
    a = ap.parse_args(); import pools23, suite23
    seeds = suite23.prange(a.seeds); pools23.check(seeds)
    d = os.path.join(RUNS, f'ns3_23_{a.name}'); os.makedirs(d, exist_ok=True); done = set()
    for f in [os.path.join(d, x) for x in os.listdir(d) if x.endswith('.jsonl')]:
        for ln in open(f):
            try: s = json.loads(ln)['summary']; done.add((s['seed'], s['workload'], s['scenario'], s['strategy']))
            except Exception: pass
    sc = [tuple(x.split(':')) for x in a.scen.split(',')]; st = a.strats.split(',')
    jobs = [(s, wl, scn, t) for s in seeds for (wl, scn) in sc for t in st if (s, wl, scn, t) not in done]
    print(len(jobs), 'jobs', flush=True); W = max(1, a.workers); ch = [jobs[i::W] for i in range(W)]
    with mp.get_context('spawn').Pool(W) as p: p.map(worker, [(ch[i], os.path.join(d, f'w{i}.jsonl')) for i in range(W)])
    print('SUITE23LT_DONE', a.name, flush=True)
