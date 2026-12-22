import collections,sys
f=sys.argv[1]
rows=[l.strip().split(',') for l in open(f)]
gen={};dl={};path=collections.defaultdict(list)
for ev,t,node,msg,copy,nxt in rows:
    k=(int(msg),int(copy))
    if ev=='GEN': gen[k]=float(t)
    if ev=='RX': path[k].append(int(node))
    if ev=='DELIVER': dl[k]=float(t)
print("copies generated",len(gen),"delivered",len(dl))
for c in (0,1):
    print(f"copy{c} relay sequence seen:",dict(collections.Counter(tuple(v) for k,v in path.items() if k[1]==c)))
    d=[(dl[k]-gen[k])*1e3 for k in gen if k[1]==c and k in dl]
    print(f"copy{c} delay ms mean {sum(d)/len(d):.2f} min {min(d):.2f} max {max(d):.2f} n={len(d)}")
