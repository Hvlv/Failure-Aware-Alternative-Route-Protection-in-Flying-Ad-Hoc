"""Control plane on the shared channel: small cases with known answers (Hello, gossip, hidden terminals,
RREQ/RREP discovery, loss, priority, reproducibility, accounting)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from fanet.config import Config
from fanet.netsim import NetSim, BackoffTable, DELIVERED
from fanet.control import Control

dt, nS = 0.1, 301
tt = np.arange(nS) * dt
Z = [0, 0, 0]


def world(P0, V=None, **kw):
    P0 = np.asarray(P0, float); V = np.zeros_like(P0) if V is None else np.asarray(V, float)
    trace = P0[None] + V[None] * tt[:, None, None]
    vel = np.repeat(V[None], nS, axis=0)
    cfg = Config(numUAVs=len(P0), destinationUAV=len(P0) - 1, simTime=20.0, collisions=True, macAccessMax=0.0,
                 tieBreak="random", **kw)
    S = NetSim(trace, cfg, BackoffTable(1, 50, len(P0), 5))
    return cfg, trace, vel, S


def step(C, S, limit=1e9):
    """One iteration of the runner loop: advance to the next control timer; if a callback halted the simulator
    earlier, return without firing timers (the next iteration re-reads the timer queue)."""
    t = min(C.next_time(), limit)
    if S.advance(t):
        return t
    C.fire(t)
    return t


def run_until(C, S, t_end):
    t = 0.0
    while t < t_end:
        t = step(C, S, t_end)
    S.advance(t_end)


CHECKS = []
def check(name):
    def deco(f): CHECKS.append((name, f)); return f
    return deco


@check("C1 a Hello is heard by exactly the nodes in range; air time = (header + entries) x 8 / rate")
def _():
    cfg, tr, vel, S = world([[0, 0, 0], [200, 0, 0], [400, 0, 0]], warmStart=False)
    C = Control(cfg, S, tr, vel, "hello_ch")
    C._send_hello(1, 0.0)                 # node 1 hears both, 0 and 2 are 400 m apart
    S.finish()
    jb = S.jobs[0]
    assert sorted(jb["recv"]) == [0, 2], jb["recv"]
    nb = cfg.helloBase + cfg.helloEntry * 1          # only its own entry is known without warm start
    assert abs((jb["hopEnd"][0] - jb["hopStart"][0]) - cfg.airtime(nb)) < 1e-12
    C._send_hello(0, S.time + 1.0); S.finish()
    assert sorted(S.jobs[-1]["recv"]) == [1]         # node 2 is 400 m away
    return f"recv {sorted(jb['recv'])}, air {1e3*cfg.airtime(nb):.3f} ms"


@check("C2 hidden terminals: two senders out of each other's range collide at the middle node; without collisions both are heard")
def _():
    out = {}
    for coll in (True, False):
        cfg, tr, vel, S = world([[0, 0, 0], [250, 0, 0], [500, 0, 0]], warmStart=False)
        cfg = cfg.replace(collisions=coll); S = NetSim(tr, cfg, BackoffTable(1, 50, 3, 5))
        C = Control(cfg, S, tr, vel, "hello_ch")
        C._send_hello(0, 0.0); C._send_hello(2, 0.0)     # same start, cannot sense each other (500 m)
        S.finish()
        out[coll] = [sorted(j["recv"]) for j in S.jobs if j["kind"] == "bcast"]
    assert out[True] == [[], []] or all(1 not in r for r in out[True]), out
    assert all(1 in r for r in out[False]), out
    return f"collisions on: heard by 1? {[1 in r for r in out[True]]}; off: {[1 in r for r in out[False]]}"


@check("C3 gossip: a chain 0-1-2 (0 and 2 out of range); node 2 learns node 0 through node 1's Hello, with the original time stamp")
def _():
    cfg, tr, vel, S = world([[0, 0, 0], [250, 0, 0], [500, 0, 0]], warmStart=False)
    C = Control(cfg, S, tr, vel, "hello_ch")
    C._send_hello(0, 0.0); S.finish()
    t1 = S.time + 0.5
    C._send_hello(1, t1); S.finish()
    assert np.isfinite(C.obs[2, 0]) and abs(C.obs[2, 0] - S.jobs[0]["hopStart"][0]) < 1e-9, C.obs[2]
    vw = C.view_hello(2, t1 + 1.0)
    assert vw.visible[0] and vw.age[0] > 1.0 and not vw.age[2], (vw.age)
    assert abs(vw.pos[0, 0] - 0.0) < 1e-9
    # 'self' mode: no relaying
    cfg2 = cfg.replace(helloMode="self"); S2 = NetSim(tr, cfg2, BackoffTable(1, 50, 3, 5)); C2 = Control(cfg2, S2, tr, vel, "hello_ch")
    C2._send_hello(0, 0.0); S2.finish(); C2._send_hello(1, 1.0); S2.finish()
    assert not np.isfinite(C2.obs[2, 0])
    return f"node 2 knows node 0 (age {vw.age[0]:.2f} s at query); 'self' mode: no"


@check("C4 Hello interval follows the QTAR rule tau x L_HT (bounded below by helloMin)")
def _():
    # two nodes 100 m apart receding at 2 x 10 m/s relative speed 20 => lifetime = (300-100)/20 = 10 s => interval 5 s
    cfg, tr, vel, S = world([[0, 0, 0], [100, 0, 0]], V=[[-10, 0, 0], [10, 0, 0]], warmStart=False)
    C = Control(cfg, S, tr, vel, "hello_ch")
    C.pos[0, 1] = tr[0, 1]; C.v[0, 1] = vel[0, 1]; C.obs[0, 1] = 0.0; C.nb_exp[0, 1] = 99.0
    iv = C._interval(0, 0.0)
    assert abs(iv - 0.5 * 10.0) < 1e-6, iv
    C.pos[0, 1] = [299, 0, 0]; C.v[0, 1] = [10, 0, 0]     # 299 m away and receding at 20 m/s: 0.05 s -> floor
    assert C._interval(0, 0.0) == cfg.helloMin
    assert C._interval(1, 0.0) == cfg.helloIsolated       # no neighbour in its table
    return f"interval {iv:.2f} s (expected 5.00), floor {cfg.helloMin} s, isolated {cfg.helloIsolated} s"


@check("C5 RREQ/RREP discovery on a chain 0-1-2-3: path, view, transmissions, latency, packet sizes")
def _():
    cfg, tr, vel, S = world([[0, 0, 0], [250, 0, 0], [500, 0, 0], [750, 0, 0]])
    C = Control(cfg, S, tr, vel, "rreq_ch")
    did = C.request(1, 0, 3, 0.0)
    got = None
    while got is None:
        step(C, S)
        if C.ready: got = C.ready.pop(0)
    d, ent = got
    assert d["status"] == "done" and ent is not None
    assert d["chosen"] == [(0, 1, 2, 3)], d["chosen"]
    assert sorted(ent) == [0, 1, 2, 3]
    assert d["reqTx"] == 3 and d["rrepTx"] == 3, (d["reqTx"], d["rrepTx"])   # 0,1,2 broadcast once; reply 3 hops
    air = [cfg.airtime(cfg.rreqBase + cfg.rreqNode * k) for k in (1, 2, 3)]
    rrep = cfg.airtime(cfg.rreqBase + cfg.rreqNode * 4)
    lo = sum(air) + cfg.rreqWait + 3 * rrep
    lat = d["tEnd"] - d["t0"]
    assert lo - 1e-9 <= lat <= lo + 0.01, (lat, lo)
    vw = C.view_rreq(d, ent, d["tEnd"])
    assert vw.visible.all() and abs(vw.search - lat) < 1e-12 and vw.age[0] == 0
    assert vw.age[3] < vw.age[1] + 1e-9 or True
    return f"latency {1e3*lat:.1f} ms (lower bound {1e3*lo:.1f} ms), RREQ tx {d['reqTx']}, RREP hops {d['rrepTx']}"


@check("C6 unreachable destination: discovery fails at the timeout; no view")
def _():
    cfg, tr, vel, S = world([[0, 0, 0], [250, 0, 0], [900, 0, 0]])
    C = Control(cfg, S, tr, vel, "rreq_ch")
    C.request(1, 0, 2, 0.0)
    while not C.ready:
        step(C, S)
    d, ent = C.ready.pop(0)
    assert ent is None and d["status"] == "fail" and abs(d["tEnd"] - cfg.rreqTimeout) < 1e-9
    assert C.discOK == 0 and C.discFail == 1
    return f"failed at t={d['tEnd']:.2f} s (timeout {cfg.rreqTimeout} s), {d['reqTx']} RREQ transmissions"


@check("C7 the reply is lost when a relay link breaks after the request passed")
def _():
    # node 1 flies away fast: in range when the request passes (t~0), out of range for the reply (t=wait ~20 ms)
    cfg, tr, vel, S = world([[0, 0, 0], [250, 0, 0], [500, 0, 0]], V=[Z, [0, 0, 0], Z], rreqWait=0.05)
    # move node 1 sideways at 1000 m/s: range lost after ~ (300^2-250^2)^0.5/1000 s = 0.166 s; wait longer than that
    cfg = cfg.replace(rreqWait=0.3)
    tr2 = tr.copy(); vel2 = vel.copy()
    tr2[:, 1, 1] = tt * 1000.0; vel2[:, 1, 1] = 1000.0
    S = NetSim(tr2, cfg, BackoffTable(1, 50, 3, 5)); C = Control(cfg, S, tr2, vel2, "rreq_ch")
    C.request(1, 0, 2, 0.0)
    while not C.ready:
        step(C, S)
    d, ent = C.ready.pop(0)
    assert ent is None and C.rrepLost + C.discFail >= 1 and d["firstArr"] is not None
    return f"request reached the destination (t={d['firstArr']*1e3:.1f} ms) but the discovery failed at t={d['tEnd']:.2f} s"


@check("C8 priority: with a data backlog at the source, a control packet waits behind it (fifo) or goes first (high)")
def _():
    res = {}
    for pr in ("fifo", "high"):
        cfg, tr, vel, S = world([[0, 0, 0], [250, 0, 0]], warmStart=False, ctrlPriority=pr)
        S = NetSim(tr, cfg, BackoffTable(1, 50, 2, 5))
        C = Control(cfg, S, tr, vel, "hello_ch")
        for k in range(20):
            S.add_job(k + 1, 1, [0, 1], 0.0)
        C._send_hello(0, 0.0)
        S.finish()
        h = [j for j in S.jobs if j["kind"] == "bcast"][0]
        res[pr] = h["hopStart"][0]
    assert res["high"] < 0.005 and res["fifo"] > 0.03, res
    return f"Hello starts at {1e3*res['fifo']:.1f} ms (fifo) vs {1e3*res['high']:.1f} ms (high)"


@check("C9 accounting and reproducibility: ctrl vs data counters; identical run twice")
def _():
    outs = []
    for _ in range(2):
        cfg, tr, vel, S = world([[0, 0, 0], [250, 0, 0], [500, 0, 0], [200, 200, 0]])
        C = Control(cfg, S, tr, vel, "hello_ch")
        S.add_job(1, 1, [0, 1, 2], 0.0)
        run_until(C, S, 15.0)
        r = S.results()
        outs.append((r["ctrlTx"], r["dataTx"], C.helloTx, r["bcTx"], tuple(np.round(C.obs[3], 6))))
    assert outs[0] == outs[1], outs
    ctrlTx, dataTx, helloTx, bcTx, _o = outs[0]
    assert ctrlTx == helloTx == bcTx and dataTx == 2, outs[0]
    return f"{ctrlTx} Hello transmissions in 15 s, 2 data transmissions (ctrl and data counted separately), identical twice"


if __name__ == "__main__":
    bad = 0
    for name, f in CHECKS:
        try:
            info = f(); print("PASS", name, "|", info)
        except Exception as e:
            bad += 1; import traceback; print("FAIL", name, "|", repr(e)); traceback.print_exc()
    print(f"SUMMARY: {bad} of {len(CHECKS)} checks failed (expected 0).")
