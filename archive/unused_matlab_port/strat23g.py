"""[GOLDEN-EXPORT COPY of strat23.py: identical decisions; snapshots extended for the MATLAB equivalence test (docs/25). Not used for any statistical result.]
Phase 2/3 driver: the six ORIGINAL strategies (fanet.strategies.choose, imported unchanged) on top of stock ns-3.

Network mechanisms (all stock ns-3): Gauss-Markov 3-D mobility, 802.11b DCF MAC (queue, CSMA/CA, ACK, retries, hidden terminals),
AODV (RFC 3561 constants) carrying the PRIMARY packet as IP/UDP.
Our additions (the only code that is ours): (1) strategy decision per message from fanet.strategies; (2) source-routed raw-802.11
forwarding of the ONE extra copy / replacement copy along the chosen path; (3) replication-based background copies, same forwarding.
Decision inputs: oracle state of all UAVs at generation time (netsim infoModel='oracle'), true queue lengths (queueInfo='ideal'),
primary route = the AODV route read from the routing tables when one exists, otherwise the min-hop route of the view graph.
"""
import sys, os, json, gzip, heapq, time, csv, dataclasses
import numpy as np
_H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(_H, '..')); sys.path.insert(0, os.path.join(_H, '..', '..')); sys.path.insert(0, _H)
from fanet.config import Config
from fanet.graph import adjacency, select_primary_A, backup_candidates_A
from fanet.strategies import RouteEval, choose, STRATEGIES
from fanet.info import View
import fanet_ns3 as F
F.HERE = _H          # docs/23: load the exp23 header = exp22 header + read-only per-MPDU service-time / queue / channel-busy instrumentation
import pools23 as pools22
import pred23 as PR23      # docs/23 predictors (E1 miss-probability model)      # docs/23 seed pools (module alias keeps the copied code unchanged)
import admission as ADM
import adm17 as A17
import lt2 as L2
from ns import ns

AIR_CLASSES = ('macctl', 'primary', 'aodv', 'arp', 'copy', 'bg', 'report', 'other')
OFFSET = 5.0                     # [IMPL] traffic starts 5 s into the run so that Hello-based neighbour discovery has settled
BG_BASE = 1_000_000              # message ids >= this are background copies
RAW_EXTRA = 28                   # IP 20 + UDP 8: raw frames carry the same bytes on air as the IP primary
FORBIDDEN = range(1001, 1031)
import pools

def ns3_cfg(**kw):
    """netsim Config re-used for the DECISION code only.  Network-dependent numbers come from the ns-3 validation (docs/13)."""
    base = dict(numUAVs=15, communicationRange=300.0, txTime=2.81e-3, macAccessMax=0.0,   # hop_mean = measured unloaded per-hop time [CAL, V5]
                collisions=False, delayModel="backlog", queueInfo="ideal", serviceScale=1.0, mobilityThreshold=1.0,
                messageDeadline=2.0, linkCap=30.0, forceTrigger=False)
    base.update(kw); return Config(**base)

def parse_aodv(tab):
    out = {}
    for ln in tab.splitlines():
        f = ln.split()
        if len(f) >= 6 and f[0].startswith("10.1.0.") and f[1].startswith("10.1.0."):
            out[int(f[0].split('.')[-1]) - 1] = (int(f[1].split('.')[-1]) - 1, f[3], int(f[5]))
    return out

def aodv_path(g, src, dst, N):
    path, cur = [src], src
    for _ in range(N):
        e = parse_aodv(str(g.AodvTable(cur))).get(dst)
        if e is None or e[1] != "UP": return None
        nxt = e[0]
        if nxt in path: return None
        path.append(nxt); cur = nxt
        if cur == dst: return path
    return None

def local_primary(g, src, dst, A):
    """Realistic primary-route estimate (docs/17 item 5): the source knows ONLY its own AODV entry (next hop); the rest of the path is the
    min-hop route over the REPORTED-state graph from that next hop.  Returns (route, 'aodv'|'graph'|'') ."""
    e = parse_aodv(str(g.AodvTable(src))).get(dst)
    if e is not None and e[1] == "UP":
        nxt = e[0]
        if nxt == dst: return [src, dst], "aodv"
        sp = select_primary_A(A, nxt, dst)
        if sp["exists"] and src not in sp["route"]: return [src] + list(sp["route"]), "aodv"
    sp = select_primary_A(A, src, dst)
    if sp["exists"]: return list(sp["route"]), "graph"
    return None, ""

