# Control plane on the shared channel (items 1, 2, 3)

## What was implemented

Hello and RREQ/RREP are real packets in the same simulator as the data (`fanet/control.py`, `fanet/netsim.py`):

* **Air time** = `phyOverhead + 8·bytes / radioRate` (radioRate 2 Mbit/s [LIT JarmRout Table IV], phyOverhead 0 by default [IMPL]).
* **Contention:** the same per-node FIFO, CSMA backoff, carrier sensing and hidden terminals as data. `ctrlPriority='fifo'` (default,
  conservative) lets control packets queue behind data; `'high'` serves them first (EDCA-like).
* **Losses:** a broadcast has no ACK and no retry. A receiver gets it only if it is within range R at start and end
  and no other transmission overlapped at that receiver (per-receiver collision test). Unicast RREPs use the data ARQ
  (retryLimit 3).
* **Overhead accounting:** counts, bytes, air time, share of air time per node, broadcast loss share, discovery latency.

### Hello (`infoModel='hello_ch'`)
* Interval from the node's own table: `max(helloMin, τ·L_HT)` with L_HT the shortest predicted link lifetime to a neighbour (capped at
  `linkCap`), isolated nodes use `helloIsolated`, ±`helloJitter`. This is the QTAR rule (Arafat 2022: adaptive interval, τ = 0.5).
* Content: header 12 B + 36 B per entry (id 4, position 12, velocity 12, queue length 4, time stamp 4) [IMPL sizes].
  `helloMode='gossip'`: the full table is sent and the newest entry per node wins, so information travels multi-hop but ages;
  `'self'`: only the sender's own entry (verified by test C3).
* The source decides at generation time from **its own table** (positions extrapolated with the last velocity). Warm start: the
  tables are converged at t = 0 (optimistic for the first Hello intervals; flagged).

### RREQ/RREP (`infoModel='rreq_ch'`), after JarmRout (Pu 2018, Fig. 2 and text)
* RREQ 19 B + 36 B per recorded hop [LIT format: S_id 4, D_id 4, pkt_seq 2, C_hop 1, H_route 4n, P_coord 4n, L_qt 4, T_ld 4; our per-hop
  entry is 36 B because we also carry velocity and queue length, so it is [IMPL]].
* Flood with random jitter (`rreqJitter` 1 ms [IMPL]); duplicates are rebroadcast only if the hop count is not larger than the cached one, at most
  `rreqDupMax` = 3 times [IMPL cap].
* Destination waits `rreqWait` = 20 ms after the first copy [IMPL; JarmRout gives **no value** for t_wait] and then sends **one** RREP along the reverse
  shortest path carrying up to 2 paths [LIT: limit of two; deviation: JarmRout sends one RREP per path].
* The source decides when the RREP arrives; discovery fails at `rreqTimeout` = 0.5 s. The view graph is the set of nodes in the reply
  plus geometric edges from the recorded positions.

## Tests (`tests/test_control.py`, 9/9 pass)

C1 Hello reception set and air time · C2 hidden terminal loses both Hellos, no loss without collisions · C3 gossip carries a table entry two hops
with the original time stamp, 'self' mode does not · C4 interval = τ·L_HT, floor, isolated · C5 chain discovery: path, 3 RREQ + 3 RREP
transmissions, latency within 1.4 ms of the analytic lower bound (23.0 ms) · C6 unreachable destination fails at the timeout · C7 reply lost when the
relay moves away · C8 priority fifo vs high · C9 counters and bit-exact reproducibility.

## Bugs found and fixed on the way (kept for the record)
1. string keys in the hash → crc32.
2. All discoveries failed: a timer scheduled inside a simulator callback was in the past after `advance(t_far)`, so the RREP started at 0.5 s instead of
   ≈ 20 ms. Fix: the callback requests a halt at its own time. Found because discOK = 0 contradicted the 22 ms analytic expectation.
3. Test harness: a halted `advance` must not fire timers (documented in `tests/test_control.py::step`).
