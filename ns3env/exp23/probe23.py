import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import strat23 as S
INFO = dict(period=2.0, size=48, sigma_pos=3.0)
t0 = time.time()
summ, rows = S.run_one(5171, 'primary_only', mf=dict(rate=24, flows=8, T=10.0), info=INFO, air=True, trace=True, mp=True, logdir='/tmp/probe23', tag='probe')
print(json.dumps({k: summ[k] for k in ('msgs','timely_2s','primary_delivered','aodv_rreq','wall_s')}), time.time()-t0)
