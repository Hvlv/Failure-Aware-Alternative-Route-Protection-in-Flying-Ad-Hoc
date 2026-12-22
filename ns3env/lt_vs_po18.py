"""docs/18 TEST2 data: paired LT vs primary-only and vs always-copy (LT, primary-only: mean of 3 replicates; always-copy: replicate 0 only, so that comparison is approximate). Writes docs/18_lt_vs_primary_only.csv"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis18 as A, numpy as np, collections
M=collections.defaultdict(lambda: collections.defaultdict(list))
for d in A.load('test2'):
    s=d['summary']; st=s['strategy']
    if st not in ('primary_only','lifetime_rule','always_copy'): continue
    m=A.metrics(d); M[(s['workload'],st,s['seed'])][s['rep']].append((m['ontime'],m['copies'],m['air_per_msg_ms']))
OUT=[]
for wl in ('mf24','mf96','mf144','single'):
    for rl,label in ((None,'3-rep mean'),):
        def v(st,i): 
            out={}
            for (w,s_,seed),reps in M.items():
                if w==wl and s_==st:
                    vals=[x[0] for r in reps.values() for x in r]
                    if wl=='single' or len(reps)==3 or st=='always_copy': out[seed]=np.mean([x[i] for r in reps.values() for x in r])
            return out
        for ref in ('primary_only','always_copy'):
            a,b=v('lifetime_rule',0),v(ref,0)
            sd=sorted(set(a)&set(b))
            if len(sd)<30: print(wl,ref,'n',len(sd)); 
            d=np.array([a[s]-b[s] for s in sd]); t=A.paired_test(d)
            ca,cb=v('lifetime_rule',1),v(ref,1)
            OUT.append([wl,'LT - '+ref,len(sd),round(t['mean'],4),round(t['lo'],4),round(t['hi'],4),round(t['p_perm'],4),t['wins'],t['losses'],round(float(np.mean([ca[s] for s in sd])),4),round(float(np.mean([cb[s] for s in sd])),4)])
            print(f"{wl:6} LT-{ref:12} n={len(sd)} d_ontime {t['mean']:+.4f} [{t['lo']:+.4f},{t['hi']:+.4f}] p_perm {t['p_perm']:.4f} better/worse {t['wins']}/{t['losses']} | copies LT {np.mean([ca[s] for s in sd]):.3f} vs {ref} {np.mean([cb[s] for s in sd]):.3f}")

import csv
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','docs','18_lt_vs_primary_only.csv'),'w',newline='') as f:
    w=csv.writer(f); w.writerow(['wl','contrast','n_seeds','d_ontime','ci_lo','ci_hi','p_perm_unadjusted','seeds_better','seeds_worse','copies_per_msg_LT','copies_per_msg_reference']); w.writerows(OUT)
