# docs/23 applicability of the M/M/1 queue model (Traj-Q-GPSR eq. for T_q) — offline test on FIT5 (development seeds), unit = (node, 1-s window with >= 5 unicast frames)

mu measured = 1 / mean service time in the window; nominal mu = B/L: B = 2 Mb/s, L = (512 + 28) B -> 463 frames/s; measured idle-link mu = 1/2.81 ms = 356 frames/s.

| scenario | windows | rho median | rho p95 | share rho >= 1 | service-time CV median (exponential: 1) | inter-arrival CV median (Poisson: 1) | actual mean queue wait, median (ms) | M/M/1 T_q median (ms), rho<1 only | MAE of M/M/1 T_q vs actual (ms) | bias (M/M/1 - actual) ms | under-est share |
|---|---|---|---|---|---|---|---|---|---|---|---|
| base | 937 | 0.035 | 0.155 | 0.000 | 0.68 | 1.02 | 0.28 | 0.14 | 2.29 | -2.02 | 0.570 |
| zone8 | 1352 | 0.254 | 0.933 | 0.036 | 1.07 | 1.03 | 4.82 | 2.78 | 244.23 | +199.28 | 0.646 |