def true_state(g, N):
    s = np.array(list(g.State())).reshape(N, 6); return s[:, :3].copy(), s[:, 3:].copy()

ZONE = dict(center=(350.0, 350.0, 75.0), radius=200.0)      # docs/22 localized-congestion zone: centre of the 700 x 700 m area, radius 200 m
QTHR = 5.0      # docs/22 [CAL on FIT4-zone: most rescues per message among thresholds with <= 0.12 extra copies per message]
def parse22(name):
    _, th, fl = name.split(':'); return float(th[2:]), fl
def feat22(g, N, src, dst, P, valid):
    """read-only features of the routing state along the source's primary-route estimate P (docs/22)"""
    ra = np.array(list(g.RepAodv(src))).reshape(N, 2); relays = [int(u) for u in P[1:-1]]
    def up(u):
        e = parse_aodv(str(g.AodvTable(u))).get(dst); return e is not None and e[1] == "UP"
    own = parse_aodv(str(g.AodvTable(src))).get(dst)
    return dict(f_D=int(not (own is not None and own[1] == "UP")),
                f_RL=int(any(valid[u] and ra[u, 0] == 0 for u in relays)),          # a relay REPORTED (flooded 48-B report, <= ~2 s old) that its own gateway route is not UP
                f_RLo=int(any(not up(u) for u in relays)),                           # DIAGNOSTIC: the same relays' TRUE state right now (not obtainable by the source)
                f_O=int(aodv_path(g, src, dst, N) is None),                          # DIAGNOSTIC: the true table chain from the source is broken somewhere
                f_nrelay=len(relays), f_nrep=int(sum(bool(valid[u]) for u in relays)))
def extra22(fl, R_, rng, cal, wl):
    if fl == 'none': return False
    if fl == 'all': return True
    if fl in ('D', 'RL', 'RLo', 'O'): return bool(R_["f_" + fl])
    if fl in ('CQ5', 'CQ5x'): return bool(R_["f_qmax"] >= QTHR)
    if fl == 'DRL': return bool(R_["f_D"] or R_["f_RL"])
    if fl.startswith('R') and '@' in fl:      # random control: probability (per message, given a feasible backup and no LT flag) matched on FIT4 seeds to the extra copies of a variant
        key = fl[1:].split('@')[0]; return bool(rng.random() < cal["rand"][key][wl])
    raise ValueError(fl)
