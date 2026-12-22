"""Fit docs/17 admission models per (workload, info mode) on the FIT seeds (5001-5010) ONLY.  Usage: python fit17.py [fit_run_name]"""
import json, os, sys, collections, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import adm17 as A, admission as AD, pools
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'models17'); os.makedirs(OUT, exist_ok=True)
def load(name):
    L = [json.loads(l) for l in open(os.path.join(HERE, '..', 'runs', f'ns3_17_{name}', 'results.jsonl'))]
    for d in L: assert d['summary']['seed'] in pools.DIAG_FIT, 'fit uses FIT seeds only'
    return L
def fit_all(name='fit'):
    L = load(name); by = collections.defaultdict(lambda: collections.defaultdict(list))
    for d in L: s = d['summary']; by[(s['workload'], s['infomode'])][s['strategy']].append(d)
    rep = {}
    for (wl, im), D in sorted(by.items()):
        M = A.fit_models(D['rand@f0.25'], D['lifetime_rule'], 0.25); M['workload'], M['infomode'], M['seeds'] = wl, im, sorted({d['summary']['seed'] for d in D['rand@f0.25']})
        json.dump(M, open(os.path.join(OUT, f'{wl}_{im}.json'), 'w'), indent=1); rep[f'{wl}_{im}'] = M['n'] | dict(f_per_budget=M['f_per_budget'], tau0=M['tau0'])
        print(wl, im, json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in rep[f'{wl}_{im}'].items() if k != 'tau0'}))
    return rep
if __name__ == '__main__': fit_all(sys.argv[1] if len(sys.argv) > 1 else 'fit')
