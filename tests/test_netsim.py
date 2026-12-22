"""Delivery simulator checks T1-T18 (port of test_module7a.m) on hand-built geometry."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from fanet.config import Config
from fanet.netsim import NetSim, BackoffTable, DELIVERED, DROPPED, TRACE_END
from fanet.mobility import generate_run_inputs, generate_mobility, generate_messages

cfg = Config()
dt, nS = 0.1, 101
tt = np.arange(nS) * dt
TX = 512 * 8 / 2e6
cfgT = cfg.replace(macAccessMax=0.0)
near = lambda a, b: abs(a - b) < 1e-9


def mk(P0, V):
    P0, V = np.asarray(P0, float), np.asarray(V, float)
    return P0[None] + V[None] * tt[:, None, None]


def run(trace, c, jobs):
    S = NetSim(trace, c, BackoffTable(c.seed, 200, 20, 6))
    for (m, ty, route, st) in jobs:
        S.add_job(m, ty, route, st)
    S.finish()
    return S, S.results()


def on_time(r, gen, D):
    return any(j["arrival"] <= gen + D for j in r["job"] if j["delivered"])


CHECKS = []
def check(name):
    def deco(f):
        CHECKS.append((name, f)); return f
    return deco


@check("T1 direct route in range: one transmission, 1 attempt, 1 ack")
def t1():
    S, r = run(mk([[0,0,0],[100,0,0]], np.zeros((2,3))), cfgT, [(1,1,[0,1],1.0)])
    j = r["job"][0]
    return j["delivered"] and near(j["arrival"], 1.0 + TX) and j["attempts"] == 1 and r["ackTx"] == 1 and j["retries"] == 0

@check("T2 two hops: arrival = start + 2 tx; hop 2 starts when hop 1 ends")
def t2():
    S, r = run(mk([[0,0,0],[200,0,0],[400,0,0]], np.zeros((3,3))), cfgT, [(1,1,[0,1,2],1.0)])
    j = r["job"][0]
    return near(j["arrival"], 1.0 + 2*TX) and near(j["hopStart"][1], j["hopEnd"][0])

@check("T3 no route: nothing is sent")
def t3():
    S, r = run(mk([[0,0,0],[500,0,0]], np.zeros((2,3))), cfgT, [])
    return r["dataTx"] == 0 and len(r["job"]) == 0

P4 = [[0,0,0],[100,0,0],[250,0,0]]; V4 = [[0,0,0],[100,0,0],[100,0,0]]

@check("T4 link 1-2 breaks right after the packet crossed it: delivered")
def t4():
    S, r = run(mk(P4, V4), cfgT, [(1,1,[0,1,2],1.99)])
    return r["job"][0]["delivered"] and S.dist(0, 1, 2.5) > 300 and r["job"][0]["attempts"] == 2

@check("T5 link out of range: 1+retryLimit attempts then dropped at hop 1")
def t5():
    S, r = run(mk(P4, V4), cfgT, [(1,1,[0,1,2],2.05)])
    j = r["job"][0]
    return (not j["delivered"]) and j["status"] == DROPPED and j["attempts"] == 4 and j["dropHop"] == 1 and j["retries"] == 4

P6 = [[0,0,0],[200,0,0],[150,100,0],[400,0,0]]; V6 = [[0,0,0],[0,300,0],[0,0,0],[0,0,0]]

@check("T6 shared relay failure: primary and backup both lost")
def t6():
    S, r = run(mk(P6, V6), cfgT, [(1,1,[0,1,3],1.0),(1,2,[0,2,1,3],1.0)])
    a, b = r["job"]
    return (not a["delivered"]) and (not b["delivered"]) and b["dropHop"] == 3

@check("T7 relay-disjoint backup rescues: only the backup arrives on time")
def t7():
    S, r = run(mk(P6, V6), cfgT, [(1,1,[0,1,3],1.0),(1,2,[0,2,3],1.0)])
    a, b = r["job"]
    return (not a["delivered"]) and b["delivered"] and on_time(r, 1.0, 0.5)

@check("T8 late backup: delivered but after a 10 ms deadline (waits while primary retries)")
def t8():
    S, r = run(mk(P6, V6), cfgT, [(1,1,[0,1,3],1.0),(1,2,[0,2,3],1.0)])
    b = r["job"][1]
    return b["delivered"] and b["arrival"] > 1.0 + 0.010 and (not on_time(r, 1.0, 0.010)) and b["waitQueue"] > 0

@check("T9 two successful arrivals: both delivered, 4 data tx, counted once")
def t9():
    S, r = run(mk(P6, np.zeros((4,3))), cfgT, [(1,1,[0,1,3],1.0),(1,2,[0,2,3],1.0)])
    a, b = r["job"]
    return a["delivered"] and b["delivered"] and r["dataTx"] == 4 and on_time(r, 1.0, 0.5)

@check("T10 FIFO: arrivals 1+tx, 1+2tx, 1+3tx; queue waits 0, tx, 2tx")
def t10():
    S, r = run(mk([[0,0,0],[100,0,0]], np.zeros((2,3))), cfgT, [(1,1,[0,1],1.0),(2,1,[0,1],1.0),(3,1,[0,1],1.0)])
    j = r["job"]
    return (near(j[0]["arrival"], 1+TX) and near(j[1]["arrival"], 1+2*TX) and near(j[2]["arrival"], 1+3*TX)
            and near(j[1]["waitQueue"], TX) and near(j[2]["waitQueue"], 2*TX) and j[0]["waitQueue"] == 0)

@check("T11 senders within carrier-sense range cannot transmit together")
def t11():
    S, r = run(mk([[0,0,0],[100,0,0],[200,0,0],[300,0,0]], np.zeros((4,3))), cfgT, [(1,1,[0,1],1.0),(2,1,[2,3],1.0)])
    j = r["job"]
    return near(j[1]["hopStart"][0], j[0]["hopEnd"][0]) and near(j[1]["waitChannel"], TX)

@check("T12 senders far apart transmit simultaneously (spatial reuse)")
def t12():
    S, r = run(mk([[0,0,0],[100,0,0],[2000,0,0],[2100,0,0]], np.zeros((4,3))), cfgT, [(1,1,[0,1],1.0),(2,1,[2,3],1.0)])
    j = r["job"]
    return near(j[0]["hopStart"][0], j[1]["hopStart"][0]) and j[1]["waitChannel"] == 0

@check("T13 backoff in (0, 2 ms), repeatable, unchanged by adding a second copy")
def t13():
    cB = cfg.replace(macAccessMax=0.002)
    tr = mk([[0,0,0],[100,0,0],[2000,0,0],[2100,0,0]], np.zeros((4,3)))
    _, a = run(tr, cB, [(7,1,[0,1],1.0)])
    _, b = run(tr, cB, [(7,1,[0,1],1.0)])
    _, c = run(tr, cB, [(7,1,[0,1],1.0),(7,2,[2,3],1.0)])
    ja, jb, jc = a["job"][0], b["job"][0], c["job"][0]
    return 0 < ja["access"] < 0.002 and ja["arrival"] == jb["arrival"] and jc["access"] == ja["access"] and jc["arrival"] == ja["arrival"]

@check("T14 backlog at the source: 2 waiting after the first is sent, then 1")
def t14():
    S = NetSim(mk([[0,0,0],[100,0,0]], np.zeros((2,3))), cfgT, BackoffTable(1, 50, 5, 6))
    for m in (1, 2, 3): S.add_job(m, 1, [0, 1], 1.0)
    S.advance(1.0); b1 = S.backlog(0)
    S.advance(1.0 + TX); b2 = S.backlog(0)
    return b1 == 2 and b2 == 1

@check("T15 trace ends mid-transmission: status 3, never delivered")
def t15():
    S, r = run(mk([[0,0,0],[100,0,0]], np.zeros((2,3))), cfgT, [(1,1,[0,1],9.999)])
    j = r["job"][0]
    return j["status"] == TRACE_END and (not j["delivered"]) and r["dataTx"] == 0

trace_real, vel_real, msgs_real = generate_run_inputs(cfg)

def _random_jobs():
    rng = np.random.default_rng(5)
    nJ = 40; starts = np.sort(10 + 0.05 * rng.random(nJ))
    p10 = trace_real[int(round(10 / cfg.dt))]
    routes = []
    for q in range(nJ):
        while True:
            c = rng.choice(cfg.numUAVs, 3, replace=False)
            if np.linalg.norm(p10[c[0]] - p10[c[1]]) <= 300 and np.linalg.norm(p10[c[1]] - p10[c[2]]) <= 300:
                break
        routes.append([int(x) for x in c])
    return starts, routes

@check("T16 interleaved advance/addJob == adding all jobs first (contention)")
def t16():
    starts, routes = _random_jobs()
    bo = BackoffTable(cfg.seed, 100, cfg.numUAVs, 6)
    S1 = NetSim(trace_real, cfg, bo)
    for q in range(40): S1.add_job(q + 1, 1 + (q + 1) % 2, routes[q], starts[q])
    S1.finish(); r1 = S1.results()
    S2 = NetSim(trace_real, cfg, bo)
    for q in range(40):
        S2.advance(starts[q]); S2.add_job(q + 1, 1 + (q + 1) % 2, routes[q], starts[q])
    S2.finish(); r2 = S2.results()
    a1 = [j["arrival"] for j in r1["job"]]; a2 = [j["arrival"] for j in r2["job"]]
    t16.r1 = r1
    return all((x == y) or (x != x and y != y) for x, y in zip(a1, a2)) and \
        [j["status"] for j in r1["job"]] == [j["status"] for j in r2["job"]] and \
        [j["attempts"] for j in r1["job"]] == [j["attempts"] for j in r2["job"]]

@check("T17 accounting: dataTx = sum attempts; busy = dataTx*tx; acks = successful hops")
def t17():
    r1 = t16.r1
    return (r1["dataTx"] == sum(j["attempts"] for j in r1["job"]) and near(r1["busyTime"], r1["dataTx"] * TX)
            and r1["ackTx"] == sum(sum(1 for x in j["hopEnd"] if x == x) for j in r1["job"]))

@check("T18 extended trace: first 120 s identical to the short trace; covers last message + deadline; 61 messages")
def t18():
    tOld, _, vOld = generate_mobility(cfg)
    msgs = generate_messages(cfg)
    return (np.array_equal(trace_real[:tOld.shape[0]], tOld) and np.array_equal(vel_real[:vOld.shape[0]], vOld)
            and (trace_real.shape[0] - 1) * cfg.dt >= msgs[-1]["genTime"] + cfg.messageDeadline and len(msgs) == 61)


# ------------------------------------------------------------------ collision model (T19-T26)
cfgC = cfg.replace(collisions=True, cwMin=0)        # cwMin=0: first-attempt backoff is always 0 slots -> simultaneous starts
def runC(trace, c, jobs):
    S = NetSim(trace, c, BackoffTable(c.seed, 200, 20, 6))
    for (m, ty, route, st) in jobs: S.add_job(m, ty, route, st)
    S.finish(); return S, S.results()

@check("T19 hidden terminal: senders 500 m apart, receiver between; both fail the first attempt with collisions, both succeed without")
def t19():
    tr = mk([[0,0,0],[250,0,0],[500,0,0]], np.zeros((3,3)))
    S0, r0 = run(tr, cfgT, [(1,1,[0,1],1.0),(2,1,[2,1],1.0)])
    S1, r1 = runC(tr, cfgC, [(1,1,[0,1],1.0),(2,1,[2,1],1.0)])
    return (all(j["attempts"] == 1 for j in r0["job"]) and r0["collisions"] == 0
            and r1["collisions"] >= 2 and all(j["attempts"] > 1 for j in r1["job"]))

@check("T20 same-slot start within carrier-sense range collides (vulnerable window)")
def t20():
    tr = mk([[0,0,0],[50,0,0],[100,0,0],[150,0,0]], np.zeros((4,3)))
    S1, r1 = runC(tr, cfgC, [(1,1,[0,1],1.0),(2,1,[2,3],1.0)])
    return r1["collisions"] >= 2 and r1["job"][0]["attempts"] > 1

@check("T21 simultaneous senders far apart do not collide")
def t21():
    tr = mk([[0,0,0],[100,0,0],[2000,0,0],[2100,0,0]], np.zeros((4,3)))
    S1, r1 = runC(tr, cfgC, [(1,1,[0,1],1.0),(2,1,[2,3],1.0)])
    return r1["collisions"] == 0 and all(j["attempts"] == 1 and j["delivered"] for j in r1["job"])

@check("T22 half duplex: a receiver that is transmitting cannot receive")
def t22():
    tr = mk([[0,0,0],[100,0,0],[200,0,0]], np.zeros((3,3)))
    S1, r1 = runC(tr, cfgC, [(1,1,[0,1],1.0),(2,1,[1,2],1.0)])
    return r1["collisions"] >= 1 and r1["job"][0]["attempts"] > 1

@check("T23 after a collision the retry uses a larger window and the packets are eventually delivered")
def t23():
    tr = mk([[0,0,0],[250,0,0],[500,0,0]], np.zeros((3,3)))
    c = cfg.replace(collisions=True, cwMin=15, retryLimit=7)
    S1 = NetSim(tr, c, BackoffTable(c.seed, 200, 20, 10))
    S1.add_job(1, 1, [0, 1], 1.0); S1.add_job(2, 1, [2, 1], 1.0); S1.finish(); r1 = S1.results()
    return all(j["delivered"] and j["attempts"] > 1 for j in r1["job"]) and r1["collisions"] >= 2

@check("T24 collision mode: every attempt resolved once (dataTx = acks + collisions + range failures); interleaving equals add-all-first")
def t24():
    starts, routes = _random_jobs()
    c = cfg.replace(collisions=True)
    bo = BackoffTable(c.seed, 100, c.numUAVs, 6)
    S1 = NetSim(trace_real, c, bo)
    for q in range(40): S1.add_job(q + 1, 1 + (q + 1) % 2, routes[q], starts[q])
    S1.finish(); r1 = S1.results()
    S2 = NetSim(trace_real, c, bo)
    for q in range(40):
        S2.advance(starts[q]); S2.add_job(q + 1, 1 + (q + 1) % 2, routes[q], starts[q])
    S2.finish(); r2 = S2.results()
    t24.r = r1
    same = all((x["arrival"] == y["arrival"]) or (x["arrival"] != x["arrival"] and y["arrival"] != y["arrival"]) for x, y in zip(r1["job"], r2["job"])) \
        and [j["attempts"] for j in r1["job"]] == [j["attempts"] for j in r2["job"]]
    return same and r1["dataTx"] == r1["ackTx"] + r1["collisions"] + r1["rangeFail"] and not S1.pending

@check("T25 utilization: a node that sends back-to-back is busy ~100% of the time, a far node 0%")
def t25():
    tr = mk([[0,0,0],[100,0,0],[3000,0,0]], np.zeros((3,3)))
    S = NetSim(tr, cfgT, BackoffTable(1, 50, 5, 6))
    for m in range(1, 11): S.add_job(m, 1, [0, 1], 1.0)
    S.finish()
    mean, mx, per = S.utilization(1.0, 1.0 + 10 * TX)
    return abs(per[0] - 1.0) < 1e-6 and abs(per[1] - 1.0) < 1e-6 and per[2] == 0.0

@check("T26 queue statistics: three packets at one node give a maximum queue of 3")
def t26():
    S = NetSim(mk([[0,0,0],[100,0,0]], np.zeros((2,3))), cfgT, BackoffTable(1, 50, 5, 6))
    for m in (1, 2, 3): S.add_job(m, 1, [0, 1], 1.0)
    S.finish(); q = S.queue_stats(0, 2)
    return q["maxAtNode"] == 3 and q["meanTotal"] > 0


def main():
    nfail = 0
    for name, f in CHECKS:
        ok = bool(f())
        nfail += (not ok)
        print(f"   [{'PASS' if ok else 'FAIL'}] {name}")
    print(f"\nSUMMARY: {nfail} of {len(CHECKS)} checks failed (expected 0).")
    r1 = t16.r1
    d = [j for j in r1["job"] if j["delivered"]]
    print(f"Info: 40 clustered 2-hop packets: delivered {len(d)}, dropped {sum(j['status']==DROPPED for j in r1['job'])}, "
          f"mean queue wait {1000*np.mean([j['waitQueue'] for j in r1['job']]):.1f} ms, "
          f"mean channel deferral {1000*np.mean([j['waitChannel'] for j in r1['job']]):.1f} ms, "
          f"mean delay {1000*np.mean([j['delay'] for j in d]):.1f} ms")
    return nfail

if __name__ == "__main__":
    sys.exit(1 if main() else 0)
