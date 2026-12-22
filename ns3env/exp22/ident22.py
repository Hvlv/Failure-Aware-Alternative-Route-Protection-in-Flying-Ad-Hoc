"""Identity check: patched environment (exp22) + lt22:th1:none must reproduce the FROZEN lifetime_rule message for message; patched primary_only must equal frozen primary_only."""
import sys, os, json, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, '..'))
which = sys.argv[1]; seed = int(sys.argv[2]); st = sys.argv[3]; wl = sys.argv[4]
INFO = dict(period=2.0, size=48, sigma_pos=3.0); MF = {'mf24': dict(rate=24, flows=8, T=30.0), 'mf96': dict(rate=96, flows=12, T=30.0)}
t0 = time.time()
if which == 'frozen':
    import ns3strat as S
else:
    import strat22 as S
summ, rows = S.run_one(seed, st, rep=0, air=True, watch=False, tag='id', mf=MF[wl], info=INFO)
keys = ['msg', 'gen', 'src', 'risk', 'copy', 'why', 'P', 'B', 'primary_arrival', 'extra_arrival', 'first_arrival']
out = [{k: r.get(k) for k in keys} for r in rows]
json.dump(dict(summ={k: summ[k] for k in ('copies', 'timely_2s', 'bcn_orig', 'bcn_fwd', 'air_report', 'air_primary', 'air_copy')}, rows=out), open(f'/tmp/id22_{which}_{st.replace(":","_")}_{seed}_{wl}.json', 'w'))
print(which, st, seed, wl, 'wall', round(time.time() - t0, 1), 'copies', summ['copies'], 'timely', round(summ['timely_2s'], 4))
