"""docs/28 pre-run checks (no SRC-pool result exists yet): (1) strat28 leaves lt23:E1@0.5 and lt23:BSE1@0.5 identical to the stored BSE runs (seed 5401, mf24 base; re-run of an existing cell for identity only);
(2) the three new arms behave as designed on development seed 3 (outcomes not analysed): SRPO no copy / no replacement; SRE1 copies + source-routed primaries; SRBSE1 replacements, no extra copy."""
import sys, os, json, glob
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, '..'))
import strat28 as S, suite23 as U, pools26
WL = dict(mf=dict(rate=24, flows=8, T=30.0))
def run(seed, strat, chk):
    S.pools22.check = chk; kw = dict(WL); kw.update(U.scn_kw('base'))
    return S.run_one(seed, strat, info=dict(period=2.0, size=48, sigma_pos=3.0), air=True, trace=True, mp=True, logdir='/tmp/test28_raw', tag='mf24_base', **kw)
os.makedirs('/tmp/test28_raw', exist_ok=True)
K = ('msg', 'risk', 'copy', 'replaced', 'extra_trig', 'elig', 'pmiss', 'primary_arrival', 'extra_arrival', 'timely_2s')
for strat in ('lt23:E1@0.5', 'lt23:BSE1@0.5'):
    s, rows = run(5401, strat, pools26.check); ref = None
    for f in glob.glob(os.path.join(H, '..', '..', 'runs', 'ns3_27_bse1', 'w*.jsonl')):
        for ln in open(f):
            if '"seed": 5401' in ln[:200] and strat in ln[:600]:
                o = json.loads(ln); q = o['summary']
                if q['strategy'] == strat and q['scenario'] == 'base' and q['workload'] == 'mf24' and q['rep'] == 0: ref = o
    assert ref is not None
    same = len(rows) == len(ref['rows']) and all(all(a.get(k) == b.get(k) for k in K) for a, b in zip(rows, ref['rows']))
    print(f'IDENTITY {strat} seed 5401 mf24:base vs stored BSE:', same, '| rows', len(rows), '| copies', s['copies'], '/', ref['summary']['copies'], '| replaced', s['replaced'], '/', ref['summary']['replaced']); assert same
free = lambda seeds, allow=(): None
for strat in ('lt23:SRPO@0.5', 'lt23:SRE1@0.5', 'lt23:SRBSE1@0.5', 'primary_only'):
    s, r = run(3, strat, free); n = len(r)
    print(f'SMOKE {strat} (dev seed 3): msgs {n} | sr_primary {sum(1 for x in r if x.get("sr_primary"))} | copies {sum(1 for x in r if x.get("copy"))} | replaced {sum(1 for x in r if x.get("replaced"))} | triggered {sum(1 for x in r if x.get("risk") or x.get("extra_trig"))} | no-P fallback {sum(1 for x in r if x.get("Psrc") == "none")}')
    if strat == 'lt23:SRPO@0.5': assert sum(1 for x in r if x.get('copy')) == 0 and sum(1 for x in r if x.get('replaced')) == 0 and sum(1 for x in r if x.get('sr_primary')) > 0
    if strat == 'lt23:SRE1@0.5': assert sum(1 for x in r if x.get('copy')) > 0 and sum(1 for x in r if x.get('sr_primary')) > 0
    if strat == 'lt23:SRBSE1@0.5': assert sum(1 for x in r if x.get('replaced')) > 0 and sum(1 for x in r if x.get('copy')) == 0 and sum(1 for x in r if x.get('sr_primary')) > 0
    if strat == 'primary_only': assert sum(1 for x in r if x.get('sr_primary')) == 0
print('TEST28 PASS')
