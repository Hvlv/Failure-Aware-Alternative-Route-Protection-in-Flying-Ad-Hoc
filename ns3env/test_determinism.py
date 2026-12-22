import json, ns3strat as S
# same (seed,strategy) twice, with a different run in between, in ONE process; plus mobility identical across strategies
def key(x): return {k:v for k,v in x.items() if k!='wall_s'}
a,_=S.run_one(1,'primary_only'); b,_=S.run_one(2,'lifetime_rule'); c,_=S.run_one(1,'primary_only')
print("repeat identical:", key(a)==key(c))
# mobility identical across strategies: compare first-message primary-route source & positions through decisions
r1=S.run_one(1,'primary_only')[1]; r2=S.run_one(1,'always_copy')[1]
print("msg1..5 Psrc/P primary_only:",[(x['Psrc'],x['P']) for x in r1[:5]])
print("msg1..5 Psrc/P always_copy :",[(x['Psrc'],x['P']) for x in r2[:5]])
