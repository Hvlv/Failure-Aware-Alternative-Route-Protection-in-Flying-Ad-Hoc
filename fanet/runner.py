"""Experiment runner (stages S1-S8): shared external conditions, one strategy run, per-message log.

prepare()      builds everything that must be IDENTICAL for all strategies of a seed/scenario:
               mobility trace, foreground messages, background (replication) traffic, Hello
               schedule, MAC backoff table.  (Supervisor: same external conditions for all strategies.)
run_strategy() runs one strategy through the delivery simulator, interleaving decisions with the
               simulation (decisions see the simulator's backlog at decision time).
"""
import heapq
import numpy as np
from .mobility import generate_mobility
from .graph import adjacency, select_primary_A, backup_candidates_A
from .netsim import NetSim, BackoffTable
from .info import InfoSource
from .control import Control
from .strategies import RouteEval, choose, STRATEGIES
from .stress import foreground, background


def prepare(cfg, interval=2.0, window=120.0, r=0, spread="burst"):
    c = cfg.replace(simTime=window, maxEvalDeadline=cfg.messageDeadline, messageIntervalSec=interval)
    D = c.messageDeadline
    trace, _, vel = generate_mobility(c, window + 2 * D + c.traceSlack)
    fg = foreground(c, interval, window)
    bg = background(c, trace, fg, r, len(fg) + 1, spread, interval)
    table = BackoffTable(c.seed, len(fg) + len(bg) + 5, c.numUAVs, c.retryLimit + 1)
    return dict(cfg=c, trace=trace, vel=vel, fg=fg, bg=bg, info=InfoSource(c, trace, vel), table=table,
                window=window, interval=interval, r=r, spread=spread)


def with_cfg(ex, **kw):
    """Same external conditions (trace, messages, background, backoff table), different decision settings."""
    c = ex["cfg"].replace(**kw)
    e2 = dict(ex); e2["cfg"] = c
    if ("infoModel" in kw and kw["infoModel"] != ex["cfg"].infoModel) or ("helloTau" in kw):
        e2["info"] = InfoSource(c, ex["trace"], ex["vel"])
    return e2


def _view_graph(view, cfg):
    A = adjacency(view.pos, cfg.communicationRange)
    inv = ~view.visible
    A[inv, :] = False; A[:, inv] = False
    return A


INF = float("inf")


def _queue_fn(S, c, v, src, tD):
    """Queue-length knowledge used for the predicted hop delays (c.queueInfo, only with delayModel='backlog').
    ideal   true queue of every node now (idealised);  delayed  true queue queueAge ago;
    local   own queue exact, every other node assumed unloaded;  table  own queue exact, other nodes as
    reported in the view (Hello / RREP entries; analytic views carry none -> unloaded);  none  all unloaded."""
    if c.delayModel != "backlog" or c.queueInfo == "none":
        return lambda u: 0
    qi = c.queueInfo
    if qi == "ideal":
        return S.queue_len
    if qi == "delayed":
        return lambda u: S.queue_at(u, max(tD - c.queueAge, 0.0))
    if qi == "local":
        return lambda u: S.queue_len(u) if u == src else 0
    if qi == "table":
        return lambda u: S.queue_len(u) if u == src else (float(v.q[u]) if (v.q is not None and v.visible[u]) else 0)
    raise ValueError(qi)


