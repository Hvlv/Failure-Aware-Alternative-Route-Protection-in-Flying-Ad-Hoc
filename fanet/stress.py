"""Network-load experiments that do not depend on any second-copy strategy.

Scenario labels: 'LIT-REF' = foreground rate and settings from the cited protocol papers;
'STRESS' = designed by us (higher foreground rate and/or replication-based background traffic).
Background traffic is generated from the foreground message list and the TRUE state at generation
time, before the run, with its own random stream, so it is identical for every strategy.
"""
import numpy as np
from .config import Config
from .mobility import generate_mobility
from .graph import adjacency, select_primary, backup_candidates
from .netsim import NetSim, BackoffTable


def foreground(cfg: Config, interval: float, window: float):
    rng = np.random.default_rng([cfg.seed, 2])
    n = int(np.floor(window / interval + 1e-9)) + 1
    cand = [i for i in range(cfg.numUAVs) if i != cfg.dest()]
    return [dict(id=m, src=int(cand[rng.integers(len(cand))]), dst=cfg.dest(), genTime=(m - 1) * interval,
                 deadline=cfg.messageDeadline) for m in range(1, n + 1)]


def background(cfg: Config, trace, fg, r: int, first_id: int, spread: str = "burst", interval: float = None, cache=None):
    """r background copies per foreground message, along routes from the backup pool of the TRUE
    graph (cycled; the primary if the pool is empty).  Independent of strategies.
    spread='burst'  : all r copies start at the message generation time (original design);
    spread='uniform': copy c starts at gen + (c+0.5)/r * interval (same copies, same total load);
    spread='random' : starts uniform random in [gen, gen+interval) (stream 4).
    Routes are always computed on the true graph at the copy's own start time, so both arms use
    valid routes; only the timing differs."""
    jobs, mid = [], first_id
    if r <= 0:
        return jobs
    if spread == "flows":
        return _flows(cfg, trace, fg, r, first_id, interval, cache)
    iv = interval if interval else (fg[1]["genTime"] - fg[0]["genTime"] if len(fg) > 1 else 2.0)
    rng = np.random.default_rng([cfg.seed, 4])       # stream 4 = background traffic timing
    cache = {} if cache is None else cache
    for m in fg:
        for c in range(r):
            if spread == "burst":
                st = m["genTime"]
            elif spread == "uniform":
                st = m["genTime"] + (c + 0.5) / r * iv
            elif spread == "random":
                st = m["genTime"] + rng.random() * iv
            else:
                raise ValueError(spread)
            k = int(round(st / cfg.dt))
            key = (m["src"], k)
            if key not in cache:
                rt = select_primary(trace[k], cfg, m["src"], m["dst"])
                cache[key] = None if not rt["exists"] else (
                    backup_candidates(trace[k], cfg, rt["route"], m["src"], m["dst"])["candidates"] or [rt["route"]])
            pool = cache[key]
            if pool is None:
                continue
            jobs.append(dict(id=mid, route=pool[c % len(pool)], start=st, msg=m["id"], c=c)); mid += 1
    jobs.sort(key=lambda b: (b["start"], b["id"]))
    return jobs


def _flows(cfg, trace, fg, r, first_id, interval, cache):
    """Independent background traffic (item 3, controlled comparison): per foreground message slot, r packets between RANDOM
    source/destination pairs of the network at uniform random times in [gen, gen+interval); the route is the shortest
    route of the true graph at the packet's own start.  Same packet count as the replication background (r per message
    slot) but spread over the network and unrelated to the foreground source: relays are loaded, not only the source.
    Uses stream 4 (background timing); identical for all strategies."""
    jobs, mid = [], first_id
    iv = interval if interval else 2.0
    N = cfg.numUAVs
    rng = np.random.default_rng([cfg.seed, 4])
    cache = {} if cache is None else cache
    for m in fg:
        for c in range(r):
            src = int(rng.integers(N)); dst = int(rng.integers(N - 1)); dst = dst + 1 if dst >= src else dst
            st = m["genTime"] + rng.random() * iv
            k = int(round(st / cfg.dt)); key = (src, dst, k)
            if key not in cache:
                rt = select_primary(trace[k], cfg, src, dst)
                cache[key] = rt["route"] if rt["exists"] else None
            if cache[key] is None:
                continue
            jobs.append(dict(id=mid, route=cache[key], start=st, msg=m["id"], c=c)); mid += 1
    jobs.sort(key=lambda b: (b["start"], b["id"]))
    return jobs


def run_primary_only(cfg: Config, interval: float, r: int, window: float, label: str, spread: str = "burst"):
    """Foreground primaries + background copies through the delivery simulator.
    cfg.simTime is set to the traffic window."""
    c = cfg.replace(simTime=window, maxEvalDeadline=cfg.messageDeadline)
    trace, _, _ = generate_mobility(c, window + c.messageDeadline + c.traceSlack)
    fg = foreground(c, interval, window)
    bg = background(c, trace, fg, r, first_id=len(fg) + 1, spread=spread, interval=interval)
    S = NetSim(trace, c, BackoffTable(c.seed, len(fg) + len(bg) + 5, c.numUAVs, c.retryLimit + 1))
    fgjob, noroute = {}, 0
    for m in fg:
        k = int(round(m["genTime"] / c.dt))
        rt = select_primary(trace[k], c, m["src"], m["dst"])
        if not rt["exists"]:
            noroute += 1; continue
        fgjob[m["id"]] = S.add_job(m["id"], 1, rt["route"], m["genTime"])
    for b in bg:
        S.add_job(b["id"], 2, b["route"], b["start"])
    S.finish()
    res = S.results()
    jobs = res["job"]
    D = c.messageDeadline
    gen = {m["id"]: m["genTime"] for m in fg}
    timely = sum(1 for mid, j in fgjob.items() if jobs[j]["delivered"] and jobs[j]["arrival"] <= gen[mid] + D)
    delays = np.array([jobs[j]["delay"] for j in fgjob.values() if jobs[j]["delivered"]])
    um, ux, _ = S.utilization(0.0, window)
    qs = S.queue_stats(0, window)
    hops_done = sum(sum(1 for x in jb["hopEnd"] if x == x) for jb in jobs)
    nf = len(fg)
    return dict(label=label, spread=spread, seed=c.seed, collisions=c.collisions, interval=interval, r=r,
                fgMsgs=nf, noRoute=noroute, bgPackets=len(bg),
                offeredPktPerS=(nf + len(bg)) / window,
                timelyShare=timely / nf, deliveredShare=len(delays) / nf,
                dropShareFg=sum(1 for j in fgjob.values() if jobs[j]["status"] == 2) / nf,
                unresolvedFg=sum(1 for j in fgjob.values() if jobs[j]["status"] in (0, 3)),
                delayMedian=float(np.median(delays)) if len(delays) else float("nan"),
                delayP95=float(np.percentile(delays, 95)) if len(delays) else float("nan"),
                utilMean=um, utilMax=ux, queueMeanPerNode=qs["meanPerNode"], queueMaxAtNode=qs["maxAtNode"],
                dataTx=res["dataTx"], ackTx=res["ackTx"], retransmissions=res["dataTx"] - hops_done,
                collisionCount=res["collisions"], rangeFail=res["rangeFail"],
                dropAll=sum(1 for jb in jobs if jb["status"] == 2) / max(len(jobs), 1))
