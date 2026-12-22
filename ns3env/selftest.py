"""Fast self-test of the ns-3 environment (about 1 min).  Every line must say PASS."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fanet_ns3 as F, ns3strat as S
res = []
def check(name, ok, detail=""):
    res.append(ok); print(("PASS " if ok else "FAIL ") + name + ("  " + detail if detail else ""), flush=True)
def link(d, n=20):
    env = F.build(1, N=2, positions=[(0, 0, 50), (d, 0, 50)]); g = env["g"]
    for k in range(n): g.IP_Schedule(5.0 + k * 0.5, k + 1, 0, 512)
    log, _ = F.finish(env, 20.0); return len(F.parse(log).get("IPDELIVER", []))
check("range: 290 m link delivers (>=19/20)", link(290) >= 19, f"got {link(290)}")
check("range: 310 m link does not deliver", link(310) == 0)
env = F.build(1, N=4, positions=[(0, 0, 50), (250, 0, 50), (500, 0, 50), (750, 0, 50)]); g = env["g"]
for k in range(12): g.IP_Schedule(5.0 + k, k + 1, 0, 512)
log, _ = F.finish(env, 20.0); ev = F.parse(log)
gen = {int(r[2]): float(r[0]) for r in ev["GEN"]}; dl = {int(r[2]): float(r[0]) for r in ev["IPDELIVER"]}
d = sorted((dl[k] - gen[k]) * 1e3 for k in dl)[:-3] if len(dl) > 6 else []
med = float(np.median(d)) if d else float("nan")
check("3-hop chain delay equals analytic DCF 8.156 ms (+-2 %)", abs(med - 8.156) / 8.156 < 0.02, f"median {med:.3f} ms")
a, _ = S.run_one(1, "primary_only"); b, _ = S.run_one(2, "lifetime_rule"); c, _ = S.run_one(1, "primary_only")
k = lambda x: {kk: v for kk, v in x.items() if kk != "wall_s"}
check("determinism: repeat of (seed 1, primary_only) is identical after another run", k(a) == k(c))
r = [S.run_one(1, st)[0] for st in S.STRATEGIES]
check("six strategies run on seed 1", all(0 <= x["timely_2s"] <= 1 for x in r), " ".join(f"{x['strategy']}={x['timely_2s']:.2f}" for x in r))
try: S.run_one(1001, "primary_only"); check("final-evaluation seed 1001 is refused", False)
except AssertionError: check("final-evaluation seed 1001 is refused", True)
print("ALL PASS" if all(res) else "SOME FAILED"); sys.exit(0 if all(res) else 1)