import json as _json
_CAL22 = os.path.join(_H, 'cal22.json')
CAL23 = _json.load(open(os.path.join(_H, '..', '..', 'docs', '23_cal23.json')))
def run_one(seed, strategy, rep=0, cfg=None, r=0, spread="burst", rts=False, aodv=None, logdir=None, tag="", deadlines=(1.0, 2.0, 3.0), bg_mode="replication", T_extra=8.0, macq=None, snaps=None,
            mf=None, info=None, air=False, trace=False, a17=None, watch=False, mp=False, bkw=None, sens=False):
    """docs/17 extensions (all default OFF -> behaviour identical to docs/13-16):
    mf   = dict(rate=msgs/s, flows=F, T=seconds)   multi-flow workload (replaces the single 1-msg/2 s stream)
    info = dict(period, size, sigma_pos)           decisions use REPORTED state (flooded reports = real frames on the channel), own AODV entry only
    air  = True                                    per-class airtime accounting (PHY tx durations), reported in the summary
    trace= True                                    per-hop IP trace + positions logged for failure-cause attribution (docs/17 exp 2)
    a17  = dict(model=..., )                       model/threshold dict for the adm17 policies"""
    assert seed not in FORBIDDEN or pools.final_unlocked(), "final-evaluation seeds 1001-1030 are reserved"
    pools22.check([seed])
    cfg = cfg or ns3_cfg(); N = cfg.numUAVs; D = cfg.messageDeadline
    t0 = time.time()
    kw = dict(N=N, rtsCts=rts)
    if bkw: kw.update(bkw)          # docs/23: extra environment parameters (e.g. mobility speed range)
    if aodv: kw["aodv"] = aodv
    if macq is not None: kw['macQueueDelay'] = macq
    env = F.build(seed, rep=rep, **kw); g = env["g"]; V = g.std.vector['unsigned int']
    if mf: msgs = F.messages_mf(seed, N, mf['T'], mf['rate'], mf['flows'])
    else: msgs = F.messages(seed, N, cfg.simTime, cfg.messageIntervalSec)
    iv = cfg.messageIntervalSec
    T_end = (mf['T'] if mf else cfg.simTime)
    if air or info: g.AirInit(env["dev"])
    if mp: g.MpInit(env["dev"]); g.NodeSnapStart(0.1, OFFSET + T_end + max(deadlines) + T_extra)      # docs/23 read-only instrumentation
    if trace: g.SetLogIpTx(True); g.AckInit(env["dev"]); g.L3DropInit(env["nodes"]); g.PosLog(0.5, OFFSET + T_end + max(deadlines) + T_extra)
    watch = bool(watch or L2.is_lt2(strategy) or strategy.startswith('lt22:') or strategy.startswith('lt23:'))
    if watch: g.RerrInit(env["nodes"])
    cal22 = _json.load(open(_CAL22)) if os.path.exists(_CAL22) else {}; wl_tag = (f"mf{int(round(mf['rate']))}" if mf else 'single')
    rw = L2.RouteWatch(N, N - 1) if watch else None; cal2 = L2.load_cal() if L2.is_lt2(strategy) else {}; rng_l2 = np.random.default_rng([seed, rep, 91])
    if info: g.BcnInit(env["nodes"], env["dev"], float(info.get("period", 2.0)), OFFSET + T_end + 2.0, int(info.get("size", 48)), 700000 + 100000 * rep)
    rng_info = np.random.default_rng([seed, rep, 55])
    rngbg = np.random.default_rng([seed, 4])
    ev, seq = [], 0
    for m in msgs:
        heapq.heappush(ev, (OFFSET + m["gen"], 1, seq, "gen", m)); seq += 1          # priority 1: after background at the same instant (netsim tieBreak bg_first)
    bgid = BG_BASE
    if watch:      # docs/18: each source UAV logs its OWN AODV entry for the gateway every 0.25 s (read-only)
        srcs = sorted(set(m["src"] for m in msgs)); tp = OFFSET - 1.0
        while tp <= OFFSET + T_end + 0.1: heapq.heappush(ev, (tp, 0, seq, "poll", {"srcs": srcs})); seq += 1; tp += 0.25
    def add_bg(m):
        nonlocal seq, bgid
        for c in range(r):
            if bg_mode == "zone":      # docs/22: localized congestion: background flows between nodes that are INSIDE a fixed geographic zone at the time of sending
                st = OFFSET + m["gen"] + rngbg.random() * iv
                heapq.heappush(ev, (st, 0, seq, "bgzone", dict(c=c, msg=m["id"]))); seq += 1
            elif bg_mode == "flows":
                src = int(rngbg.integers(N)); dst = int(rngbg.integers(N - 1)); dst = dst + 1 if dst >= src else dst
                st = OFFSET + m["gen"] + rngbg.random() * iv
                heapq.heappush(ev, (st, 0, seq, "bgflow", dict(src=src, dst=dst, c=c, msg=m["id"]))); seq += 1
            else:
                if spread == "burst": st = OFFSET + m["gen"]
                elif spread == "uniform": st = OFFSET + m["gen"] + (c + 0.5) / r * iv
                elif spread == "random": st = OFFSET + m["gen"] + rngbg.random() * iv
                else: raise ValueError(spread)
                heapq.heappush(ev, (st, 0, seq, "bg", dict(src=m["src"], dst=m["dst"], c=c, msg=m["id"])));  seq += 1
    if r > 0:
        for m in msgs: add_bg(m)
    rec = {m["id"]: dict(msg=m["id"], gen=OFFSET + m["gen"], src=m["src"], risk=False, copy=False, replaced=False, why="", nCand=0, nFeas=0,
                         Psrc="", P="", B="", LP=np.nan, TP=np.nan, LB=np.nan, TB=np.nan, AM=np.nan, qHat="") for m in msgs}
    bgcache = {}; stcache = {}; nbg = 0
    a17_state = {}
    adm_used = 0; adm_hist = []; adm_rng = np.random.default_rng([seed, rep, 77]); adm_model = ADM.load_model() if strategy in ADM.ADM else None
    def step_to(t):
        now = ns.Simulator.Now().GetSeconds()
        if t > now + 1e-12:
            ns.Simulator.Stop(ns.Seconds(t - now)); ns.Simulator.Run()
    while ev:
        t, _, _, kind, p = heapq.heappop(ev)
        step_to(t)
        if kind == "poll":
            for nd in p["srcs"]: rw.poll(nd, t, str(g.AodvTable(nd)))
            continue
        if kind == "bgzone":
            k = int(round(t / 0.1))
            if k not in stcache:
                stcache.clear(); stcache[k] = true_state(g, N); bgcache.clear()
            pos, vel = stcache[k]; ctr = np.array(ZONE["center"]); inz = [i for i in range(N) if np.linalg.norm(pos[i] - ctr) <= ZONE["radius"]]
            if len(inz) < 2: continue
            a_, b_ = rngbg.choice(len(inz), size=2, replace=False); s_, d_ = inz[int(a_)], inz[int(b_)]
            A = adjacency(pos, cfg.communicationRange); sp = select_primary_A(A, s_, d_)
            if not sp["exists"]: continue
            g.SR_SendImpl(bgid, 2, V(sp["route"]), 512 + RAW_EXTRA); bgid += 1; nbg += 1
            continue
        if kind in ("bg", "bgflow"):
            k = int(round(t / 0.1))
            if k not in stcache:
                stcache.clear(); stcache[k] = true_state(g, N); bgcache.clear()
            pos, vel = stcache[k]
            key = (kind, p["src"], p["dst"], k)
            if key not in bgcache:
                A = adjacency(pos, cfg.communicationRange); sp = select_primary_A(A, p["src"], p["dst"])
                if not sp["exists"]: bgcache[key] = None
                elif kind == "bg": bgcache[key] = backup_candidates_A(A, sp["route"], p["src"], p["dst"])["candidates"] or [sp["route"]]
                else: bgcache[key] = [sp["route"]]
            pool = bgcache[key]
            if pool is None: continue
            route = pool[p["c"] % len(pool)] if kind == "bg" else pool[0]
            g.SR_SendImpl(bgid, 2, V(route), 512 + RAW_EXTRA); bgid += 1; nbg += 1
            continue
        m = p; R_ = rec[m["id"]]; src, dst = m["src"], m["dst"]
        if watch:
            assert dst == N - 1
            rw.poll(src, t, str(g.AodvTable(src))); feat = rw.features(src, t, list(g.RerrLog(src))); R_.update(feat)
        pos, vel = true_state(g, N)
        qv = None
        if info:       # reported state of every other UAV (age, noise included); own state exact
            tb = np.array(list(g.RepTable(src))).reshape(N, 9); valid = tb[:, 0] > 0; age = np.where(valid, t - tb[:, 1], 0.0)
            pe = tb[:, 2:5] + tb[:, 5:8] * age[:, None] + rng_info.normal(0.0, float(info.get("sigma_pos", 0.0)), (N, 3)); ve = tb[:, 5:8].copy(); qv = tb[:, 8].copy()
            pe[src], ve[src], qv[src] = pos[src], vel[src], g.QLen(src)
            pe[~valid] = 1e6; R_["nvis"] = int(valid.sum()); R_["age_mean"] = float(age[valid].mean()) if valid.any() else float("nan")
            pos, vel = pe, ve
        v = View(pos, vel, np.ones(N, bool), np.zeros(N), t)
        A = adjacency(pos, cfg.communicationRange)
        sp = select_primary_A(A, src, dst)
        P, psrc = None, ""
        if info:
            P, psrc = local_primary(g, src, dst, A)
            apt = aodv_path(g, src, dst, N); R_["P_true"] = "-".join(map(str, apt)) if apt else ""      # DIAGNOSTIC ONLY (not used by the decision)
        else:
            ap = aodv_path(g, src, dst, N)
            if ap is not None: P, psrc = ap, "aodv"
            elif sp["exists"]: P, psrc = sp["route"], "graph"
        if info and P is not None and (strategy in ('primary_only', 'lifetime_rule') or strategy.startswith('lt22:') or strategy.startswith('lt23:')):
            R_.update(feat22(g, N, src, dst, P, valid))
        cp, replace = None, False
        if P is not None and strategy != "primary_only" or (P is not None):
            cands = backup_candidates_A(A, P, src, dst)["candidates"] if (strategy != "primary_only" and P is not None) else []
            bl = (lambda u: float(qv[int(u)])) if info else (lambda u: g.QLen(int(u)))
            cfg_f = dataclasses.replace(cfg, backupFeasibility={'lt3:wr': 'wholeroute', 'lt3:wd': 'wholeroute_deadline'}[strategy]) if strategy in ('lt3:wr', 'lt3:wd') else cfg      # docs/19: ONLY the backup feasibility condition differs; 'lt3:ph' = lifetime_rule
            Pe = RouteEval(P, v, cfg_f, D, bl); Ce = [RouteEval(b, v, cfg_f, D, bl) for b in cands]
            if strategy == "diag_samepath":      # DIAGNOSTIC CONTROL, not one of the six strategies: LT trigger/feasibility, but the copy repeats the PRIMARY path (raw source-routed)
                dec = choose("lifetime_rule", Pe, Ce, v, cfg); cp, replace = (Pe if dec["copy"] is not None else None), False
            elif strategy in ('lt3:ph', 'lt3:wr', 'lt3:wd'):      # docs/19 ablation arms: LT machinery (risk trigger, A_M >= theta, largest A_M), feasibility per hop vs whole route
                dec = choose("lifetime_rule", Pe, Ce, v, cfg_f); cp, replace = dec["copy"], False
            elif strategy.startswith('lt22:'):      # docs/22: original LT machinery + extra trigger from reported relay AODV state (and/or own state, oracle diagnostics)
                th_, fl_ = parse22(strategy); cfg_s = dataclasses.replace(cfg, mobilityThreshold=th_)
                dec = choose("always_copy", Pe, Ce, v, cfg_s); cp, replace = dec["copy"], False
                R_["f_qmax"] = float(max([bl(u) for u in P[:-1]] or [0]))        # largest queue (packets) on the primary route estimate: reported by the relays, own queue exact
                xtr = (cp is not None) and (not dec["risk"]) and extra22(fl_, R_, rng_l2, cal22, wl_tag)
                if xtr and fl_ == 'CQ5x':      # congestion-aware backup selection: an extra (non-LT) copy must not use a relay whose reported queue is already >= QTHR
                    Cf = [c for c, bb in zip(Ce, cands) if all(bl(u) < QTHR for u in bb[1:-1])]
                    dec2 = choose("always_copy", Pe, Cf, v, cfg_s) if Cf else dict(copy=None); cp = dec2["copy"]; xtr = cp is not None
                R_["extra_trig"] = bool(xtr)
                if cp is not None and not (dec["risk"] or xtr): cp = None; dec = dict(dec, why="primary not at risk")
            elif strategy.startswith('lt23:'):      # docs/23: original LT machinery + extra trigger from the validated miss-probability model E1 (or its copy-budget-matched random control)
                u23_ = None; kind_, par_ = strategy[5:].split('@'); dec = choose("always_copy", Pe, Ce, v, cfg); cp, replace = dec["copy"], False
                est23 = np.array(list(g.RepEst(src))).reshape(N, 5); pu23 = [int(u) for u in P[:-1]]
                m23 = dict(q=np.array([bl(u) for u in pu23]), age=np.array([(0.0 if u == src else age[u]) for u in pu23]), cb=np.array([est23[u, 4] for u in pu23]), Psrc=psrc, f_D=R_.get("f_D", 0), f_RL=R_.get("f_RL", 0))
                pm23 = float(PR23.predict_logit(CAL23["logit"], PR23.feats(m23))[0]); R_["pmiss"] = pm23
                R_["elig"] = bool(cp is not None and not dec["risk"])
                if kind_ == "E1": xtr = R_["elig"] and pm23 >= float(par_)
                elif kind_ == "RND":
                    if R_["elig"]: u23_ = float(rng_l2.random()); xtr = bool(u23_ < float(par_))      # same RNG consumption as strat23 (draw only if eligible); the draw is logged for the MATLAB golden test
                    else: xtr = False
                else: raise ValueError(strategy)
                R_["extra_trig"] = bool(xtr)
                if cp is not None and not (dec["risk"] or xtr): cp = None; dec = dict(dec, why="primary not at risk")
            elif L2.is_lt2(strategy):      # docs/18: original LT machinery (feasibility, A_M, mobility diversity) + extended trigger
                th_, fl_ = L2.parse(strategy); cfg_s = dataclasses.replace(cfg, mobilityThreshold=th_)
                dec = choose("always_copy", Pe, Ce, v, cfg_s); cp, replace = dec["copy"], False
                xtr = (cp is not None) and (not dec["risk"]) and L2.extra_trigger(fl_, feat, cal2, rng_l2)
                R_["extra_trig"] = bool(xtr)
                if cp is not None and not (dec["risk"] or xtr): cp = None; dec = dict(dec, why="primary not at risk")
            elif strategy in A17.ALL or A17.is_policy(strategy):
                dec = choose("always_copy", Pe, Ce, v, cfg); cp, replace = dec["copy"], False
            elif strategy in ADM.ADM:            # DIAGNOSTIC POLICIES of docs/16 (admission), not one of the six: feasible backup as in always_copy, then admission test below
                dec = choose("always_copy", Pe, Ce, v, cfg); cp, replace = dec["copy"], False
            else:
                dec = choose(strategy, Pe, Ce, v, cfg); cp, replace = dec["copy"], dec["replace"]
            R_.update(risk=dec["risk"], why=dec["why"], nCand=len(cands), nFeas=dec["nFeasible"], Psrc=psrc, P="-".join(map(str, P)),
                      LP=Pe.Lcap, TP=Pe.T, qHat=";".join(f"{bl(u):.0f}" for u in P[:-1]))
            if mp and info:      # docs/23: what the SOURCE can observe at decision time along its route estimate (reported values for others, exact own) + true labels for offline replay
                est_ = np.array(list(g.RepEst(src))).reshape(N, 5); pu_ = [int(u) for u in P[:-1]]
                R_.update(eA=";".join(f"{est_[u,0]*1e3:.3f}" for u in pu_), eB=";".join(f"{est_[u,1]*1e3:.3f}" for u in pu_), eC=";".join(f"{est_[u,2]*1e3:.3f}" for u in pu_),
                          qbar=";".join(f"{est_[u,3]:.2f}" for u in pu_), cbr=";".join(f"{est_[u,4]:.3f}" for u in pu_),
                          ageP=";".join(f"{(0.0 if u == src else age[u]):.2f}" for u in pu_), qTrue=";".join(str(int(g.QLen(u))) for u in pu_))
            if sens and strategy == "lifetime_rule" and info:      # docs/23 sensitivity (development only): would the LT decision change if the predicted hop delays were different?
                import fanet.strategies as _FS
                est_s = np.array(list(g.RepEst(src))).reshape(N, 5)[:, 1].copy(); est_s[est_s <= 0] = cfg.hop_mean()
                def _hd_p2(route, cfg_, bl_): return [float(est_s[int(u)]) * (1 + cfg_.serviceScale * bl_(u)) for u in route[:-1]]
                _orig = _FS.predicted_hop_delays; out_ = []
                try:
                    for nm_, kx in (("k1", 1.0), ("P2", None), ("k10", 10.0), ("k50", 50.0), ("k100", 100.0), ("k300", 300.0)):
                        cfg_v = cfg if kx in (1.0, None) else dataclasses.replace(cfg, txTime=cfg.txTime * kx)
                        _FS.predicted_hop_delays = _hd_p2 if kx is None else _orig
                        Pv = RouteEval(P, v, cfg_v, D, bl); Cv = [RouteEval(b, v, cfg_v, D, bl) for b in cands]
                        dv = choose("lifetime_rule", Pv, Cv, v, cfg_v); dw = choose("lifetime_rule", RouteEval(P, v, dataclasses.replace(cfg_v, backupFeasibility="wholeroute"), D, bl), [RouteEval(b, v, dataclasses.replace(cfg_v, backupFeasibility="wholeroute"), D, bl) for b in cands], v, dataclasses.replace(cfg_v, backupFeasibility="wholeroute"))
                        out_.append(f"{nm_}:{int(Pv.ok)}{int(dv['copy'] is not None)}{int(dw['copy'] is not None)}{sum(c.feasible for c in Cv)}:{Pv.T:.4f}")
                finally: _FS.predicted_hop_delays = _orig
                R_["sens"] = "|".join(out_)
            if cp is not None:
                R_.update(B="-".join(map(str, cp.route)), LB=cp.Lcap, TB=cp.T, AM=cp.Lcap - Pe.Lcap, LBraw=cp.L, minSlackB=cp.slack)
            if A17.is_policy(strategy) and cp is not None:
                if not a17_state: a17_state.update(A17.init_state(strategy, a17, seed, rep))
                ok_, dbg = A17.decide(a17_state, R_)
                R_.update(dbg)
                if ok_: R_["why"] = "admitted"
                else: cp = None; R_.update(why="admission declined", declined=True)      # B/LB/AM kept: candidate features are needed offline
            if strategy in ADM.ADM and cp is not None:
                s_, sc_, pf_, qb_ = ADM.score(adm_model, R_)
                R_.update(adm_score=s_, adm_pf=pf_, adm_qb=qb_)
                if ADM.decide(adm_model, strategy, R_, adm_used, adm_rng, adm_hist): adm_used += 1; R_["why"] = "admitted"
                else: cp = None; R_.update(B="", LB=np.nan, TB=np.nan, AM=np.nan, why="admission declined")
            if snaps is not None:      # decision snapshot: everything choose() saw, for golden-vector tests / MATLAB port
                snaps.append(dict(seed=seed, rep=rep, strategy=strategy, msg=m["id"], t=t, src=src, dst=dst, pos=pos.tolist(), vel=vel.tolist(),
                                  q=[int(g.QLen(i)) for i in range(N)], P=[int(x) for x in P], Psrc=psrc,
                                  candidates=[[int(x) for x in b] for b in cands], risk=bool(dec["risk"]), why=dec["why"],
                                  copy=None if cp is None else [int(x) for x in cp.route], replace=bool(replace),
                                  rep_pos=pos.tolist(), rep_vel=vel.tolist(), rep_q=(None if qv is None else [float(x) for x in qv]), Psrc_dec=psrc, f_D=R_.get('f_D'), f_RL=R_.get('f_RL'),
                                  m23=(None if 'm23' not in locals() else dict(q=[float(x) for x in m23['q']], age=[float(x) for x in m23['age']], cb=[float(x) for x in m23['cb']], Psrc=m23['Psrc'], f_D=int(m23['f_D']), f_RL=int(m23['f_RL']))),
                                  pmiss=R_.get('pmiss'), elig=R_.get('elig'), extra_trig=R_.get('extra_trig'), u_rnd=(locals().get('u23_') if strategy.startswith('lt23:RND') else None), D=float(D),
                                  cand_feasible=[bool(c.feasible) for c in Ce], P_ok=bool(Pe.ok), P_L=float(Pe.Lcap), P_T=float(Pe.T)))
        else:
            R_.update(why="no route in view graph", Psrc="none")
        if cp is not None and replace:
            g.SR_SendImpl(m["id"], 1, V(cp.route), 512 + RAW_EXTRA); R_["replaced"] = True
        else:
            g.IP_SendImpl(m["id"], src, 512)                                   # primary: stock UDP over AODV (route discovery, buffering, RERR all stock)
            if cp is not None:
                g.SR_SendImpl(m["id"], 1, V(cp.route), 512 + RAW_EXTRA); R_["copy"] = True
    log, cnt = F.finish(env, ns.Simulator.Now().GetSeconds() + max(deadlines) + T_extra)
    # ---- outcome extraction (from the raw log only) ----
    gen, first, prim, extra = {}, {}, {}, {}
    macdrop = {2: 0}
    for ln in log.splitlines():
        f = ln.split(",")
        if f[0] in ("IPDELIVER", "RAWDELIVER"):
            mid = int(f[3]); tt = float(f[1])
            if mid >= BG_BASE: continue
            (prim if (f[0] == "IPDELIVER") else extra).setdefault(mid, tt)
    rows = []
    for mid, R_ in rec.items():
        arr = [x for x in (prim.get(mid), extra.get(mid)) if x is not None]
        fa = min(arr) if arr else None
        row = dict(R_); row.update(seed=seed, strategy=strategy, r=r, spread=spread if bg_mode == "replication" else "flows",
                                   primary_arrival=prim.get(mid), extra_arrival=extra.get(mid), first_arrival=fa,
                                   delay=(fa - R_["gen"]) if fa is not None else None)
        for d in deadlines: row[f"timely_{d:g}s"] = bool(fa is not None and fa - R_["gen"] <= d + 1e-12)
        rows.append(row)
    n = len(rows); sumr = dict(seed=seed, rep=rep, strategy=strategy, r=r, spread=spread if bg_mode == "replication" else "flows", rts=rts, tag=tag, msgs=n,
        risk_share=float(np.mean([x["risk"] for x in rows])), copies=sum(1 for x in rows if x["copy"]),
        replaced=sum(1 for x in rows if x["replaced"]), bg_packets=nbg,
        delivered_any=float(np.mean([x["first_arrival"] is not None for x in rows])),
        primary_delivered=float(np.mean([x["primary_arrival"] is not None for x in rows])),
        extra_delivered=sum(1 for x in rows if x["extra_arrival"] is not None),
        aodv_rreq=cnt[1], aodv_rrep=cnt[2], aodv_rerr=cnt[3], aodv_hello=cnt[5],
        mac_drop_retry_raw=cnt[24 + 2], mac_drop_retry_ip=cnt[28 + 2], mac_drop_expired_raw=cnt[24 + 1], mac_drop_expired_ip=cnt[28 + 1],
        mac_drop_enqueue_raw=cnt[24], mac_drop_enqueue_ip=cnt[28], wall_s=round(time.time() - t0, 1))
    if air or info:
        ac = env.get("air") or [0.0] * 32
        for i, nm in enumerate(AIR_CLASSES): sumr["air_" + nm] = float(ac[i]); sumr["tx_" + nm] = int(ac[16 + i])
        sumr["bcn_orig"] = cnt[40]; sumr["bcn_fwd"] = cnt[41]
    sumr["msgs_n"] = n
    for d in deadlines: sumr[f"timely_{d:g}s"] = float(np.mean([x[f"timely_{d:g}s"] for x in rows]))
    dl = [x["delay"] for x in rows if x["delay"] is not None]
    sumr["delay_median"] = float(np.median(dl)) if dl else None; sumr["delay_p95"] = float(np.percentile(dl, 95)) if dl else None
    if mp and logdir:
        os.makedirs(logdir, exist_ok=True)
        with gzip.open(os.path.join(logdir, f"{tag}_s{seed}_{strategy}.mp.gz"), "wt") as fh: fh.write(str(g.MpDump()))
    if logdir:
        os.makedirs(logdir, exist_ok=True)
        with gzip.open(os.path.join(logdir, f"{tag}_s{seed}_{strategy}.log.gz"), "wt") as fh: fh.write("\n".join(l for l in log.splitlines() if trace or not l.startswith("POS")))
    return sumr, rows

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("--seeds", default="1"); ap.add_argument("--strategies", default=",".join(STRATEGIES))
    ap.add_argument("--r", type=int, default=0); ap.add_argument("--spread", default="burst"); ap.add_argument("--bg_mode", default="replication")
    ap.add_argument("--rts", action="store_true"); ap.add_argument("--tag", default="test"); ap.add_argument("--out", default="../runs/ns3_test")
    a = ap.parse_args()
    seeds = [int(s) for s in a.seeds.split(",")]
    os.makedirs(a.out, exist_ok=True); summ, allrows = [], []
    for s in seeds:
        for st in a.strategies.split(","):
            S_, R_ = run_one(s, st, r=a.r, spread=a.spread, rts=a.rts, bg_mode=a.bg_mode, logdir=os.path.join(a.out, "raw"), tag=a.tag)
            summ.append(S_); allrows += R_
            print(json.dumps({k: S_[k] for k in ("seed", "strategy", "r", "risk_share", "copies", "timely_2s", "delivered_any", "bg_packets", "wall_s")}), flush=True)
    for name, data in (("summary", summ), ("messages", allrows)):
        with open(os.path.join(a.out, f"{a.tag}_{name}.csv"), "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(data[0].keys())); w.writeheader(); w.writerows(data)
