"""Information exchange (stage S2): what the source knows about every UAV when it decides.

The decision uses ONLY this view; delivery is always judged on the true trace.

A  oracle      exact state at the decision time (upper bound, age 0).
B  hello       QTAR-style periodic Hello beacons.  Node i beacons every  tau * L_HT(i)  seconds,
               L_HT(i) = shortest predicted link lifetime to its current neighbours (QTAR Eqs. 13-14,
               Arafat 2022; tau = 0.5), capped at linkCap.  A beacon carries position and velocity.
               Dissemination of the reports to the source is assumed instantaneous and lossless [IMPL,
               optimistic]; Hello air time is not injected into the simulator, the number of beacons
               is reported as control overhead.  The view of node j is its last beacon, extrapolated
               with constant velocity.  Ages therefore come from the protocol rule, not from a
               manually assigned number.
C  rreq        JarmRout-style on-demand collection.  The source floods a route request; every UAV
               reachable at that moment rebroadcasts once and appends its position (JarmRout carries no
               velocity; we add it [IMPL]).  The reply returns along the discovered route, so the
               source decides after a search time of 2 x (hops to the destination) x hop time.
               Flood and reply air time are not injected into the simulator [IMPL, optimistic under
               load]; the control transmissions are counted.  UAVs outside the source's true connected
               component are invisible.
"""
import numpy as np
from .predict import link_lifetime
from .graph import adjacency


class View:
    """Estimated state of all UAVs at decision time tDec."""
    __slots__ = ("pos", "vel", "visible", "age", "tDec", "search", "ctrlTx", "q", "qobs")

    def __init__(self, pos, vel, visible, age, tDec, search=0.0, ctrlTx=0):
        self.pos, self.vel, self.visible, self.age = pos, vel, visible, age
        self.tDec, self.search, self.ctrlTx = tDec, search, ctrlTx
        self.q, self.qobs = None, None          # queue lengths reported by Hello / RREP entries (channel models only)


def _k(t, dt, n):
    return int(min(max(round(t / dt), 0), n - 1))


class HelloSchedule:
    """Beacon times of every node over the whole trace (built from the true trace, stream 5)."""

    def __init__(self, cfg, trace, vel):
        rng = np.random.default_rng([cfg.seed, 5])        # stream 5 = information exchange
        N, n = trace.shape[1], trace.shape[0]
        T = (n - 1) * cfg.dt
        self.times, self.step = [], []
        for i in range(N):
            ti = []
            # random initial phase inside the first interval; one earlier beacon (warm start) so that
            # every node is already known at t = 0
            iv0 = self._interval(cfg, trace, vel, i, 0)
            t = rng.random() * iv0
            ti.append(t - iv0)
            while t <= T + 1e-9:
                ti.append(t)
                k = _k(t, cfg.dt, n)
                t += self._interval(cfg, trace, vel, i, k)
            self.times.append(np.array(ti))
        self.cfg, self.trace, self.vel = cfg, trace, vel
        self.count = sum(len(x) for x in self.times)

    @staticmethod
    def _interval(cfg, trace, vel, i, k):
        pos, v = trace[k], vel[k]
        d = np.linalg.norm(pos - pos[i], axis=1)
        L = cfg.linkCap
        for j in np.flatnonzero((d <= cfg.communicationRange) & (d > 0)):
            L = min(L, link_lifetime(pos[i] - pos[j], v[i] - v[j], cfg.communicationRange))
        return max(cfg.helloMin, cfg.helloTau * L)

    def beacons_until(self, t):
        """Number of beacons sent in [0, t]."""
        return sum(int(np.searchsorted(x, t, side="right")) for x in self.times)


def view_oracle(cfg, trace, vel, t):
    n, N = trace.shape[0], trace.shape[1]
    k = _k(t, cfg.dt, n)
    return View(trace[k].copy(), vel[k].copy(), np.ones(N, bool), np.zeros(N), t)


def view_hello(cfg, trace, vel, sched, t):
    n, N = trace.shape[0], trace.shape[1]
    pos, v, age = np.zeros((N, 3)), np.zeros((N, 3)), np.zeros(N)
    vis = np.ones(N, bool)
    for i in range(N):
        idx = int(np.searchsorted(sched.times[i], t, side="right")) - 1
        if idx < 0:                                   # nothing heard yet: node unknown
            vis[i] = False; continue
        tb = sched.times[i][idx]
        kb = _k(tb, cfg.dt, n)
        age[i] = t - tb
        v[i] = vel[kb, i]
        pos[i] = trace[kb, i] + v[i] * (t - kb * cfg.dt)      # beacon state (sample kb) extrapolated to t
    return View(pos, v, vis, age, t)


def view_rreq(cfg, trace, vel, t, src, dst):
    """Position collection by RREQ flood at time t on the TRUE graph."""
    n, N = trace.shape[0], trace.shape[1]
    k = _k(t, cfg.dt, n)
    A = adjacency(trace[k], cfg.communicationRange)
    hops = -np.ones(N, int); hops[src] = 0
    frontier = [src]
    while frontier:
        nxt = []
        for u in frontier:
            for w in np.flatnonzero(A[u]):
                if hops[w] < 0:
                    hops[w] = hops[u] + 1; nxt.append(int(w))
        frontier = nxt
    reach = hops >= 0
    th = cfg.hop_mean()
    ecc = int(hops.max())
    if hops[dst] >= 0:
        search = 2.0 * hops[dst] * th
        ctrl = int(reach.sum()) + int(hops[dst])      # one rebroadcast per reached node + reply hops
    else:
        search = 2.0 * max(ecc, 1) * th               # flood dies out, no reply: wait for it to die
        ctrl = int(reach.sum())
    tDec = t + search
    pos, v, age = np.zeros((N, 3)), np.zeros((N, 3)), np.zeros(N)
    for i in np.flatnonzero(reach):
        tr = t + hops[i] * th
        kr = _k(tr, cfg.dt, n)
        v[i] = vel[kr, i]
        pos[i] = trace[kr, i] + v[i] * (tDec - kr * cfg.dt)
        age[i] = tDec - tr
    return View(pos, v, reach.copy(), age, tDec, search, ctrl)


class InfoSource:
    """Factory used by the runner: one object per (seed, scenario) shared by all strategies."""

    def __init__(self, cfg, trace, vel):
        self.cfg, self.trace, self.vel = cfg, trace, vel
        self.sched = HelloSchedule(cfg, trace, vel) if cfg.infoModel == "hello" else None

    def view(self, t, src, dst):
        m = self.cfg.infoModel
        if m == "oracle":
            return view_oracle(self.cfg, self.trace, self.vel, t)
        if m == "hello":
            return view_hello(self.cfg, self.trace, self.vel, self.sched, t)
        if m == "rreq":
            return view_rreq(self.cfg, self.trace, self.vel, t, src, dst)
        raise ValueError(m)

    def hello_count(self, t):
        return self.sched.beacons_until(t) if self.sched else 0
