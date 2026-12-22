"""Event-driven delivery simulator (port of netSim.m).  Ground truth for delivery.

Model ([IMPL] unless noted; see PARAM_REGISTRY): per-node FIFO queues, stop-and-wait,
CSMA without collisions (carrier sense range, backoff window doubling, capped),
link-layer retries, success iff true distance <= R at the start AND end of the
transmission, ack counted as a control transmission (air time neglected), linear
interpolation of positions between trace samples.

Collision model (cfg.collisions=True, otherwise the T0 behaviour above is unchanged):
slotted backoff (slotTime, contention window doubling), a sender cannot sense a
transmission that began less than slotTime before its own start (vulnerable window),
and a reception fails if any other transmission that overlaps it in time comes from a
node within interferenceRange of the receiver (hidden terminals included) or from the
receiver itself (half duplex).  After a deferral the sender draws a fresh residual
backoff from the same table (deterministic function of the table value and the
deferral count).  Outcomes are resolved when the transmission ends, once every
transmission that could overlap it is known.

Backoff randomness is read from a precomputed table (BackoffTable) indexed by
(message, copy type, hop, attempt).  The table is exported with the run so that
MATLAB uses the identical random events (supervisor requirement); adding a second
copy never changes the draw of any other packet (paired comparison).
"""
import heapq
import bisect
import zlib
import numpy as np

ACTIVE, DELIVERED, DROPPED, TRACE_END = 0, 1, 2, 3
_M64 = (1 << 64) - 1


def hash_u(*ints) -> float:
    """Stateless uniform [0,1) from integers (splitmix64 chain).  Used for the backoff draws of control
    packets so that a control packet's randomness depends only on WHO sends WHAT (not on creation
    order), which keeps strategies paired even though their control traffic differs slightly."""
    x = 0x9E3779B97F4A7C15
    for v in ints:
        iv = zlib.crc32(v.encode()) if isinstance(v, str) else int(v)
        x = (x + (iv & _M64) + 0x9E3779B97F4A7C15) & _M64
        x ^= x >> 30; x = (x * 0xBF58476D1CE4E5B9) & _M64
        x ^= x >> 27; x = (x * 0x94D049BB133111EB) & _M64
        x ^= x >> 31
    return (x >> 11) / float(1 << 53)


class BackoffTable:
    def __init__(self, seed: int, n_msgs: int, max_hops: int, max_att: int):
        rng = np.random.default_rng([seed, 3])     # stream 3 = MAC backoff
        self.U = rng.random((n_msgs + 2, 2, max_hops + 2, max_att + 2))
        self.seed = seed

    def get(self, msg, ctype, hop, att):
        return float(self.U[msg, ctype - 1, hop, att])


