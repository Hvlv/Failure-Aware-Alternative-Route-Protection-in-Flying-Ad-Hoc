"""Replays every exported decision through fanet.strategies.choose from the EXPORTED inputs only; must reproduce risk/copy/replace exactly."""
import json, sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from fanet.strategies import RouteEval, choose
from fanet.info import View
import ns3strat as S
d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "golden", "decisions_ns3.json")))
cfg = S.ns3_cfg(); bad = 0
for x in d["decisions"]:
    pos = np.array(x["pos"]); vel = np.array(x["vel"]); N = len(pos); q = x["q"]
    v = View(pos, vel, np.ones(N, bool), np.zeros(N), x["t"])
    bl = lambda u: q[int(u)]
    Pe = RouteEval(x["P"], v, cfg, cfg.messageDeadline, bl); Ce = [RouteEval(b, v, cfg, cfg.messageDeadline, bl) for b in x["candidates"]]
    dec = choose(x["strategy"], Pe, Ce, v, cfg)
    ok = (bool(dec["risk"]) == x["risk"]) and (dec["copy"].route if dec["copy"] else None) == x["copy"] and bool(dec["replace"]) == x["replace"]
    bad += (not ok)
print(f"{len(d['decisions'])} decisions replayed, {bad} mismatches")
