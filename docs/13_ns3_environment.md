# 13. The ns-3 FANET environment: what is stock, what is ours, what differs from the netsim

Phase 1 of 3 (Environment -> Our method -> Evaluation). Parameter tags are [LIT] (taken from a published configuration), [CAL] (calibrated to a stated target, no paper behind the number), [IMPL] (implementation choice or stock default). Full list: `13_ns3_parameter_register.csv` (31 rows). Evidence that the environment behaves as it should: `13_ns3_validation.md`.

## 1. Components

| Layer | What is used | Stock or ours |
|---|---|---|
| Simulator | ns-3.44 (pip wheel `ns3` 3.44.post0, Python through cppyy) | stock |
| Mobility | `GaussMarkovMobilityModel` (3-D), 15 UAVs, 700 x 700 x 150 m, speed mean U[10,40] m/s per UAV | stock model, parameters from the netsim process |
| PHY / MAC | 802.11b ad hoc, DSSS 2 Mbps data, 1 Mbps control, DCF, stock retry limits, RTS/CTS off | stock |
| Propagation | LogDistance (exponent 3), no fading | stock |
| TX power | 39 dBm (ns-3 default 16.02 dBm decodes only to ~50 m) | [CAL] range calibration, 300 m |
| Routing (primary packet) | stock AODV, IP/UDP, 512 B | stock |
| Foreground traffic | one message per 2 s, 61 per run, random source, gateway = last UAV (id 14, 0-based), starts at 5 s | [LIT]/[IMPL] |
| Decision | `fanet.strategies.choose`, `RouteEval`, `fanet.graph.backup_candidates_A`, `select_primary_A`, `fanet.info.View` | imported unchanged from the netsim code base |
| Extra copy path | C++ source-routed raw 802.11 forwarder (EtherType 0x88B5), each hop a unicast through the stock MAC with ACK and retries | OUR code (`ns3env/fanet_ns3.hpp`) |
| Background load | r copies per foreground message along the true graph's backup pool (same logic as `fanet/stress.py`), raw-forwarded | OUR code |
| Measurement | MAC-drop trace, L3 Tx trace (AODV control by type), queue-length reader, AODV table reader | OUR trace hooks (read-only) |

Why a custom forwarder at all: no stock ns-3 routing protocol sends a given packet along two explicitly chosen paths. The feasibility test (`ns3env/feas_twopath.log`, 4-node diamond, 20 messages) shows the primary along 0-1-3 and the copy along 0-2-3, all 40 copies delivered, with the relay sequence exactly as chosen.

## 2. Decisions that keep the method unchanged

- The six strategies are the same functions as in the netsim; replaying 1,040 recorded ns-3 decision snapshots (positions, velocities, queue lengths, primary, candidate set) through `choose` gives 0 mismatches (`ns3env/replay_golden.py`).
- Decision information is the oracle state (true positions and velocities at generation time) and true MAC queue lengths, as in the netsim default. Hello- or RREQ-based information is NOT used here.
- Config: `hop_mean` = 2.81 ms x (1 + queue length), where 2.81 ms is the measured idle per-hop time in this MAC; theta_M 1 s, deadline 2 s, link cap 30 s, no guard margin.
- The route used for the decision is the AODV route read from the node's table when one exists, otherwise the min-hop route of the view graph (recorded per message as `Psrc` = aodv / graph / none). The packet itself always goes through stock AODV.
- One extra copy at most; `better_single` sends its replacement through the raw path only.
- Calibration seeds 1-10 and regression seeds 9001+. The code refuses 1001-1030 (checked by `selftest.py`).

## 3. Known differences from the netsim (do not mix numbers across the two)

| Item | netsim | ns-3 environment | Consequence |
|---|---|---|---|
| Per-hop idle time | 3.05 ms (802.11p-like slot model) | 2.81 ms measured (802.11b DIFS + data + SIFS + ACK, no backoff when idle) | different absolute delays |
| MAC queue | unbounded, no expiry | 500 packets, packets older than 500 ms dropped (`EXPIRED_LIFETIME`) | heavy load loses packets earlier |
| Speed process | reflected at 10 and 40 m/s | not clamped (up to ~42 m/s seen) | slightly faster links break |
| Route discovery | none (oracle path graph, optionally RREQ model) | stock AODV: RREQ/RREP/RERR/Hello, ARP, 64-packet buffer | AODV state is a dominant failure source (see 15_results) |
| Radio | idealised range test | decode cutoff is sharp (100/100 at 300 m, 0/100 at 302 m) | no gradual link degradation |
| Retry limit | 4 attempts per hop | stock MaxSlrc 4, MaxSsrc 7 | similar |

## 4. Fairness caveat that must accompany every result

The primary packet goes IP -> UDP -> AODV (ARP resolution, route discovery, route buffering, RERR on failure). The extra copy is source-routed at layer 2: it needs no ARP, no route discovery, and uses the path chosen at generation time. Strategies that send a copy therefore also gain a delivery path that is independent of AODV state. That is a property of the implementation, not of the idea. Section "Diagnostic control" in `15_results_ns3.md` measures how much of the gain survives when the copy repeats the primary path instead of a diverse one.

## 5. Reproducibility

- Randomness: mobility depends on the seed alone; MAC, AODV and ARP noise depend on (seed, rep) through explicit stream indices (ns-3 otherwise numbers streams from a process-wide counter, which made a second run in the same process differ; this was found and fixed, and `selftest.py` checks that a repeat is identical).
- Every row of every result traces to configuration, seed, rep and script: `runs/ns3_<suite>/results.jsonl` holds one line per run (summary + per-message rows including the decision, the primary route, the copy route and arrival times).
- Notebook path: `FANET_NS3_Colab.ipynb` (resumable, one JSON line per finished run; `FANET_QUICK=1` for a smoke test).
