"""Export golden decision vectors (inputs + ns-3/Python decisions) for the MATLAB equivalence test. Development seeds 5171-5172 (FIT5, already consumed; implementation test, not evidence)."""
import sys, os, json, random
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, '..'))
import strat23g as S, suite23 as U
from fanet.config import Config
STR = ['lifetime_rule', 'always_copy', 'no_shared_relays', 'spatial_sep', 'better_single', 'lt23:E1@0.5', 'lt23:RND@0.25']
SC = [('mf24', 'base'), ('mf24', 'zone8'), ('mf24', 'hm')]
out = []; ident = []
for seed in (5171, 5172):
    for (wl, scn) in SC:
        for st in STR:
            kw = dict(U.WORKLOADS[wl]); kw.update(U.scn_kw(scn)); snaps = []
            summ, rows = S.run_one(seed, st, info=dict(period=2.0, size=48, sigma_pos=3.0), air=True, trace=False, mp=True, snaps=snaps, **kw)
            for sn in snaps[::3]: sn['scn'] = f'{wl}_{scn}'; out.append(sn)
            ident.append(dict(seed=seed, scn=f'{wl}_{scn}', strategy=st, timely=float(sum(bool(r['timely_2s']) for r in rows)) / len(rows), copies=sum(1 for r in rows if r['copy']), n=len(rows)))
            print(seed, wl, scn, st, len(snaps), ident[-1]['timely'], ident[-1]['copies'], flush=True)
cfg = Config()
man = dict(note='docs/25 golden decision vectors for the MATLAB port; development seeds 5171-5172; every 3rd decision', n=len(out),
           cfg={k: getattr(cfg, k) for k in ('numUAVs', 'communicationRange', 'txTime', 'macAccessMax', 'delayModel', 'serviceScale', 'mobilityThreshold', 'messageDeadline', 'linkCap')}, hop_mean_s=cfg.hop_mean(),
           tie_break='BFS, neighbours in ascending node index, first-discovered parent kept (fanet/graph.py)', identity=ident)
json.dump(dict(manifest=man, decisions=out), open(os.path.join(H, '..', '..', 'golden', 'decisions_lt23_ns3.json'), 'w'))
print('exported', len(out))
