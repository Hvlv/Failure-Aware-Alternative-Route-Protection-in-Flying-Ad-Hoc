"""Control plane on the shared channel (stage S2, realistic information exchange).

Control packets are real transmissions in NetSim: they wait in the sender's queue behind data,
contend for the channel (CSMA, backoff), can collide (hidden terminals included when
cfg.collisions=True), are lost when the receiver is out of range, and take air time
(cfg.airtime(bytes)).  Nothing is analytic any more.

Two mechanisms (cfg.infoModel):

hello_ch  Proactive.  Every UAV broadcasts a Hello with the QTAR interval rule
          (interval = max(helloMin, tau x L_HT), L_HT = shortest predicted link lifetime to the
          neighbours in ITS OWN table, capped at linkCap; +/- helloJitter).  A Hello carries the
          sender's table (position, velocity, queue length, time stamp of every node it knows).
          A receiver keeps the newest entry per node ("gossip", helloMode='gossip'), so the
          age of what the source knows about a node emerges from the channel and the Hello rate.
          QTAR sends Hello to two-hop neighbours; full-table gossip is OUR extension [IMPL].
          The source decides at the generation time of the message from its own table.

rreq_ch   On demand, JarmRout style.  The source broadcasts a route request; every node that
          hears it appends its id, position, velocity and queue length and rebroadcasts after
          a short jitter (a duplicate is rebroadcast only if its hop count is not larger than
          the cached one, at most rreqDupMax times: JarmRout rule + our cap).  The destination
          waits rreqWait after the first copy and then returns ONE reply along the reverse of
          the shortest recorded path, carrying up to rrepPaths paths (shortest, then the
          shortest node-disjoint one if any) [JarmRout sends one reply per path].  The source
          decides when the reply arrives; its view is the nodes recorded in the reply.
          Nothing is learned if the request, the reply or any hop of it is lost (timeout).

Warm start (cfg.warmStart): every table starts converged at t = 0 [IMPL].
"""
import heapq
import numpy as np
from .netsim import hash_u, DELIVERED
from .predict import link_lifetime
from .info import View


