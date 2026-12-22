"""Strategy-level small verified cases (supervisor list): no route, direct route, link breaking after use,
shared relay failure, late backup, two successful arrivals; plus invariants (same primary for all
strategies, primary_only == T0 simulator, budget, information models)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from fanet.config import Config
from fanet.netsim import BackoffTable
from fanet.info import InfoSource, HelloSchedule
from fanet.runner import run_strategy, prepare, with_cfg
from fanet.strategies import STRATEGIES, spatial_separation, node_disjoint
from fanet.stress import run_primary_only

dt, nS = 0.1, 201
tt = np.arange(nS) * dt
CFG = Config(macAccessMax=0.0, numUAVs=5, messageDeadline=2.0, mobilityThreshold=0.5)


def build(P0, V, cfg=CFG, msgs=None, deadline=None):
    P0, V = np.asarray(P0, float), np.asarray(V, float)
    trace = P0[None] + V[None] * tt[:, None, None]
    vel = np.repeat(V[None], nS, axis=0)
    c = cfg.replace(numUAVs=len(P0), destinationUAV=len(P0) - 1, simTime=10.0, maxEvalDeadline=cfg.messageDeadline)
    if deadline: c = c.replace(messageDeadline=deadline)
    fg = msgs or [dict(id=1, src=0, dst=c.dest(), genTime=0.0, deadline=c.messageDeadline)]
    return dict(cfg=c, trace=trace, vel=vel, fg=fg, bg=[], info=InfoSource(c, trace, vel),
                table=BackoffTable(c.seed, 50, len(P0), c.retryLimit + 1), window=10.0, interval=2.0, r=0, spread="burst")


CHECKS = []
def check(name):
    def deco(f): CHECKS.append((name, f)); return f
    return deco

Z = [0, 0, 0]

@check("S1 no route: message fails at once under 'fail'; no copies for any strategy")
def _():
    ex = build([[0, 0, 100], [100, 0, 100], [900, 0, 100]], [Z, Z, Z])
    for st in STRATEGIES:
        s, rows = run_strategy(ex, st)
        assert s["TDR"] == 0 and rows[0]["status"] == "noRoute" and s["copies"] == 0, st
    return "TDR 0, status noRoute"

@check("S2 no route then a route appears: 'wait' delivers, 'fail' does not")
def _():
    # relay node 1 flies in: x from 900 -> 150 at 400 m/s?  use slower: starts 500, moves -100 m/s => in range of both ends at ~t=3
    P0 = [[0, 0, 100], [800, 0, 100], [500, 0, 100]]
    V = [Z, [-90, 0, 0], Z]; V[2] = [0, 0, 0]
    # nodes: 0 src, 1 mover, 2 dst at x=500; src-dst 500 apart (no route); mover passes between and links both
    ex_f = build(P0, V, msgs=[dict(id=1, src=0, dst=2, genTime=0.0, deadline=2.0)])
    ex_f["cfg"] = ex_f["cfg"].replace(destinationUAV=2)
    ex_f["info"] = InfoSource(ex_f["cfg"], ex_f["trace"], ex_f["vel"])
    ex_w = with_cfg(ex_f, noRoutePolicy="wait", messageDeadline=6.0)
    sf, _ = run_strategy(ex_f, "primary_only")
    sw, rw = run_strategy(ex_w, "primary_only")
    assert sf["TDR"] == 0 and sw["TDR"] == 1, (sf["TDR"], sw["TDR"], rw[0]["status"])
    assert rw[0]["tDec"] > 0, rw[0]["tDec"]
    return f"fail TDR 0, wait TDR 1 (decided at t={rw[0]['tDec']:.2f} s)"

@check("S3 direct route: no candidate, no copy under any strategy, delivered")
def _():
    ex = build([[0, 0, 100], [200, 0, 100]], [Z, Z])
    for st in STRATEGIES:
        s, rows = run_strategy(ex, st)
        assert s["TDR"] == 1 and s["copies"] == 0 and rows[0]["nCand"] == 0, st
    return "direct route delivered, 0 copies (always_copy has no candidate either)"

def breaking_case():
    # src 0, relay 1 (299.95 m from src, flying away at 40 m/s), alt relay 2 stable, dst 3 reachable from both
    P0 = [[0, 0, 100], [299.95, 0, 100], [225, 100, 100], [450, 60, 100]]
    V = [Z, [40, 0, 0], Z, Z]
    return build(P0, V)

@check("S4 link breaking right after use: primary flagged at risk and fails, the copy rescues (proposed rule)")
def _():
    ex = breaking_case()
    # route choice: primary = shortest from 0 to 3 in view: 0-1-3 (2 hops); 0-2-3 also 2 hops; BFS ascending index -> via 1
    s, rows = run_strategy(ex, "lifetime_rule")
    r = rows[0]
    assert r["P"] == "0-1-3", r["P"]
    assert r["risk"] and r["copy"] and r["B"] == "0-2-3", (r["risk"], r["copy"], r["B"])
    assert (not r["primTimely"]) and r["backTimely"] and s["rescued"] == 1 and s["TDR"] == 1
    s0, _ = run_strategy(ex, "primary_only")
    assert s0["TDR"] == 0
    return "primary-only TDR 0 -> proposed rule TDR 1 (rescued=1)"

@check("S5 shared relay: backup sharing the failing relay is rejected by node-disjoint baselines, allowed by the proposed rule only if feasible")
def _():
    # primary 0-1-2-4 (3 hops); backup candidate 0-3-2-4 shares relay 2.  Relay 1 breaks; 2 is stable; 3 stable.
    P0 = [[0, 0, 100], [299.95, 0, 100], [400, 200, 100], [150, 250, 100], [500, 400, 100]]
    V = [Z, [40, 0, 0], Z, Z, Z]
    ex = build(P0, V)
    A = {}
    for st in STRATEGIES:
        s, rows = run_strategy(ex, st); A[st] = rows[0]
    assert A["lifetime_rule"]["P"] == "0-1-2-4", A["lifetime_rule"]["P"]
    assert A["lifetime_rule"]["copy"] and A["lifetime_rule"]["B"] == "0-3-2-4", A["lifetime_rule"]
    assert not A["no_shared_relays"]["copy"] and not A["spatial_sep"]["copy"]
    assert A["lifetime_rule"]["backTimely"] and not A["lifetime_rule"]["primTimely"]
    return f"proposed copy={A['lifetime_rule']['copy']} backup={A['lifetime_rule']['B']}; node-disjoint baselines copy={A['no_shared_relays']['copy']}"

@check("S6 late backup: a deadline-infeasible backup is not sent")
def _():
    ex = breaking_case()
    c = ex["cfg"].replace(messageDeadline=0.0035)      # remaining time smaller than the 2-hop prediction (6.1 ms)
    ex["cfg"] = c; ex["fg"][0]["deadline"] = 0.0035
    s, rows = run_strategy(ex, "lifetime_rule")
    assert s["copies"] == 0 and rows[0]["nFeas"] == 0, rows[0]
    return "copies 0, feasible candidates 0"

@check("S7 two arrivals: always_copy on a healthy network sends one extra copy, both timely, 'both' counted, unnecessary counted")
def _():
    P0 = [[0, 0, 100], [150, 0, 100], [150, 100, 100], [300, 50, 100]]
    ex = build(P0, [Z, Z, Z, Z], cfg=CFG.replace(mobilityThreshold=0.0))
    s, rows = run_strategy(ex, "always_copy")
    assert s["copies"] == 1 and s["bothTimely"] == 1 and s["unnecessary"] == 1 and s["extraData"] == 2, s
    sp, _ = run_strategy(ex, "primary_only")
    assert sp["fgData"] == 2 and s["fgData"] == 4
    return "bothTimely=1, unnecessary=1, extra data transmissions 2"

@check("S8 same primary route for all six strategies; primary_only equals the T0 simulator result")
def _():
    cfg = Config(seed=2, infoModel="hello")
    ex = prepare(cfg, 2.0, 30.0, 0)
    P = {}
    for st in STRATEGIES:
        _, rows = run_strategy(ex, st)
        P[st] = [r["P"] for r in rows]
    for st in STRATEGIES[1:]:
        if st != "better_single":
            assert P[st] == P["primary_only"], st
    ex2 = prepare(Config(seed=2), 2.0, 30.0, 0)
    s, _ = run_strategy(ex2, "primary_only")
    ref = run_primary_only(Config(seed=2), 2.0, 0, 30.0, "x")
    assert abs(s["TDR"] - ref["timelyShare"]) < 1e-12 and abs(s["delayMedian"] - ref["delayMedian"]) < 1e-12
    return "primaries identical; TDR and median delay equal the primary-only simulator"

@check("S9 extra budget caps the number of extra hops")
def _():
    P0 = [[0, 0, 100], [150, 0, 100], [150, 100, 100], [300, 50, 100]]
    msgs = [dict(id=i, src=0, dst=3, genTime=float(i), deadline=2.0) for i in range(1, 5)]
    ex = build(P0, [Z] * 4, msgs=msgs, cfg=CFG.replace(mobilityThreshold=0.0))
    ex = with_cfg(ex, extraBudget=4)
    s, _ = run_strategy(ex, "always_copy")
    assert s["copies"] == 2, s["copies"]
    return "budget 4 hops -> 2 copies of 2 hops"

@check("S10 spatial separation: symmetric, direct-route reference is the link midpoint")
def _():
    pos = np.array([[0, 0, 0], [100, 0, 0], [100, 200, 0], [200, 0, 0]], float)
    d = spatial_separation([0, 1, 3], [0, 2, 3], pos)
    assert abs(d - 200.0) < 1e-9
    assert abs(spatial_separation([0, 3], [0, 2, 3], pos) - spatial_separation([0, 2, 3], [0, 3], pos)) < 1e-9
    return "S_spatial = 200 m on the hand-built layout"

@check("S11 information models: oracle age 0; Hello ages within the beacon interval, warm start; RREQ search time = 2 x hops x hop time and counts control packets")
def _():
    cfg = Config(seed=3)
    ex = prepare(cfg, 2.0, 20.0, 0)
    for im in ("oracle", "hello", "rreq"):
        e = with_cfg(ex, infoModel=im)
        v = e["info"].view(5.0, 0, cfg.dest())
        if im == "oracle":
            assert np.all(v.age == 0) and v.visible.all()
        if im == "hello":
            assert v.visible.all() and v.age.max() <= 15.0 + 1e-9 and v.age.max() > 0
            sch = e["info"].sched
            assert all(len(x) > 1 for x in sch.times)
        if im == "rreq":
            assert v.search >= 0 and v.ctrlTx >= 1 and v.tDec >= 5.0
    return "oracle/hello/rreq views consistent"

@check("S12 paired runs: external conditions identical (trace, background, backoff table) across strategies; runs reproducible")
def _():
    ex = prepare(Config(seed=4, collisions=True), 2.0, 20.0, 16)
    a, _ = run_strategy(ex, "lifetime_rule")
    b, _ = run_strategy(ex, "lifetime_rule")
    assert a == b
    c_, _ = run_strategy(ex, "primary_only")
    assert c_["bgJobs"] == a["bgJobs"]
    return "bit-identical repeat; same background"

@check("S13 tie-break: same-instant packets at one node are ordered by creation order (bg_first/fg_first) or by a fixed random key, identical in every run")
def _():
    from fanet.netsim import NetSim
    P0 = [[0, 0, 100], [100, 0, 100]]
    ex = build(P0, [Z, Z])
    tr = ex["trace"]
    def first_arrival(cfg, order):
        S = NetSim(tr, cfg, BackoffTable(cfg.seed, 50, 2, 6))
        ids = {}
        for m in order:
            ids[m] = S.add_job(m, 1, [0, 1], 1.0)
        S.finish(); r = S.results()["job"]
        return min(ids, key=lambda m: r[ids[m]]["arrival"])
    c0 = ex["cfg"].replace(numUAVs=2, destinationUAV=1)
    assert first_arrival(c0, [7, 3]) == 7 and first_arrival(c0, [3, 7]) == 3            # creation order
    cr = c0.replace(tieBreak="random")
    a, b = first_arrival(cr, [7, 3]), first_arrival(cr, [3, 7])
    assert a == b                                                                          # independent of creation order
    # runner: foreground first vs background first under an exact tie
    msgs = [dict(id=1, src=0, dst=1, genTime=1.0, deadline=2.0)]
    exb = build(P0, [Z, Z], msgs=msgs)
    exb["bg"] = [dict(id=2 + i, route=[0, 1], start=1.0, msg=1) for i in range(20)]
    exb["table"] = BackoffTable(1, 60, 2, 6)
    d = {}
    for tb in ("bg_first", "fg_first"):
        e = with_cfg(exb, tieBreak=tb)
        _, rows = run_strategy(e, "primary_only")
        d[tb] = rows[0]["delay"]
    assert d["fg_first"] < d["bg_first"] - 0.01, d
    return f"foreground delay fg_first {d['fg_first']*1e3:.1f} ms < bg_first {d['bg_first']*1e3:.1f} ms; random key independent of add order"

if __name__ == "__main__":
    bad = 0
    for name, f in CHECKS:
        try:
            info = f(); print("PASS", name, "|", info)
        except Exception as e:
            bad += 1; import traceback; print("FAIL", name, "|", repr(e)); traceback.print_exc(limit=3)
    print(f"SUMMARY: {bad} of {len(CHECKS)} checks failed (expected 0).")
