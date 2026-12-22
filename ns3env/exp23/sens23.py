"""docs/23 DEVELOPMENT sensitivity run: LT (lifetime_rule) with decision-level logging of how the LT decision would change under other predicted hop delays (FIT5 seeds only)."""
import sys, os, json, multiprocessing as mp
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, '..'))
RUNS = os.path.join(H, '..', '..', 'runs')
def worker(args):
    jobs, out = args
    import strat23 as S, suite23 as U
    for (seed, wl, scn) in jobs:
        kw = dict(U.WORKLOADS[wl]); kw.update(U.scn_kw(scn))
        summ, rows = S.run_one(seed, 'lifetime_rule', info=dict(period=2.0, size=48, sigma_pos=3.0), air=True, trace=False, mp=True, sens=True, **kw)
        summ.update(workload=wl, scenario=scn)
        with open(out, 'a') as fh: fh.write(json.dumps(dict(summary=summ, rows=[{k: r.get(k) for k in ('msg','sens','risk','copy','P','TP','qHat','timely_2s','nCand','nFeas')} for r in rows])) + "\n")
if __name__ == '__main__':
    import pools23
    seeds = list(range(5171, 5177)); pools23.check(seeds)
    d = os.path.join(RUNS, 'ns3_23_sens'); os.makedirs(d, exist_ok=True)
    jobs = [(s, wl, sc) for s in seeds for (wl, sc) in (('mf24', 'base'), ('mf24', 'zone8'), ('mf96', 'base'))]
    ch = [jobs[i::2] for i in range(2)]
    with mp.get_context('spawn').Pool(2) as p: p.map(worker, [(ch[i], os.path.join(d, f'w{i}.jsonl')) for i in range(2)])
    print('SENS_DONE')
