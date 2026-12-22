"""docs/25 power analysis from TEST9 (seeds 5231-5250) per-seed timely shares. Writes docs/25_power.json and docs/25_power.md"""
import json, glob, os, numpy as np
from scipy import stats
RUN='../../runs/ns3_24_test9'; T={}
for f in sorted(glob.glob(RUN+'/w*.jsonl')):
    for ln in open(f):
        o=json.loads(ln); s=o['summary']; st='RND' if s['strategy'].startswith('lt23:RND@') else s['strategy']
        T[(s['workload'],s['scenario'],st,s['seed'])]=float(np.mean([bool(r['timely_2s']) for r in o['rows']]))
json.dump({'|'.join(map(str,k)):v for k,v in T.items()},open('../../docs/25_test9_seed_tim.json','w'))
SC=[('mf24','base'),('mf24','zone8'),('mf24','hm'),('mf24','hl1'),('mf24','nohello'),('mf96','base'),('mf144','base')]
E1='lt23:E1@0.5'; seeds=sorted({k[3] for k in T})
def pooled(a,b): return np.array([np.mean([T[(w,s,a,sd)]-T[(w,s,b,sd)] for (w,s) in SC]) for sd in seeds])
out={}
for nm,b in [('LT','lifetime_rule'),('RND','RND'),('BS','better_single'),('PO','primary_only'),('NSR','no_shared_relays'),('SS','spatial_sep'),('AC','always_copy')]:
    d=pooled(E1,b); out[nm]=dict(mean=float(d.mean()),sd=float(d.std(ddof=1)),n=len(d))
def n_needed(sd,delta,alpha,power):   # paired t-test, iterate with t quantiles
    n=10
    for _ in range(50):
        n2=int(np.ceil(((stats.t.ppf(1-alpha/2,n-1)+stats.t.ppf(power,n-1))*sd/delta)**2)); 
        if n2==n: break
        n=max(n2,5)
    return n
# SD estimates are uncertain with n=20: use the upper 80% confidence bound of SD (chi-square) as the planning SD
def sd_upper(sd,n,conf=0.80): return sd*np.sqrt((n-1)/stats.chi2.ppf(1-conf,n-1))
rows=[]
for nm in ('LT','RND','BS'):
    sd=out[nm]['sd']; sdu=sd_upper(sd,out[nm]['n'])
    for delta in (0.010,0.015,0.020):
        for alpha,lab in ((0.05/3,'Holm worst case (alpha/3)'),):
            rows.append((nm,delta,sd,sdu,n_needed(sdu,delta,alpha,0.80),n_needed(sdu,delta,alpha,0.90)))
json.dump(dict(pooled=out,rows=rows),open('../../docs/25_power.json','w'),indent=1)
for k,v in out.items(): print(k,v)
for r in rows: print('vs',r[0],'delta',r[1],'sd %.4f sd_upper80 %.4f  N(80%%)=%d N(90%%)=%d'%r[2:])
# per-scenario SD for reference
for (w,s) in SC:
    d=np.array([T[(w,s,E1,sd)]-T[(w,s,'RND',sd)] for sd in seeds]); print(w,s,'SD E1-RND %.4f'%d.std(ddof=1))
