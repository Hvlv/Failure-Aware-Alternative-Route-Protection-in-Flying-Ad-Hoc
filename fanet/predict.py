"""Link/route lifetime prediction, per-hop feasibility and the information-age
observation (ports of predictRouteLifetime, predictRouteFeasibility, observeState)."""
import numpy as np


def link_lifetime(r, u, R):
    a = float(u @ u); b = 2.0 * float(r @ u); c = float(r @ r) - R * R
    if c > 0:
        return 0.0
    if a < 1e-12:
        return float("inf")
    sq = np.sqrt(b * b - 4 * a * c)
    if b >= 0:
        q = -0.5 * (b + sq)
        t = 0.0 if q == 0 else c / q
    else:
        t = 0.5 * (sq - b) / a
    return max(float(t), 0.0)


def route_lifetime(route, pos, vel, R):
    linkL = [link_lifetime(pos[route[e]] - pos[route[e + 1]], vel[route[e]] - vel[route[e + 1]], R)
             for e in range(len(route) - 1)]
    return (min(linkL) if linkL else float("inf")), linkL


def route_feasibility(route, pos, vel, R, hop_delays):
    """Per-hop rule: link i must survive until the cumulative end e_i of hop i."""
    hop_delays = np.asarray(hop_delays, float)
    if len(hop_delays) != len(route) - 1:
        raise ValueError("hop_delays must have one entry per hop")
    L, linkL = route_lifetime(route, pos, vel, R)
    hopEnd = np.cumsum(hop_delays)
    hopOK = np.array(linkL) >= hopEnd
    firstFail = int(np.argmin(hopOK)) if not hopOK.all() else -1
    return dict(L=L, linkL=linkL, hopEnd=hopEnd, hopOK=hopOK, routeOK=bool(hopOK.all()),
                firstFailHop=firstFail, T=float(hopEnd[-1]),
                minSlack=float(np.min(np.array(linkL) - hopEnd)))


def observe_state(trace, vel, k, age_steps, dt):
    """Information-age view at step k (0-based): last report age_steps back,
    constant-velocity extrapolation.  age 0 = exact state."""
    kk = max(0, k - age_steps)
    return trace[kk] + vel[kk] * (k - kk) * dt, vel[kk].copy()
