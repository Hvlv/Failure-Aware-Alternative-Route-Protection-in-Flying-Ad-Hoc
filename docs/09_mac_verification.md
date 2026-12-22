# Item 7 – MAC and radio parameters checked against references

**What "verified" means here.** Values were read from the JarmRout paper itself (Pu 2018, the PDF) and from two published papers that
quote the IEEE 802.11p numbers (secondary sources). **The IEEE 802.11-2020 standard text was not read** (it is not freely available in this
workspace), so every 802.11p number below is "confirmed by two independent published papers", not "confirmed in the standard".

| Parameter | Value used | Source (what exactly was read) | Status |
|---|---|---|---|
| communication range R | 300 m | JarmRout Table IV / text: 802.11p interface, 300 m | [LIT] read in the PDF |
| radio data rate | 2 Mbit/s | JarmRout Table IV | [LIT] read; **note:** 2 Mbit/s is *below* the 3 Mbit/s lowest rate of an 802.11p 10 MHz channel (Eckhoff & Sommer 2012, Table I: 3–27 Mbit/s) |
| packet size | 512 B | JarmRout Table IV | [LIT] |
| txTime | 2.048 ms | = 512·8 / 2e6, transmission only (no preamble, no MAC header, no ACK frame) | [LIT]-derived. At 3 Mbit/s: 1.365 ms; at 6 Mbit/s: 0.683 ms (payload only) |
| channel error rate | 10 % in JarmRout | JarmRout Table IV | **not modelled**: our losses are range and collisions only (conservative towards fewer losses at low load) |
| MAC with RTS/CTS | JarmRout assumes 802.11 with RTS/CTS and NAV | JarmRout text | **not modelled**: ours is CSMA without RTS/CTS, hence hidden terminals exist. This is a real difference from the source paper; it makes our collision rate pessimistic relative to JarmRout and cannot be fixed by a parameter |
| slot time | 13 µs | arXiv:1612.03449 Table 1; Eckhoff & Sommer 2012 Table I (10 MHz OFDM) | confirmed by two papers; standard text not read |
| SIFS / DIFS | 32 µs / 58 µs | arXiv:1612.03449 Table 1 | confirmed by one paper; our model has `ifs` = 0 by default (legacy), 58 µs in the sensitivity run |
| aCWmin / aCWmax | 15 / 1023 | Eckhoff & Sommer 2012 Tables I–II | confirmed by one paper; (15+1)·2^6 = 1024 = aCWmax+1, so `cwCapExp` = 6 |
| AIFSN | AC_BK 9, AC_BE 6, AC_VI 3, AC_VO 2 | Eckhoff & Sommer 2012 Table II | not used (single access category); `ctrlPriority='high'` is our EDCA-like switch |
| PHY preamble + SIGNAL | 32 + 8 = 40 µs | secondary descriptions of the 10 MHz OFDM PHY | [IMPL]; default 0 so that txTime stays the JarmRout value |
| retry limit | 3 retransmissions | none | [IMPL] (802.11 short retry limit is 7 for frames below the RTS threshold; **not** adopted: we keep 3 as in all earlier results, and the sensitivity of the results to it is untested) |
| macAccessMax | 2 ms | none | [CAL] placeholder of the collision-free T0 model; unused when collisions = on |
| t_wait (RREQ) | 20 ms | JarmRout gives no value | [IMPL] |

## Consequences

* The collision-free T0 model (txTime 2.048 ms, access ≤ 2 ms) is a **JarmRout-consistent** abstraction; the collision model adds standard-like
  contention (slot, CW) but not RTS/CTS, ACK frames, EDCA or the 10 % channel error.
* Our hop service time (txTime + mean access) is therefore a lower bound for real 802.11p hop times: the sensitivity run (suite `mac`) shows
  how the conclusions move when the data rate is raised to 3 and 6 Mbit/s, PHY overhead and DIFS are added.
* Items that would need the standard text to close: slot/SIFS/DIFS/CW values (here two papers agree), the exact preamble duration, the ACK timeout and the
  retry limits. **Action for Hala/supervisor:** if the standard (IEEE 802.11-2020 clause 17/Annex D, OCB mode) is available, send the relevant tables.

## Sensitivity of the results to the MAC parameters (suite `mac`, 10 seeds, `hello_ch`, replicas at generation; table T9 in `docs/11_results_tables.md`, `tables/ctrl_mac_comparison.csv`)

| variant | primary TDR r=64 | utilisation | collisions/run | LT gain pp |
|---|---|---|---|---|
| 2 Mbit/s (JarmRout baseline) | 86.4 +/- 5.4 | 0.130 | 4666 | 0.7 +/- 1.3 |
| 3 Mbit/s | 85.9 +/- 5.3 | 0.118 | 4606 | 1.0 +/- 1.4 |
| 6 Mbit/s | 86.1 +/- 5.3 | 0.105 | 4563 | 0.8 +/- 0.8 |
| 3 Mbit/s + 40 us PHY + DIFS 58 us | 87.7 +/- 4.1 | 0.118 | 4623 | 0.3 +/- 0.5 |

Verified: the conclusions (primary TDR drop under replica load, LT gain of ~0-1 pp under the real trigger) do not change with data rate, PHY overhead or DIFS.
Inferred, not isolated: collisions stay ~constant while air time falls, which points at same-slot backoff ties rather than long overlaps.
Not tested: retry limit 7, RTS/CTS, ACK frames, EDCA, 10 % channel error.