class Control:
    def __init__(self, cfg, sim, trace, vel, mode):
        assert mode in ("hello_ch", "rreq_ch")
        self.cfg, self.sim, self.trace, self.vel, self.mode = cfg, sim, trace, vel, mode
        N = self.N = trace.shape[1]
        self.R = cfg.communicationRange
        sim.has_ctrl = True
        sim.recordQ = (cfg.queueInfo == "delayed")
        self.pos = np.zeros((N, N, 3)); self.v = np.zeros((N, N, 3))
        self.obs = np.full((N, N), -np.inf); self.q = np.zeros((N, N))
        self.nb_exp = np.full((N, N), -np.inf)          # until when node i regards j as a neighbour
        self.events, self.seq = [], 0
        self.ready = []                                  # finished discoveries (RREQ mode)
        self.hello_seq = np.zeros(N, dtype=int)
        self.disc = {}; self.did = 0; self.n_open = 0
        sim.maxDur = max(sim.maxDur, cfg.airtime(cfg.helloBase + cfg.helloEntry * N), cfg.airtime(cfg.rreqBase + cfg.rreqNode * (N + 1)))
        self.disc_by_msg = {}
        # statistics
        self.helloTx = 0; self.helloBytes = 0; self.helloAir = 0.0
        self.rreqTx = 0; self.rrepTx = 0; self.rreqBytes = 0; self.rrepBytes = 0; self.rrepLost = 0
        self.discStarted = 0; self.discOK = 0; self.discFail = 0; self.discLatency = []
        self.helloRx = 0
        if mode == "hello_ch":
            if cfg.warmStart:
                k0 = 0
                for i in range(N):
                    self.pos[i] = trace[k0]; self.v[i] = vel[k0]; self.obs[i] = 0.0; self.q[i] = 0.0
                    for j in range(N):
                        if i != j and np.linalg.norm(trace[k0, i] - trace[k0, j]) <= self.R:
                            self.nb_exp[i, j] = cfg.helloExpireK * cfg.helloMin * 10
            for i in range(N):
                iv = self._interval(i, 0.0)
                self._push(hash_u(cfg.seed, 5, i) * iv, "hello_due", i)

    # ------------------------------------------------------------------ helpers
    def _push(self, t, kind, data, halt_t=None):
        """Schedule a control timer.  Timers created INSIDE a simulator callback pass halt_t (the event
        time) so that advance() returns and the runner can process the timer at its own time."""
        heapq.heappush(self.events, (t, self.seq, kind, data)); self.seq += 1
        if halt_t is not None:
            self.sim.request_halt(halt_t)

    def next_time(self):
        return self.events[0][0] if self.events else float("inf")

    def _true_state(self, i, t):
        k = int(min(max(round(t / self.cfg.dt), 0), self.trace.shape[0] - 1))
        return self.sim.pos_at(i, t), self.vel[k, i]

    def _interval(self, i, t):
        """QTAR Hello interval of node i from ITS OWN table."""
        c = self.cfg
        p_i, v_i = self._true_state(i, t)
        L = c.linkCap; any_nb = False
        for j in np.flatnonzero(self.nb_exp[i] >= t):
            if j == i:
                continue
            pj = self.pos[i, j] + self.v[i, j] * (t - self.obs[i, j])
            L = min(L, link_lifetime(p_i - pj, v_i - self.v[i, j], self.R)); any_nb = True
        if not any_nb:
            return c.helloIsolated
        return max(c.helloMin, c.helloTau * L)

    # ------------------------------------------------------------------ timers
    def fire(self, t):
        """Run every control timer due at or before t."""
        while self.events and self.events[0][0] <= t + 1e-12:
            te, _, kind, data = heapq.heappop(self.events)
            ts = max(te, self.sim.time)
            if kind == "hello_due":
                self._send_hello(data, ts)
            elif kind == "rrep_due":
                self._send_rrep(data, ts)
            elif kind == "timeout":
                d = self.disc[data]
                if d["status"] == "open":
                    self._finish(d, ts, None, halt=False)

    # ------------------------------------------------------------------ Hello
    def _send_hello(self, i, t):
        key = ("hello", i, int(self.hello_seq[i]))
        self.hello_seq[i] += 1
        self.sim.add_job(0, 2, [i], t, kind="bcast", dur=self.cfg.airtime(self.cfg.helloBase + self.cfg.helloEntry),
                         key=key, hook=self._hello_hook, cb=self._hello_cb, ctrl=True, payload=dict(node=i))

    def _hello_hook(self, sim, j, s):
        jb = sim.jobs[j]; i = jb["payload"]["node"]; c = self.cfg
        p, v = self._true_state(i, s)
        self.pos[i, i] = p; self.v[i, i] = v; self.obs[i, i] = s; self.q[i, i] = sim.queue_len(i)
        if c.helloMode == "gossip":
            known = np.isfinite(self.obs[i])
        else:
            known = np.zeros(self.N, bool); known[i] = True
        iv = self._interval(i, s)
        jit = (2 * hash_u(c.seed, 7, i, int(self.hello_seq[i])) - 1) * c.helloJitter
        self._push(s + iv * (1 + jit), "hello_due", i, halt_t=s)
        jb["payload"].update(known=known, pos=self.pos[i].copy(), v=self.v[i].copy(), obs=self.obs[i].copy(),
                             q=self.q[i].copy(), iv=iv)
        nb = c.helloBase + c.helloEntry * int(known.sum())
        jb["payload"]["bytes"] = nb
        self.helloTx += 1; self.helloBytes += nb
        dur = c.airtime(nb); self.helloAir += dur
        return dur

    def _hello_cb(self, ev, j, e, recv):
        pl = self.sim.jobs[j]["payload"]; i = pl["node"]
        for r in recv:
            self.helloRx += 1
            m = pl["known"] & (pl["obs"] > self.obs[r])
            m[r] = False
            self.pos[r][m] = pl["pos"][m]; self.v[r][m] = pl["v"][m]
            self.obs[r][m] = pl["obs"][m]; self.q[r][m] = pl["q"][m]
            self.nb_exp[r, i] = e + self.cfg.helloExpireK * pl["iv"]

    def view_hello(self, src, t):
        """The source's own table at time t (positions extrapolated with the stored velocity)."""
        N = self.N; c = self.cfg
        p, v = self._true_state(src, t)
        self.pos[src, src] = p; self.v[src, src] = v; self.obs[src, src] = t; self.q[src, src] = self.sim.queue_len(src)
        vis = np.isfinite(self.obs[src])
        age = np.where(vis, t - self.obs[src], 0.0)
        pos = np.where(vis[:, None], self.pos[src] + self.v[src] * np.where(vis, t - self.obs[src], 0.0)[:, None], 0.0)
        vw = View(pos, self.v[src].copy(), vis, age, t)
        vw.q = self.q[src].copy(); vw.qobs = np.where(vis, self.obs[src], -np.inf)
        return vw

    # ------------------------------------------------------------------ route discovery
    def request(self, mid, src, dst, t):
        """Start a discovery for foreground message mid at time t.  Returns the discovery id."""
        c = self.cfg
        self.did += 1; did = self.did
        d = dict(did=did, mid=mid, src=src, dst=dst, t0=t, status="open", arrivals=[], seen={}, firstArr=None,
                 reqTx=0, rrepTx=0, snap=None)
        self.disc[did] = d
        self.disc_by_msg.setdefault(mid, []).append(did)
        self.discStarted += 1; self.n_open += 1
        self._queue_rreq(d, src, [], [], t, 0)
        self._push(t + c.rreqTimeout, "timeout", did)
        return did

    def _queue_rreq(self, d, node, path, snaps, t, nth):
        c = self.cfg
        key = ("rreq", d["did"], node, nth)
        d["reqTx"] += 1
        self.sim.add_job(0, 2, [node], t, kind="bcast", dur=c.airtime(c.rreqBase + c.rreqNode * (len(path) + 1)),
                         key=key, hook=self._rreq_hook, cb=self._rreq_cb, ctrl=True,
                         payload=dict(did=d["did"], node=node, path=list(path), snaps=list(snaps)))

    def _rreq_hook(self, sim, j, s):
        pl = sim.jobs[j]["payload"]; i = pl["node"]; c = self.cfg
        p, v = self._true_state(i, s)
        pl["path"] = pl["path"] + [i]
        pl["snaps"] = pl["snaps"] + [(i, p.copy(), v.copy(), sim.queue_len(i), s)]
        nb = c.rreqBase + c.rreqNode * len(pl["path"])
        self.rreqTx += 1; self.rreqBytes += nb
        return c.airtime(nb)

    def _rreq_cb(self, ev, j, e, recv):
        pl = self.sim.jobs[j]["payload"]; d = self.disc[pl["did"]]; c = self.cfg
        if d["status"] != "open":
            return
        path, snaps = pl["path"], pl["snaps"]
        for v in recv:
            if v in path:
                continue
            if v == d["dst"]:
                d["arrivals"].append((e, tuple(path) + (v,), list(snaps)))
                if d["firstArr"] is None:
                    d["firstArr"] = e
                    self._push(e + c.rreqWait, "rrep_due", d["did"], halt_t=e)
                continue
            hops = len(path)
            best, cnt = d["seen"].get(v, (None, 0))
            if best is None or (hops <= best and cnt < c.rreqDupMax):
                d["seen"][v] = (hops if best is None else min(best, hops), cnt + 1)
                jit = c.rreqJitter * hash_u(c.seed, 8, d["did"], v, cnt)
                self._queue_rreq(d, v, path, snaps, max(e + jit, self.sim.time), cnt)

    def _send_rrep(self, did, t):
        d = self.disc[did]; c = self.cfg
        if d["status"] != "open" or not d["arrivals"]:
            return
        arr = sorted(d["arrivals"], key=lambda a: (len(a[1]), a[0]))
        chosen = [arr[0]]
        for a in arr[1:]:
            if len(chosen) >= c.rrepPaths:
                break
            if a[1] in [x[1] for x in chosen]:
                continue
            first_int = set(chosen[0][1][1:-1])
            if not (set(a[1][1:-1]) & first_int) and a[1][1:-1] != chosen[0][1][1:-1]:
                chosen.append(a)
        for a in arr[1:]:                                     # fill up with the shortest remaining distinct paths
            if len(chosen) >= c.rrepPaths:
                break
            if a[1] not in [x[1] for x in chosen]:
                chosen.append(a)
        # entries: newest snapshot per node over the chosen paths, plus the destination itself
        ent = {}
        for a in chosen:
            for (n, p, v, q, ts) in a[2]:
                if n not in ent or ts > ent[n][4]:
                    ent[n] = (n, p, v, q, ts)
        pd, vd = self._true_state(d["dst"], t)
        ent[d["dst"]] = (d["dst"], pd.copy(), vd.copy(), self.sim.queue_len(d["dst"]), t)
        d["chosen"] = [a[1] for a in chosen]
        back = list(reversed(chosen[0][1]))
        nb = c.rreqBase + c.rreqNode * len(ent)
        d["rrepTx"] = len(back) - 1
        self.sim.add_job(0, 2, back, t, kind="uni", dur=c.airtime(nb), key=("rrep", did), ctrl=True, cb=self._rrep_cb,
                         payload=dict(did=did, ent=ent, bytes=nb))
        self.rrepTx += len(back) - 1; self.rrepBytes += nb * (len(back) - 1)

    def _rrep_cb(self, ev, j, e, status):
        pl = self.sim.jobs[j]["payload"]; d = self.disc[pl["did"]]
        if d["status"] != "open":
            return
        if status == DELIVERED:
            self._finish(d, e, pl["ent"])
        else:
            self.rrepLost += 1
            self._finish(d, e, None)

    def _finish(self, d, t, ent, halt=True):
        self.n_open -= 1
        d["status"] = "done" if ent is not None else "fail"
        d["tEnd"] = t
        if ent is not None:
            self.discOK += 1; self.discLatency.append(t - d["t0"])
        else:
            self.discFail += 1
        self.ready.append((d, ent))
        if halt:
            self.sim.request_halt(t)

    def view_rreq(self, d, ent, t):
        N = self.N; c = self.cfg
        pos, v, age = np.zeros((N, 3)), np.zeros((N, 3)), np.zeros(N)
        vis = np.zeros(N, bool); q = np.zeros(N); qobs = np.full(N, -np.inf)
        for (n, p, vv, qq, ts) in ent.values():
            vis[n] = True; v[n] = vv; pos[n] = p + vv * (t - ts); age[n] = t - ts; q[n] = qq; qobs[n] = ts
        ps, vs = self._true_state(d["src"], t)               # the source knows itself exactly
        vis[d["src"]] = True; pos[d["src"]] = ps; v[d["src"]] = vs; age[d["src"]] = 0.0
        q[d["src"]] = self.sim.queue_len(d["src"]); qobs[d["src"]] = t
        vw = View(pos, v, vis, age, t, search=t - d["t0"], ctrlTx=d["reqTx"] + d["rrepTx"])
        vw.q = q; vw.qobs = qobs
        return vw

    # ------------------------------------------------------------------ reporting
    def stats(self, window):
        sim = self.sim
        lat = np.array(self.discLatency) if self.discLatency else np.array([np.nan])
        return dict(helloTx=self.helloTx, helloBytes=self.helloBytes, helloAirtime=self.helloAir,
                    rreqTx=self.rreqTx, rrepTx=self.rrepTx, rreqBytes=self.rreqBytes, rrepBytes=self.rrepBytes,
                    discStarted=self.discStarted, discOK=self.discOK, discFail=self.discFail, rrepLost=self.rrepLost,
                    discLatMean=float(np.nanmean(lat)), discLatP95=float(np.nanpercentile(lat, 95)),
                    ctrlTx=sim.ctrlTx, ctrlAirtime=sim.ctrlBusy, ctrlAirShare=sim.ctrlBusy / (window * self.N),
                    bcTx=sim.bcTx, bcRx=sim.bcRx, bcCollided=sim.bcCollided,
                    bcLossShare=sim.bcCollided / max(sim.bcRx + sim.bcCollided, 1),
                    helloRx=self.helloRx)
