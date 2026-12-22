# 13. ns-3 environment validation (independent of our method)

Every number below comes from `runs/ns3_validation/*.json` (produced by `ns3env/val_*.py`) or from the explicit formulas in `ns3env/make_val_report.py`.

## V1  Decode range (UDP over one link, 100 packets, static, 802.11b 2 Mbps, ns-3 Yans log-distance)

| TX power dBm | distance m | received/100 |
|---|---|---|
| 16.0206 | 40 | 100 |
| 16.0206 | 50 | 100 |
| 16.0206 | 52 | 0 |
| 16.0206 | 54 | 0 |
| 16.0206 | 55 | 0 |
| 16.0206 | 60 | 0 |
| 16.0206 | 80 | 0 |
| 39.0 | 250 | 100 |
| 39.0 | 290 | 100 |
| 39.0 | 300 | 100 |
| 39.0 | 302 | 0 |
| 39.0 | 304 | 0 |
| 39.0 | 305 | 0 |
| 39.0 | 310 | 0 |
| 39.0 | 320 | 0 |
| 38.0 | 280 | 0 |
| 38.0 | 300 | 0 |
| 38.0 | 320 | 0 |
| 40.0 | 300 | 100 |
| 40.0 | 320 | 100 |

ns-3 default power (16.02 dBm) decodes only to ~50 m; 39 dBm gives ~300 m, which is the communication range of the scenario. [CAL]

## V2  Saturated single link vs analytic DCF

Analytic: DIFS 50 + mean backoff 15.5 x 20 + data 2496 (576 B at 2 Mbps, 192 us preamble) + SIFS 10 + ACK 248 (14 B at 2 Mbps) = 3114 us per packet -> goodput 1.3154 Mbps.

| seed | measured goodput Mbps | ratio to analytic |
|---|---|---|
| 1 | 1.3144 | 0.9993 |
| 2 | 1.3146 | 0.9994 |
| 3 | 1.3136 | 0.9987 |

## V3  Hidden terminals (A-B-C, 250 m spacing, A and C cannot sense each other), both senders saturate towards B

| RTS/CTS | seed | rx A->B | rx C->B | aggregate goodput Mbps |
|---|---|---|---|---|
| off | 1 | 1765 | 2032 | 0.778 |
| off | 2 | 2004 | 1876 | 0.795 |
| off | 3 | 1845 | 1944 | 0.776 |
| on | 1 | 2773 | 2350 | 1.049 |
| on | 2 | 2829 | 2282 | 1.047 |
| on | 3 | 2519 | 2596 | 1.048 |

RTS/CTS off: mean aggregate 0.783 Mbps (0.60 of the single-link goodput).

RTS/CTS on: mean aggregate 1.048 Mbps (0.80 of the single-link goodput).

Stock behaviour worth knowing: ARP requests are unprotected broadcasts; without a warm-up the first run of this test starved one sender completely (ARP never resolved because it collided with the other sender's data at B).

## V5  Static 3-hop chain, UDP over stock AODV: discovery and per-hop delay

Analytic delivery time of an idle 3-hop chain: DIFS + data + 2 x (SIFS + ACK + DIFS + data) = 8.154 ms (no backoff, because the medium is idle when each frame is ready).

| seed | first packet ms (AODV discovery) | steady mean ms | steady min ms | steady max ms | RREQ | RREP |
|---|---|---|---|---|---|---|
| 1 | 274.7 | 8.192 | 8.160 | 8.200 | 3 | 3 |
| 2 | 277.3 | 8.192 | 8.160 | 8.200 | 3 | 3 |
| 3 | 272.5 | 8.192 | 8.160 | 8.200 | 3 | 3 |
| 4 | 276.2 | 8.192 | 8.160 | 8.200 | 3 | 3 |
| 5 | 281.4 | 8.192 | 8.160 | 8.200 | 3 | 3 |

PHY trace of one chain packet (`val_phytrace.json`, times in us from the first frame): data 576 B = 2496 us, SIFS ~10.8 us (10 us + propagation), ACK 14 B = 248 us, DIFS = 50 us before the relay's data frame, no backoff. These are the constants used in the analytic model above.

## V4  15-UAV Gauss-Markov scenario, stock AODV, 61 foreground messages/run, calibration seeds 1-10, RTS/CTS off (stock)

- delivery ratio 0.728 (min 0.590, max 0.885); on time within 2 s 0.707
- messages whose destination is reachable (oracle graph at generation, 300 m): 57.6 of 61; delivery given reachable 0.745
- delay mean 0.237 s, p95 0.939 s
- AODV control per run: RREQ 279, RREP 302, RERR 119, Hello 1816 (analytic: 1 Hello per node per second = 15 x 130 s = 1950 at most)
- lost messages per run 16.6, of which with a MAC retry-limit drop 7.5

## V4  15-UAV Gauss-Markov scenario, stock AODV, 61 foreground messages/run, calibration seeds 1-10, RTS/CTS on

- delivery ratio 0.666 (min 0.459, max 0.787); on time within 2 s 0.643
- messages whose destination is reachable (oracle graph at generation, 300 m): 57.6 of 61; delivery given reachable 0.679
- delay mean 0.244 s, p95 1.276 s
- AODV control per run: RREQ 252, RREP 278, RERR 112, Hello 1830 (analytic: 1 Hello per node per second = 15 x 130 s = 1950 at most)
- lost messages per run 20.4, of which with a MAC retry-limit drop 5.9
