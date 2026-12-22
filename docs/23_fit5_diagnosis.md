# docs/23 FIT5 diagnosis of the ORIGINAL delay predictor (exploratory; seeds 5171-5176; primary_only; 30 s mf workloads)

Ground truth per message from read-only MAC instrumentation (exp23/fanet_ns3.hpp). Predictor = frozen `predicted_hop_delays` as logged in the rows (`TP`, `P`, `qHat`). Ground truth is used only as the label.

## 1. Outcomes and what the predictor said

| scenario (workload, report period) | msgs | timely | late | lost | lost: no MAC attempt | lost: retry-limit | lost: queue-expiry | miss with TP<2 s | mean TP | max TP |
|---|---|---|---|---|---|---|---|---|---|---|
| mf24 base p=0.5 | 4320 | 0.578 | 0.007 | 0.414 | 0.366 | 0.048 | 0.000 | 1.000 | 6.8 ms | 51 ms |
| mf24 base p=1 | 4320 | 0.544 | 0.003 | 0.453 | 0.413 | 0.039 | 0.001 | 1.000 | 6.5 ms | 42 ms |
| mf24 base p=2 | 4320 | 0.650 | 0.002 | 0.348 | 0.303 | 0.045 | 0.000 | 1.000 | 6.5 ms | 39 ms |
| mf24 hl1 p=2 | 4320 | 0.688 | 0.011 | 0.300 | 0.240 | 0.053 | 0.007 | 1.000 | 6.7 ms | 59 ms |
| mf24 hm p=2 | 4320 | 0.685 | 0.017 | 0.299 | 0.236 | 0.063 | 0.000 | 1.000 | 6.0 ms | 28 ms |
| mf24 nohello p=2 | 4320 | 0.711 | 0.009 | 0.280 | 0.193 | 0.081 | 0.006 | 1.000 | 6.8 ms | 34 ms |
| mf24 zone8 p=0.5 | 4320 | 0.375 | 0.009 | 0.616 | 0.503 | 0.069 | 0.044 | 1.000 | 36.8 ms | 430 ms |
| mf24 zone8 p=1 | 4320 | 0.410 | 0.013 | 0.578 | 0.489 | 0.059 | 0.029 | 1.000 | 24.8 ms | 379 ms |
| mf24 zone8 p=2 | 4320 | 0.470 | 0.012 | 0.518 | 0.434 | 0.065 | 0.018 | 1.000 | 20.5 ms | 312 ms |
| mf96 base p=2 | 17280 | 0.536 | 0.007 | 0.457 | 0.428 | 0.025 | 0.005 | 1.000 | 8.1 ms | 157 ms |

("miss with TP<2 s" = share of deadline misses (late or lost) that the predictor called deadline-feasible or could not price (no route).)

## 2. Where the actual delay of DELIVERED messages comes from (mean per message, ms)

| scenario | n delivered | actual delay mean | median | p95 | pre-MAC wait (AODV discovery / ARP / buffering) | queue wait (enqueue to HOL) | service (HOL to ACK) | predicted TP mean | bias (TP - actual) mean | MAE | share TP < actual |
|---|---|---|---|---|---|---|---|---|---|---|---|
| mf24 base p=0.5 | 2515 | 53.3 | 5.4 | 66 | 41.9 | 2.4 | 10.3 | 5.8 | -47.5 | 48.0 | 0.476 |
| mf24 base p=1 | 2349 | 44.4 | 5.4 | 67 | 32.2 | 3.8 | 9.8 | 5.6 | -38.8 | 39.3 | 0.409 |
| mf24 base p=2 | 2792 | 28.0 | 5.4 | 52 | 17.0 | 2.5 | 9.6 | 6.0 | -22.0 | 22.8 | 0.317 |
| mf24 hl1 p=2 | 2948 | 66.5 | 5.4 | 85 | 54.4 | 3.2 | 10.4 | 6.1 | -60.4 | 61.1 | 0.363 |
| mf24 hm p=2 | 2936 | 41.5 | 5.3 | 55 | 32.4 | 2.2 | 7.9 | 5.2 | -36.3 | 37.0 | 0.328 |
| mf24 nohello p=2 | 3030 | 42.6 | 5.4 | 60 | 32.0 | 2.0 | 9.8 | 6.2 | -36.4 | 37.3 | 0.405 |
| mf24 zone8 p=0.5 | 1660 | 234.9 | 13.0 | 875 | 169.9 | 51.7 | 16.5 | 19.6 | -215.3 | 216.9 | 0.767 |
| mf24 zone8 p=1 | 1816 | 217.7 | 9.5 | 859 | 164.9 | 41.1 | 14.3 | 12.9 | -204.8 | 206.2 | 0.726 |
| mf24 zone8 p=2 | 2058 | 126.4 | 9.9 | 618 | 80.5 | 32.6 | 15.7 | 13.1 | -113.4 | 115.3 | 0.705 |
| mf96 base p=2 | 9228 | 26.3 | 5.4 | 68 | 10.8 | 7.5 | 9.5 | 6.0 | -20.3 | 21.2 | 0.428 |

