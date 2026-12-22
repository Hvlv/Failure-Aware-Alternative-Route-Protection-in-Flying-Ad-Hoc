"""docs/23 identity test: exp23 instrumentation must not change the simulation.  Run once per module; compare dumps."""
import sys, os, json
H = os.path.dirname(os.path.abspath(__file__)); which = sys.argv[1]; seed = int(sys.argv[2]); wl = sys.argv[3]
sys.path.insert(0, os.path.join(H, '..', 'exp22') if which == '22' else H)
if which == '22':
    import strat22 as S
    S.pools22.check = lambda *a, **k: None      # identity test only: exp22 guard bypassed so that the SAME seed can be run in both modules
else:
    import strat23 as S
INFO = dict(period=2.0, size=48, sigma_pos=3.0)
mf = dict(rate=24, flows=8, T=30.0) if wl == 'mf24' else dict(rate=96, flows=12, T=30.0)
kw = dict(mf=mf, info=INFO, air=True)
if which == '23': kw.update(trace=False, mp=True)
summ, rows = S.run_one(seed, 'primary_only', **kw)
keys = ['msg','gen','src','P','TP','qHat','primary_arrival','first_arrival','delay'] + (['eA','eB','eC','qbar','cbr','ageP','qTrue'] if which == '23' else [])
out = dict(summ={k: summ[k] for k in ('msgs','timely_2s','primary_delivered','aodv_rreq','aodv_rerr','aodv_hello','air_primary','air_aodv','air_report','air_macctl','tx_primary')}, rows=[{k: r.get(k) for k in keys} for r in rows])
json.dump(out, open(f'/tmp/ident_{which}_{seed}_{wl}.json', 'w'))
print('done', which, summ['timely_2s'], summ['wall_s'])
