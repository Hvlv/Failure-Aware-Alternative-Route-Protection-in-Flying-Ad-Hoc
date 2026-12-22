"""docs/27 pre-run checks (no result of the BS+E1 pool is looked at): (1) strat26 leaves lt23:E1@0.5 identical to the stored VAL10 run; (2) BSE1 runs, replaces, sends no extra copy (development seed 3, outcome not analysed)."""
import sys, os, json, glob
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, '..'))
import strat26 as S, suite23 as U, pools25, pools26
WL = dict(mf=dict(rate=24, flows=8, T=30.0))
def run(seed, strat, chk):
    S.pools22.check = chk; kw = dict(WL); kw.update(U.scn_kw('base'))
    return S.run_one(seed, strat, info=dict(period=2.0, size=48, sigma_pos=3.0), air=True, trace=True, mp=True, logdir='/tmp/test26_raw', tag='mf24_base', **kw)
os.makedirs('/tmp/test26_raw', exist_ok=True)
s, rows = run(5301, 'lt23:E1@0.5', pools25.check)
ref = None
for f in glob.glob(os.path.join(H, '..', '..', 'runs', 'ns3_25_val10', 'w*.jsonl')):
    for ln in open(f):
        if '"seed": 5301' in ln[:200] and 'lt23:E1@0.5' in ln[:400]:
            o = json.loads(ln)
            if o['summary']['strategy'] == 'lt23:E1@0.5' and o['summary']['scenario'] == 'base' and o['summary']['workload'] == 'mf24' and o['summary']['rep'] == 0: ref = o
assert ref is not None
K = ('msg', 'risk', 'copy', 'extra_trig', 'elig', 'pmiss', 'primary_arrival', 'extra_arrival', 'timely_2s')
same = all(all(a.get(k) == b.get(k) for k in K) for a, b in zip(rows, ref['rows'])) and len(rows) == len(ref['rows'])
print('IDENTITY lt23:E1@0.5 seed 5301 mf24:base vs stored VAL10:', same, '| n rows', len(rows), '| copies', s['copies'], 'stored', ref['summary']['copies'])
s2, r2 = run(3, 'lt23:BSE1@0.5', lambda seeds, allow=(): None)
n_rep = sum(1 for r in r2 if r.get('replaced')); n_cp = sum(1 for r in r2 if r.get('copy')); n_tr = sum(1 for r in r2 if r.get('risk') or r.get('extra_trig'))
print('BSE1 smoke (dev seed 3): msgs', len(r2), 'replaced', n_rep, 'extra copies', n_cp, 'triggered', n_tr, 'summary replaced', s2['replaced'], 'copies', s2['copies'])
assert same and n_cp == 0 and n_rep > 0
print('TEST26 PASS')
# amendment A1 smoke (dev seed 3): BSRND replaces about p of eligible messages, no extra copy
s3, r3 = run(3, 'lt23:BSRND@0.1000', lambda seeds, allow=(): None)
n_rep3 = sum(1 for r in r3 if r.get('replaced')); n_cp3 = sum(1 for r in r3 if r.get('copy')); n_el3 = sum(1 for r in r3 if r.get('elig')); n_x3 = sum(1 for r in r3 if r.get('extra_trig'))
print('BSRND smoke (dev seed 3): msgs', len(r3), 'replaced', n_rep3, 'extra copies', n_cp3, 'eligible', n_el3, 'random-triggered', n_x3)
assert n_cp3 == 0 and n_rep3 > 0 and n_x3 > 0
print('TEST26 A1 PASS')
