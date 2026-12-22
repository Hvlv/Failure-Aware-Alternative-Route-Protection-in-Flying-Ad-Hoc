"""The six strategies (stage S6) and the shared decision context (stages S3-S5).

All six work on the SAME context: the same view of the network, primary route, backup candidate
pool, predicted hop delays, deadline and hop-survival checks.  They share the same risk trigger,
except always-copy.  At most one extra copy.

  primary_only      never sends a second copy
  lifetime_rule     proposed rule: risk AND feasible backup AND A_M >= theta_M; largest A_M,
                    estimated delivery time as tie-break; no node-disjointness required
  always_copy       like lifetime_rule but WITHOUT the risk trigger (still needs deadline and
                    hop-survival feasibility and A_M >= theta_M)
  no_shared_relays  risk AND feasible node-disjoint backup; earliest predicted arrival
  spatial_sep       risk AND feasible node-disjoint backup; largest JarmRout path separation
                    S_spatial (3D); direct-route reference point is the link midpoint [IMPL]
  better_single     risk AND feasible backup with A_M > 0: the backup REPLACES the primary
                    (one copy only)
Definitions follow docs/methodology_section.tex; where it is silent the choice is tagged [IMPL].
"""
import numpy as np
from .predict import route_feasibility

STRATEGIES = ["primary_only", "lifetime_rule", "always_copy", "no_shared_relays", "spatial_sep", "better_single"]


def predicted_hop_delays(route, cfg, backlog_fn):
    """Per-hop predicted service time.  'unloaded': hop_mean.  'backlog': plus sender backlog x hop_mean."""
    h = cfg.hop_mean()
    out = []
    for u in route[:-1]:
        q = backlog_fn(u) if cfg.delayModel == "backlog" else 0
        out.append(h * (1 + cfg.serviceScale * q))
    return out


class RouteEval:
    __slots__ = ("route", "L", "Lcap", "T", "ok", "feasible", "hops", "slack", "linkL", "hd")

    def __init__(self, route, view, cfg, d_rem, backlog_fn):
        hd = predicted_hop_delays(route, cfg, backlog_fn)
        f = route_feasibility(route, view.pos, view.vel, cfg.communicationRange, hd)
        self.route, self.hops = route, len(route) - 1
        self.L = f["L"]
        self.linkL, self.hd = f["linkL"], hd
        self.Lcap = min(f["L"], cfg.linkCap)
        self.T = f["T"]
        self.slack = f["minSlack"]                 # min over hops of (predicted link life - hop end)
        self.ok = f["routeOK"]                     # per-hop survival
        bf = getattr(cfg, "backupFeasibility", "perhop")      # docs/19 ablation of the backup feasibility condition only
        okb = self.ok if bf == "perhop" else ((self.L >= self.T - 1e-12) if bf == "wholeroute" else (self.L >= d_rem - 1e-12))   # wholeroute: min link lifetime >= predicted delivery time T; wholeroute_deadline: >= remaining deadline
        self.feasible = okb and self.T <= d_rem + 1e-12


def _refpoints(route, pos):
    inter = route[1:-1]
    if inter:
        return pos[inter]
    return ((pos[route[0]] + pos[route[-1]]) / 2.0)[None]      # direct route: link midpoint [IMPL]


def spatial_separation(P, B, pos):
    """JarmRout symmetric path separation (3D): mean over intermediates of one path of the distance
    to the nearest intermediate of the other, averaged over both directions."""
    rp, rb = _refpoints(P, pos), _refpoints(B, pos)
    d = np.linalg.norm(rp[:, None, :] - rb[None, :, :], axis=2)
    return 0.5 * (d.min(axis=1).mean() + d.min(axis=0).mean())


def node_disjoint(P, B):
    return not (set(P[1:-1]) & set(B[1:-1]))


def choose(strategy, P_eval, cand_evals, view, cfg):
    """Return dict(copy=RouteEval|None, replace=bool, risk=bool, nFeasible=int, why=str)."""
    risk = not P_eval.ok                                    # no guard margin
    trig = risk or cfg.forceTrigger                         # forceTrigger: diagnostic side experiment only (default False)
    out = dict(copy=None, replace=False, risk=risk, nFeasible=sum(1 for c in cand_evals if c.feasible), why="")
    if strategy == "primary_only":
        out["why"] = "never copies"; return out
    th = cfg.mobilityThreshold
    A_M = lambda c: c.Lcap - P_eval.Lcap
    feas = [c for c in cand_evals if c.feasible]
    if strategy in ("lifetime_rule", "always_copy"):
        if strategy == "lifetime_rule" and not trig:
            out["why"] = "primary not at risk"; return out
        pool = [c for c in feas if A_M(c) >= th - 1e-12]
        if not pool:
            out["why"] = "no feasible backup with A_M>=theta" if feas else "no feasible backup"; return out
        best = min(pool, key=lambda c: (-A_M(c), c.T))
        out.update(copy=best, why="max A_M")
    elif strategy in ("no_shared_relays", "spatial_sep"):
        if not trig:
            out["why"] = "primary not at risk"; return out
        pool = [c for c in feas if node_disjoint(P_eval.route, c.route)]
        if not pool:
            out["why"] = "no feasible node-disjoint backup"; return out
        if strategy == "no_shared_relays":
            best = min(pool, key=lambda c: (c.T, c.hops))
        else:
            best = min(pool, key=lambda c: (-spatial_separation(P_eval.route, c.route, view.pos), c.T))
        out.update(copy=best, why="node-disjoint")
    elif strategy == "better_single":
        if not trig:
            out["why"] = "primary not at risk"; return out
        pool = [c for c in feas if A_M(c) > 0]
        if not pool:
            out["why"] = "no feasible better route"; return out
        best = min(pool, key=lambda c: (-A_M(c), c.T))
        out.update(copy=best, replace=True, why="replace primary")
    else:
        raise ValueError(strategy)
    return out