class NetSim:
    def __init__(self, trace, cfg, backoff: BackoffTable | None = None, n_msgs_hint=2000):
        self.trace = trace
        self.dt = cfg.dt
        self.nSteps, self.N = trace.shape[0], trace.shape[1]
        self.tEnd = (self.nSteps - 1) * cfg.dt
        self.R = cfg.communicationRange
        self.txTime = cfg.txTime
        self.macMax = cfg.macAccessMax
        self.retryLimit = cfg.retryLimit
        self.csRange = cfg.csRange()
        self.capExp = cfg.backoffCapExp
        self.backoff = backoff or BackoffTable(cfg.seed, n_msgs_hint, self.N, cfg.retryLimit + 1)
        self.time = 0.0
        self.jobs = []                       # list of dicts
        self.nodeFree = np.zeros(self.N)
        self.serving = [-1] * self.N         # job index in service at node, -1 none
        self.nodeTx = np.zeros(self.N, dtype=int)
        self.log_sender, self.log_start, self.log_end = [], [], []
        self.dataTx = 0; self.ackTx = 0; self.busy = 0.0
        self.coll = cfg.collisions
        self.tie_random = (cfg.tieBreak == 'random')
        self.ctrl_high = (cfg.ctrlPriority == 'high')
        self.ifs = cfg.ifs if cfg.collisions else 0.0
        self.slot = cfg.slotTime; self.cwMin = cfg.cwMin; self.cwCap = cfg.cwCapExp; self.intR = cfg.intRange()
        self.vuln = cfg.slotTime if cfg.collisions else 0.0
        self.nodeQ = [[] for _ in range(self.N)]   # per-node heap of (priority class, ready, tie key, job id) waiting jobs
        self.pending = []                 # attempts whose outcome is not yet resolved (collision mode)
        self.collisions = 0; self.rangeFail = 0
        # --- shared-channel control traffic (Hello, RREQ, RREP); all off unless a control plane is attached
        self.maxDur = cfg.txTime              # longest packet air time that can occur (bounds the carrier-sense scan)
        self.has_ctrl = False                 # True: outcomes are resolved lazily so callbacks see a consistent time
        self.seed = cfg.seed
        self.ctrlTx = 0; self.ctrlBusy = 0.0
        self.bcTx = 0; self.bcRx = 0; self.bcCollided = 0       # broadcasts: copies heard / lost to collision
        self._halt = False; self._halt_t = 0.0
        self.recordQ = False
        self.qh = [[(0.0, 0)] for _ in range(self.N)]           # (time, packets waiting or in service) per node

    @property
    def defer(self):
        return self.coll or self.has_ctrl

    def request_halt(self, t):
        """A callback asks advance()/finish() to return control right after the current event, at time t."""
        self._halt = True; self._halt_t = max(self._halt_t, t)

    def _qrec(self, node, t):
        if not self.recordQ:
            return
        h = self.qh[node]
        h.append((max(t, h[-1][0]), self.queue_len(node)))

    def queue_at(self, node, t):
        """Queue length (waiting + in service) at the node at an earlier time t; needs recordQ."""
        h = self.qh[node]
        i = bisect.bisect_right(h, (t, 1 << 60)) - 1
        return h[max(i, 0)][1]

    def _prio(self, ctrl):
        """Queue priority class: control packets go first when cfg.ctrlPriority == 'high' (EDCA-like), else FIFO with data."""
        return -1 if (ctrl and self.ctrl_high) else 0

    def _tk(self, msg, ctype):
        """Tie key for packets that become ready at exactly the same instant at the same node:
        0 (then job-creation order, the T0 rule) or a fixed random draw per (message, copy type)
        (cfg.tieBreak == 'random'), identical for every strategy."""
        return self.backoff.get(msg, ctype, 0, 0) if self.tie_random else 0.0

    # ---- geometry
    def pos_at(self, i, t):
        x = t / self.dt
        k0 = int(np.floor(x + 1e-9))
        if k0 >= self.nSteps - 1:
            return self.trace[self.nSteps - 1, i]
        k0 = max(k0, 0)
        f = min(max(x - k0, 0.0), 1.0)
        return (1 - f) * self.trace[k0, i] + f * self.trace[k0 + 1, i]

    def dist(self, i, j, t):
        return float(np.linalg.norm(self.pos_at(i, t) - self.pos_at(j, t)))

    # ---- jobs
    def add_job(self, msg_id, ctype, route, start, kind="uni", dur=None, key=None, hook=None, cb=None,
                payload=None, ctrl=False):
        """kind 'uni': unicast along route (stop-and-wait, retries).  kind 'bcast': ONE transmission by
        route[0], no acknowledgement, no retries; heard by every node in range that is not in a collision.
        dur: air time (default txTime); hook(sim, j, s) -> air time, called when the transmission starts
        (builds the payload from the sender's state at that instant); cb(event, j, t, info) is called when
        the broadcast ends ('bcast', receivers) or a unicast job ends ('uni', status).  key: tuple used to
        draw the backoff statelessly (control packets); ctrl: counted as control overhead, not data."""
        if start < self.time - 1e-12:
            raise ValueError(f"job start {start} before simulated time {self.time}")
        route = list(route)
        if kind == "uni" and len(route) < 2:
            raise ValueError("a route needs at least two nodes")
        H = max(len(route) - 1, 1 if kind == "bcast" else 0)
        d = self.txTime if dur is None else dur
        self.maxDur = max(self.maxDur, d)
        self.jobs.append(dict(msg=msg_id, type=ctype, start=start, route=route, cur=0, ready=start,
                              attempt=1, status=ACTIVE, arrival=float("nan"), dropHop=-1, nRange=0, nColl=0,
                              attempts=0, waitQ=0.0, waitCh=0.0, access=0.0,
                              hopStart=[float("nan")] * H, hopEnd=[float("nan")] * H, hopAtt=[0] * H,
                              hopReady=[start] + [float("nan")] * (H - 1), dropEnd=float("nan"),
                              kind=kind, dur=d, key=key, hook=hook, cb=cb, payload=payload, ctrl=ctrl, recv=None))
        heapq.heappush(self.nodeQ[route[0]], (self._prio(ctrl), start, self._tk(msg_id, ctype), len(self.jobs) - 1))
        self._qrec(route[0], start)
        return len(self.jobs) - 1

    # ---- scheduler
    def _cand_start(self, j):
        jb = self.jobs[j]
        u = jb["route"][jb["cur"]]
        base = max(jb["ready"], self.nodeFree[u])
        a = jb["attempt"]
        if jb["key"] is not None:
            uu = hash_u(self.seed, 6, *jb["key"], a)
        else:
            uu = self.backoff.get(jb["msg"], jb["type"], jb["cur"] + 1, a)
        if self.coll:
            nslots = (self.cwMin + 1) * 2 ** min(a - 1, self.cwCap)
            b = int(uu * nslots) * self.slot
        else:
            b = self.macMax * 2 ** min(a - 1, self.capExp) * uu
        return self._first_idle(u, base + self.ifs + b, uu), base, b + self.ifs

    def _first_idle(self, u, t, uu=0.0):
        changed = True; k = 0
        ls = self.log_start
        while changed:
            changed = False
            # only transmissions that started within one txTime before t (and no later than t - vuln) can
            # still be on the air at t; the start times are non-decreasing, so bisect instead of scanning
            lo = bisect.bisect_right(ls, t - self.maxDur - 1e-9)
            i = bisect.bisect_right(ls, t - self.vuln + 1e-12) - 1
            while i >= lo:
                w = self.log_sender[i]
                if w != u and t < self.log_end[i] - 1e-12:
                    if self.dist(w, u, t) <= self.csRange:
                        t = self.log_end[i]; changed = True
                        if self.coll:        # residual backoff after the medium became idle
                            k += 1
                            r = (uu * 7919.0 + 0.6180339887498949 * k) % 1.0
                            t += int(r * (self.cwMin + 1)) * self.slot
                        break
                i -= 1
        return t

    def _pick_next(self):
        """For each sender: the packet in service, else the earliest-ready queued packet
        (ties: lower job id).  Return the head with the earliest candidate start."""
        waiting = {p["j"] for p in self.pending}
        bestJ, bestS = -1, float("inf")
        for u in range(self.N):
            if self.serving[u] >= 0:
                head = self.serving[u]
            elif self.nodeQ[u]:
                head = self.nodeQ[u][0][3]
            else:
                continue
            if head in waiting:              # outcome of its last attempt not yet known
                continue
            s, _, _ = self._cand_start(head)
            if s < bestS - 1e-15 or (abs(s - bestS) <= 1e-15 and head < bestJ):
                bestS, bestJ = s, head
        return bestJ, bestS

    def _resolve_due(self, s):
        """Resolve pending attempts that end no later than s (no unprocessed attempt can start before s)."""
        done = False
        while self.pending and min(p["e"] for p in self.pending) <= s + 1e-15:
            p = min(self.pending, key=lambda q: (q["e"], q["j"]))
            self.pending.remove(p); self._complete(p); done = True
        return done

    def advance(self, t_until):
        """Run events up to t_until.  Returns True if a callback asked for control earlier (request_halt)."""
        while True:
            j, s = self._pick_next()
            if self._resolve_due(min(s, t_until) if j >= 0 else t_until):
                if self._halt:
                    self._halt = False; self.time = max(self.time, self._halt_t); return True
                continue
            if j < 0 or s > t_until:
                break
            self._attempt(j, s)
            if self._halt:
                self._halt = False; self.time = max(self.time, self._halt_t); return True
        self.time = max(self.time, t_until)
        return False

    def finish(self):
        while True:
            j, s = self._pick_next()
            if self._resolve_due(s if j >= 0 else float("inf")):
                self._halt = False
                continue
            if j < 0:
                break
            self._attempt(j, s)
            self._halt = False
            self.time = max(self.time, s)

    def _attempt(self, j, s):
        jb = self.jobs[j]
        r = jb["route"]; h = jb["cur"]; u = r[h]; v = r[h + 1] if jb["kind"] == "uni" else -1; a = jb["attempt"]
        _, base, b = self._cand_start(j)
        if self.serving[u] != j:             # fresh packet: leaves the waiting heap
            heapq.heappop(self.nodeQ[u])
        dur = jb["dur"]
        if jb["hook"] is not None:
            dur = jb["hook"](self, j, s) or dur
            self.maxDur = max(self.maxDur, dur)
        e = s + dur
        if e > self.tEnd + 1e-12:
            jb["status"] = TRACE_END; self.serving[u] = -1
            self._qrec(u, s)
            return
        okr = True if v < 0 else (self.dist(u, v, s) <= self.R and self.dist(u, v, e) <= self.R)
        self.log_sender.append(u); self.log_start.append(s); self.log_end.append(e)
        if jb["ctrl"]:
            self.ctrlTx += 1; self.ctrlBusy += dur
        else:
            self.dataTx += 1
        self.busy += dur; self.nodeTx[u] += 1
        jb["attempts"] += 1
        jb["waitQ"] += max(0.0, self.nodeFree[u] - jb["ready"])
        jb["access"] += b
        jb["waitCh"] += s - (base + b)
        self.nodeFree[u] = e
        if h < len(jb["hopAtt"]):
            jb["hopAtt"][h] = a
        p = dict(j=j, s=s, e=e, u=u, v=v, okr=okr, idx=len(self.log_start) - 1)
        self._qrec(u, s)
        if self.defer:
            self.serving[u] = j              # the packet stays in service until its outcome is known
            self.pending.append(p)
        else:
            self._complete(p)

    def _collided(self, p, v=None):
        s, e, u = p["s"], p["e"], p["u"]
        v = p["v"] if v is None else v
        for i in range(len(self.log_start) - 1, -1, -1):
            if i == p["idx"]:
                continue
            if self.log_end[i] <= s - 1e-15 and self.log_start[i] < s - self.maxDur - 1e-9:
                break
            if self.log_start[i] < e - 1e-15 and self.log_end[i] > s + 1e-15:
                w = self.log_sender[i]
                if w == v:
                    return True
                if w != u:
                    t0 = max(s, self.log_start[i])
                    if self.dist(w, v, t0) <= self.intR:
                        return True
        return False

    def _complete(self, p):
        j, s, e, u = p["j"], p["s"], p["e"], p["u"]
        jb = self.jobs[j]; r = jb["route"]; h = jb["cur"]; a = jb["attempt"]
        if jb["kind"] == "bcast":
            recv = []
            for v in range(self.N):
                if v == u:
                    continue
                if self.dist(u, v, s) <= self.R and self.dist(u, v, e) <= self.R:
                    if self.coll and self._collided(p, v):
                        self.bcCollided += 1
                    else:
                        recv.append(v); self.bcRx += 1
            self.bcTx += 1
            jb["status"] = DELIVERED; jb["arrival"] = e; jb["recv"] = recv
            jb["hopStart"][0] = s; jb["hopEnd"][0] = e
            self.serving[u] = -1
            self._qrec(u, e)
            if jb["cb"] is not None:
                jb["cb"]("bcast", j, e, recv)
            return
        H = len(r) - 1
        ok = p["okr"]
        if self.coll and ok and self._collided(p):
            ok = False; self.collisions += 1; jb["nColl"] += 1
        elif not p["okr"]:
            self.rangeFail += 1; jb["nRange"] += 1
        if ok:
            if not jb["ctrl"]:
                self.ackTx += 1
            jb["hopStart"][h] = s; jb["hopEnd"][h] = e
            self.serving[u] = -1
            if h == H - 1:
                jb["status"] = DELIVERED; jb["arrival"] = e
                self._qrec(u, e)
                if jb["cb"] is not None:
                    jb["cb"]("uni", j, e, DELIVERED)
            else:
                jb["cur"] = h + 1; jb["ready"] = e; jb["attempt"] = 1; jb["hopReady"][h + 1] = e
                heapq.heappush(self.nodeQ[r[h + 1]], (self._prio(jb["ctrl"]), e, self._tk(jb["msg"], jb["type"]), j))
                self._qrec(u, e); self._qrec(r[h + 1], e)
        else:
            if a <= self.retryLimit:
                jb["attempt"] = a + 1; jb["ready"] = e; self.serving[u] = j
            else:
                jb["status"] = DROPPED; jb["dropHop"] = h + 1; self.serving[u] = -1; jb["dropEnd"] = e
                self._qrec(u, e)
                if jb["cb"] is not None:
                    jb["cb"]("uni", j, e, DROPPED)

    def utilization(self, t0, t1):
        """Per node: fraction of [t0,t1] during which at least one transmitter within the
        carrier-sense range (the node itself included) is on the air.  Returns (mean, max, per_node)."""
        per = np.zeros(self.N)
        iv = [(self.log_start[i], self.log_end[i], self.log_sender[i]) for i in range(len(self.log_start))]
        for n in range(self.N):
            segs = sorted((max(a, t0), min(b, t1)) for a, b, w in iv
                          if b > t0 and a < t1 and (w == n or self.dist(w, n, a) <= self.csRange))
            tot, cur_s, cur_e = 0.0, None, None
            for a, b in segs:
                if cur_e is None or a > cur_e:
                    if cur_e is not None: tot += cur_e - cur_s
                    cur_s, cur_e = a, b
                else:
                    cur_e = max(cur_e, b)
            if cur_e is not None: tot += cur_e - cur_s
            per[n] = tot / (t1 - t0)
        return float(per.mean()), float(per.max()), per

    # ---- queries / results
    def backlog(self, node):
        return sum(1 for jb in self.jobs if jb["status"] == ACTIVE and jb["route"][jb["cur"]] == node)

    def queue_len(self, node):
        """Packets waiting or in service at the node right now (O(1); future jobs are not in the queues
        when the runner adds jobs incrementally)."""
        return len(self.nodeQ[node]) + (1 if self.serving[node] >= 0 else 0)

    def queue_stats(self, t0, t1):
        """Packets waiting or in service per node, from each hop's arrival at the node until its
        successful transmission ends (or the packet is dropped).  Time average over [t0,t1] and
        the maximum number at any single node at any time."""
        ev = [[] for _ in range(self.N)]
        for jb in self.jobs:
            r = jb["route"]
            for h in range(len(r) - 1):
                a = jb["hopReady"][h]
                if a != a:
                    continue
                d = jb["hopEnd"][h]
                if d != d:
                    d = jb["dropEnd"] if (jb["dropEnd"] == jb["dropEnd"] and jb["dropHop"] == h + 1) else float("inf")
                ev[r[h]].append((a, 1)); ev[r[h]].append((d, -1))
        area, qmax = 0.0, 0
        for n in range(self.N):
            cur, last = 0, t0
            for t, dlt in sorted(ev[n]):
                tc = min(max(t, t0), t1)
                area += cur * (tc - last); last = tc
                cur += dlt; qmax = max(qmax, cur)
            area += cur * (t1 - last)
        T = t1 - t0
        return dict(meanPerNode=area / T / self.N, meanTotal=area / T, maxAtNode=int(qmax))

    def results(self):
        out = []
        for jb in self.jobs:
            done = sum(1 for x in jb["hopEnd"] if x == x)
            out.append(dict(msgId=jb["msg"], copyType=jb["type"], route=jb["route"], start=jb["start"],
                            status=jb["status"], delivered=jb["status"] == DELIVERED, arrival=jb["arrival"],
                            delay=jb["arrival"] - jb["start"], attempts=jb["attempts"],
                            retries=jb["attempts"] - done, hopStart=jb["hopStart"], hopEnd=jb["hopEnd"],
                            dropHop=jb["dropHop"], dropEnd=jb["dropEnd"], hopAtt=jb["hopAtt"], nRange=jb["nRange"], nColl=jb["nColl"], waitQueue=jb["waitQ"], waitChannel=jb["waitCh"],
                            access=jb["access"]))
        return dict(job=out, dataTx=self.dataTx, ackTx=self.ackTx, busyTime=self.busy,
                    nodeTx=self.nodeTx.copy(), collisions=self.collisions, rangeFail=self.rangeFail,
                    ctrlTx=self.ctrlTx, ctrlBusy=self.ctrlBusy, bcTx=self.bcTx, bcRx=self.bcRx, bcCollided=self.bcCollided)