## 3. Pre-MAC wait (time between IP arrival at a node and MAC enqueue, summed along the path)

| scenario | share msgs pre>50 ms | share pre>500 ms | median pre-MAC (ms) | first-hop (source) pre-MAC median (ms) | pre-MAC when src-dst connected at gen (median ms) | not connected |
|---|---|---|---|---|---|---|
| mf24 base p=0.5 | 0.042 | 0.027 | 0.0 | 0.0 | 0.0 | 2668.2 (n=13) |
| mf24 base p=1 | 0.035 | 0.021 | 0.0 | 0.0 | 0.0 | 1201.8 (n=8) |
| mf24 base p=2 | 0.028 | 0.016 | 0.0 | 0.0 | 0.0 | 2060.3 (n=12) |
| mf24 hl1 p=2 | 0.053 | 0.036 | 0.0 | 0.0 | 0.0 | 2415.8 (n=35) |
| mf24 hm p=2 | 0.059 | 0.042 | 0.0 | 0.0 | 0.0 | 4110.3 (n=61) |
| mf24 nohello p=2 | 0.054 | 0.038 | 0.0 | 0.0 | 0.0 | 2430.4 (n=44) |
| mf24 zone8 p=0.5 | 0.113 | 0.057 | 0.0 | 0.0 | 0.0 | 1586.2 (n=1) |
| mf24 zone8 p=1 | 0.107 | 0.061 | 0.0 | 0.0 | 0.0 | 4346.7 (n=7) |
| mf24 zone8 p=2 | 0.098 | 0.052 | 0.0 | 0.0 | 0.0 | 8995.5 (n=20) |
| mf96 base p=2 | 0.035 | 0.022 | 0.0 | -0.0 | 0.0 | 5702.5 (n=128) |

## 4. Is the logged primary route P the path the packet really takes? (delivered messages)

| scenario | first hop equal | full path equal | actual hops - predicted hops (mean) | share with loop | share path longer than predicted |
|---|---|---|---|---|---|
| mf24 base p=0.5 | 0.948 | 0.810 | +0.07 | 0.019 | 0.070 |
| mf24 base p=1 | 0.948 | 0.842 | +0.09 | 0.010 | 0.076 |
| mf24 base p=2 | 0.949 | 0.771 | +0.16 | 0.013 | 0.102 |
| mf24 hl1 p=2 | 0.933 | 0.750 | +0.15 | 0.020 | 0.119 |
| mf24 hm p=2 | 0.946 | 0.843 | +0.07 | 0.008 | 0.072 |
| mf24 nohello p=2 | 0.927 | 0.726 | +0.19 | 0.013 | 0.148 |
| mf24 zone8 p=0.5 | 0.906 | 0.823 | +0.08 | 0.016 | 0.089 |
| mf24 zone8 p=1 | 0.906 | 0.852 | +0.07 | 0.014 | 0.062 |
| mf24 zone8 p=2 | 0.907 | 0.840 | +0.05 | 0.017 | 0.065 |
| mf96 base p=2 | 0.968 | 0.873 | +0.07 | 0.011 | 0.063 |

## 5. Loss versus physical connectivity at generation time (unit-disc graph, R = 300 m, positions interpolated)

| scenario | share connected at gen | P(timely | connected) | P(timely | not connected) | lost share | share of losses that were connected |
|---|---|---|---|---|---|---|
| mf24 base p=0.5 | 0.917 | 0.629 | 0.014 | 0.414 | 0.808 |
| mf24 base p=1 | 0.917 | 0.591 | 0.017 | 0.453 | 0.822 |
| mf24 base p=2 | 0.917 | 0.707 | 0.017 | 0.348 | 0.770 |
| mf24 hl1 p=2 | 0.917 | 0.746 | 0.042 | 0.300 | 0.752 |
| mf24 hm p=2 | 0.938 | 0.728 | 0.033 | 0.299 | 0.838 |
| mf24 nohello p=2 | 0.917 | 0.771 | 0.048 | 0.280 | 0.741 |
| mf24 zone8 p=0.5 | 0.917 | 0.409 | 0.003 | 0.616 | 0.866 |
| mf24 zone8 p=1 | 0.917 | 0.447 | 0.000 | 0.578 | 0.860 |
| mf24 zone8 p=2 | 0.917 | 0.512 | 0.000 | 0.518 | 0.849 |
| mf96 base p=2 | 0.916 | 0.584 | 0.010 | 0.457 | 0.833 |