def run_strategy(ex, strategy, collect_msgs=True):
    c, trace, vel, fg, bg, info = ex["cfg"], ex["trace"], ex["vel"], ex["fg"], ex["bg"], ex["info"]
    D, R = c.messageDeadline, c.communicationRange
    S = NetSim(trace, c, ex["table"])
    S.recordQ = (c.queueInfo == "delayed")
    ctrl = Control(c, S, trace, vel, c.infoModel) if c.infoModel in ("hello_ch", "rreq_ch") else (
        Control(c, S, trace, vel, "hello_ch") if c.injectCtrl == "hello" else None)
    fgd = {m["id"]: m for m in fg}
    rec = {m["id"]: dict(msg=m["id"], gen=m["genTime"], src=m["src"], tries=0, search=0.0, rreqTx=0, status="open",
                         tDec=float("nan"), hasRoute=False, risk=False, copy=False, replaced=False, why="",
                         nCand=0, nFeas=0, P=None, B=None, LP=float("nan"), TP=float("nan"), LB=float("nan"),
                         TB=float("nan"), AM=float("nan"), slack=float("nan"), pj=-1, bj=-1,
                         Lhop="", dhat="", ageMax=float("nan"), ageMean=float("nan"), qHat="", qTrue="", repl=0) for m in fg}
    ev, seq = [], 0
    for m in fg:
        heapq.heappush(ev, (m["genTime"], seq, "gen", m["id"], None)); seq += 1
    prebuilt = c.replicaTiming == "prebuilt"
    bgl = bg if prebuilt else []
    bi, extra_used, nbg = 0, 0, len(bgl)
    rep_cache = {}
    nrep = [0]

    def feed_bg(t, strict=False):
        nonlocal bi
        while bi < nbg and (bgl[bi]["start"] < t - 1e-12 if strict else bgl[bi]["start"] <= t + 1e-12):
            b = bgl[bi]; S.add_job(b["id"], 2, b["route"], b["start"]); bi += 1

    def inject_replicas(mid, t0):
        """at_gen / after_discovery: the r background copies of message mid, starting from t0."""
        nonlocal seq
        if prebuilt or ex["r"] <= 0:
            return
        m = fgd[mid]
        jobs = background(c, trace, [dict(m, genTime=t0)], ex["r"], 0, ex["spread"], ex["interval"], cache=rep_cache)
        for b in jobs:
            rec[mid]["repl"] += 1
            if b["start"] <= S.time + 1e-12:
                S.add_job(mid, 2, b["route"], max(b["start"], S.time), key=("rep", mid, b["c"]))
            else:
                heapq.heappush(ev, (b["start"], seq, "rep", mid, b)); seq += 1

    def process_ready():
        nonlocal seq
        while ctrl.ready:
            d, ent = ctrl.ready.pop(0)
            mid = d["mid"]; R_ = rec[mid]
            R_["rreqTx"] += d["reqTx"] + d["rrepTx"]
            if ent is not None:
                vw = ctrl.view_rreq(d, ent, d["tEnd"])
                R_["search"] += vw.search
                heapq.heappush(ev, (d["tEnd"], seq, "dec", mid, vw)); seq += 1
            else:
                R_["search"] += d["tEnd"] - d["t0"]
                m = fgd[mid]
                if c.noRoutePolicy == "wait" and d["tEnd"] + c.rreqRetry <= m["genTime"] + D - c.hop_mean():
                    heapq.heappush(ev, (d["tEnd"] + c.rreqRetry, seq, "gen", mid, None)); seq += 1
                else:
                    R_["status"] = "noRoute"

    def handle(t, kind, mid, payload):
        nonlocal seq, extra_used
        if kind == "rep":
            S.add_job(mid, 2, payload["route"], max(t, S.time), key=("rep", mid, payload["c"]))
            return
        m, R_ = fgd[mid], rec[mid]
        if kind == "gen" and c.replicaTiming == "at_gen" and R_["tries"] == 0 and not R_["repl"]:
            inject_replicas(mid, t)            # independent background traffic: starts at generation, needs no route
        if kind == "gen":
            if c.infoModel == "rreq_ch":
                ctrl.request(mid, m["src"], m["dst"], t); R_["tries"] += 1
                return
            if c.infoModel == "hello_ch":
                v = ctrl.view_hello(m["src"], t)
            else:
                v = info.view(t, m["src"], m["dst"])
                R_["search"] += v.search; R_["rreqTx"] += v.ctrlTx
            R_["tries"] += 1
            if v.tDec > t + 1e-12:
                heapq.heappush(ev, (v.tDec, seq, "dec", mid, v)); seq += 1
                return
        else:
            v = payload
        tD = v.tDec
        d_rem = m["genTime"] + D - tD
        if d_rem <= 0:
            R_["status"] = "expired"; return
        A = _view_graph(v, c)
        sp = select_primary_A(A, m["src"], m["dst"])
        if not sp["exists"]:
            if c.noRoutePolicy == "wait" and tD + c.pollInterval <= m["genTime"] + D - c.hop_mean():
                heapq.heappush(ev, (tD + c.pollInterval, seq, "gen", mid, None)); seq += 1
            else:
                R_["status"] = "noRoute"
            return
        P = sp["route"]
        need = strategy != "primary_only" or c.primaryPolicy == "feasible_first"   # primary_only never needs a pool
        cands = backup_candidates_A(A, P, m["src"], m["dst"])["candidates"] if need else []
        if c.primaryPolicy == "feasible_first":
            # strategy-independent: feasibility with unloaded delays only
            cu = c.replace(delayModel="unloaded")
            opts = [P] + cands
            ok = [r_ for r_ in opts if RouteEval(r_, v, cu, d_rem, lambda u: 0).feasible]
            if ok:
                best = min(ok, key=lambda r_: len(r_))      # shortest feasible (stable: first of equals)
                if best != P:
                    P = best
                    cands = backup_candidates_A(A, P, m["src"], m["dst"])["candidates"]
        bl = _queue_fn(S, c, v, m["src"], tD)
        Pe = RouteEval(P, v, c, d_rem, bl)
        Ce = [RouteEval(b, v, c, d_rem, bl) for b in cands]
        dec = choose(strategy, Pe, Ce, v, c)
        cp = dec["copy"]
        if cp is not None and c.extraBudget >= 0 and extra_used + cp.hops > c.extraBudget and not dec["replace"]:
            cp = None; dec["why"] = "extra budget exhausted"
        vis_ages = v.age[v.visible]
        R_.update(tDec=tD, hasRoute=True, risk=dec["risk"], nCand=len(cands), nFeas=dec["nFeasible"], why=dec["why"],
                  P=P, LP=Pe.Lcap, TP=Pe.T, slack=Pe.slack, status="sent",
                  Lhop=";".join(f"{x:.3f}" for x in Pe.linkL), dhat=";".join(f"{x:.4f}" for x in Pe.hd),
                  qHat=";".join(f"{bl(u):.0f}" for u in P[:-1]), qTrue=";".join(str(S.queue_len(u)) for u in P[:-1]),
                  ageMax=float(vis_ages.max()) if len(vis_ages) else float("nan"),
                  ageMean=float(vis_ages.mean()) if len(vis_ages) else float("nan"))
        if cp is not None and dec["replace"]:
            R_["pj"] = S.add_job(mid, 1, cp.route, tD)
            R_.update(replaced=True, B=cp.route, LB=cp.Lcap, TB=cp.T, AM=cp.Lcap - Pe.Lcap)
        else:
            R_["pj"] = S.add_job(mid, 1, P, tD)
            if cp is not None:
                R_["bj"] = S.add_job(mid, 2, cp.route, tD); extra_used += cp.hops
                R_.update(copy=True, B=cp.route, LB=cp.Lcap, TB=cp.T, AM=cp.Lcap - Pe.Lcap)
        if c.replicaTiming == "after_discovery":
            inject_replicas(mid, tD)

    while True:
        if ctrl is not None and ctrl.ready:
            process_ready(); continue
        te = ev[0][0] if ev else INF
        if te == INF and not (ctrl is not None and ctrl.n_open > 0):
            break
        tc = ctrl.next_time() if ctrl is not None else INF
        t = min(te, tc)
        if ctrl is None:                                     # analytic information models: legacy order of operations
            if te == INF:
                break
            t, _, kind, mid, payload = heapq.heappop(ev)
            fgfirst = c.tieBreak == "fg_first" and kind in ("gen", "dec")
            feed_bg(t, strict=fgfirst); S.advance(t)
            handle(t, kind, mid, payload)
            if fgfirst:
                feed_bg(t)
            continue
        # channel-based control plane: advance in small steps so that callbacks (a finished discovery) are
        # handled at their own time, and background packets enter the queues at their own start time
        t_adv = t
        if bi < nbg and bgl[bi]["start"] < t - 1e-12:
            t_adv = bgl[bi]["start"]
        if S.advance(t_adv):
            continue
        feed_bg(t_adv)
        if t_adv < t - 1e-12:
            continue
        ctrl.fire(t)
        if ctrl.ready:
            continue
        while ev and ev[0][0] <= t + 1e-12:
            tt, _, kind, mid, payload = heapq.heappop(ev)
            fgfirst = c.tieBreak == "fg_first" and kind in ("gen", "dec")
            if fgfirst:
                pass
            handle(max(tt, S.time), kind, mid, payload)
            if ctrl.ready:
                break
    feed_bg(INF)
    S.finish()
    res = S.results()
    jobs = res["job"]
    # ---- per-message outcome
    rows, delays, late = [], [], 0
    for mid, R_ in rec.items():
        m = fgd[mid]; dl = m["genTime"] + D
        pj, bj = R_["pj"], R_["bj"]
        def info_(j):
            if j < 0:
                return False, False, float("nan"), 0, 0, 0.0, 0.0, 0.0, -1, float("nan")
            jb = jobs[j]
            done = sum(1 for x in jb["hopEnd"] if x == x)
            return (jb["delivered"], bool(jb["delivered"] and jb["arrival"] <= dl + 1e-12), jb["arrival"],
                    jb["attempts"], done, jb["waitQueue"], jb["waitChannel"], jb["access"],
                    jb["dropHop"], jb["dropEnd"] if jb["status"] == 2 else float("nan"))
        pd_, pt, pa, patt, pdone, pwq, pwc, pac, pdh, pde = info_(pj)
        bd_, bt, ba, batt, bdone, bwq, bwc, bac, _bdh, _bde = info_(bj)
        arr = [a for a, d_ in ((pa, pd_), (ba, bd_)) if d_]
        first = min(arr) if arr else float("nan")
        R_["pHopEnd"] = ";".join(f"{x:.4f}" for x in jobs[pj]["hopEnd"]) if pj >= 0 else ""
        R_["pHopStart"] = ";".join(f"{x:.4f}" for x in jobs[pj]["hopStart"]) if pj >= 0 else ""
        R_["pHopAtt"] = ";".join(str(x) for x in jobs[pj]["hopAtt"]) if pj >= 0 else ""
        R_["pRangeFail"] = jobs[pj]["nRange"] if pj >= 0 else 0
        R_["pCollFail"] = jobs[pj]["nColl"] if pj >= 0 else 0
        R_["bHopEnd"] = ";".join(f"{x:.4f}" for x in jobs[bj]["hopEnd"]) if bj >= 0 else ""
        R_.update(primDelivered=pd_, primTimely=pt, primArr=pa, backDelivered=bd_, backTimely=bt, backArr=ba,
                  delivered=bool(arr), timely=bool(pt or bt), firstArr=first, delay=first - m["genTime"] if arr else float("nan"),
                  primDropHop=pdh, primDropTime=pde, primAtt=patt, backAtt=batt, primAck=pdone, backAck=bdone, waitQ=pwq + bwq, waitCh=pwc + bwc, access=pac + bac)
        if R_["status"] in ("noRoute", "expired", "open") and not arr:
            R_["timely"] = False
        R_["P"] = "-".join(map(str, R_["P"])) if R_["P"] else ""
        R_["B"] = "-".join(map(str, R_["B"])) if R_["B"] else ""
        rows.append(R_)
    n = len(rows)
    timely = sum(r_["timely"] for r_ in rows)
    dly = np.array([r_["delay"] for r_ in rows if r_["delivered"]])
    um, ux, _ = S.utilization(0.0, ex["window"])
    qs = S.queue_stats(0.0, ex["window"])
    hello = info.hello_count(ex["window"])
    summ = dict(strategy=strategy, seed=c.seed, window=ex["window"], interval=ex["interval"], r=ex["r"], spread=ex["spread"],
                collisions=c.collisions, infoModel=c.infoModel, delayModel=c.delayModel, primaryPolicy=c.primaryPolicy,
                noRoutePolicy=c.noRoutePolicy, theta=c.mobilityThreshold, deadline=D, nMsgs=n,
                TDR=timely / n, deliveredShare=float(np.mean([r_["delivered"] for r_ in rows])),
                lateShare=float(np.mean([r_["delivered"] and not r_["timely"] for r_ in rows])),
                noRouteShare=float(np.mean([r_["status"] in ("noRoute", "expired") for r_ in rows])),
                delayMedian=float(np.median(dly)) if len(dly) else float("nan"),
                delayP95=float(np.percentile(dly, 95)) if len(dly) else float("nan"),
                copies=sum(r_["copy"] for r_ in rows), replaced=sum(r_["replaced"] for r_ in rows),
                riskFlags=sum(r_["risk"] for r_ in rows),
                unnecessary=sum(r_["copy"] and r_["primTimely"] for r_ in rows),
                rescued=sum(r_["copy"] and (not r_["primTimely"]) and r_["backTimely"] for r_ in rows),
                bothFail=sum(r_["copy"] and (not r_["primTimely"]) and (not r_["backTimely"]) for r_ in rows),
                bothTimely=sum(r_["copy"] and r_["primTimely"] and r_["backTimely"] for r_ in rows),
                onlyBackup=sum(r_["copy"] and (not r_["primTimely"]) and r_["backTimely"] for r_ in rows),
                onlyPrimary=sum(r_["copy"] and r_["primTimely"] and (not r_["backTimely"]) for r_ in rows),
                fgData=sum(r_["primAtt"] + r_["backAtt"] for r_ in rows), extraData=sum(r_["backAtt"] for r_ in rows),
                fgAck=sum(r_["primAck"] + r_["backAck"] for r_ in rows),
                helloTx=hello, rreqTx=sum(r_["rreqTx"] for r_ in rows),
                searchTimeMean=float(np.mean([r_["search"] for r_ in rows])),
                waitQ=sum(r_["waitQ"] for r_ in rows), waitCh=sum(r_["waitCh"] for r_ in rows),
                bgJobs=len(bg), totalDataTx=res["dataTx"], busyTime=res["busyTime"], utilMean=um, utilMax=ux,
                queueMeanPerNode=qs["meanPerNode"], queueMaxAtNode=qs["maxAtNode"],
                collisionCount=res["collisions"], rangeFail=res["rangeFail"])
    summ.update(replicaTiming=c.replicaTiming, queueInfo=c.queueInfo, ctrlTx=res["ctrlTx"], ctrlBusy=res["ctrlBusy"])
    if ctrl is not None:
        st = ctrl.stats(ex["window"])
        summ.update(st)
        ages = [r_["ageMean"] for r_ in rows if r_["ageMean"] == r_["ageMean"]]
        summ["viewAgeMean"] = float(np.mean(ages)) if ages else float("nan")
    return summ, (rows if collect_msgs else None)
