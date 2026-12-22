# docs/28 Source-routing control (V4.3): results exactly as obtained

Run folder `runs/ns3_28_srctrl`; fresh seeds 5501-5520; analysis rules fixed in `docs/28_srctrl_design_predeclared.md` before the first run. Seeds with all 42 cells (6 arms x 7 scenarios): 20 of 20 seeds present (planned 20).

## 1. Primary contrast (pooled, equal scenario weights, unit = seed; percentage points of messages delivered within 2 s)

| contrast | n seeds | mean | 95% CI | permutation p | seeds + / - | reading |
|---|---|---|---|---|---|---|
| DUP-S - REP-S (duplication minus replacement, matched source-routed forwarding) | 20 | -0.99 | [-1.43, -0.60] | 0.0002 | 3/17 | SUPPORTED (replacement better) |

## 2. Secondary family (Holm over 3)

| contrast | mean | 95% CI | permutation p | Holm p | seeds + / - | reading |
|---|---|---|---|---|---|---|
| SR-PO - PO (source routing alone, primary-only) | +19.50 | [+16.35, +22.97] | 0.0000 | 0.0001 | 20/0 | SUPPORTED (first better) |
| DUP-S - SR-PO (duplication vs source-routed primary-only) | +1.56 | [+1.14, +1.95] | 0.0000 | 0.0001 | 19/1 | SUPPORTED (first better) |
| REP-S - SR-PO (replacement vs source-routed primary-only) | +2.55 | [+1.97, +3.01] | 0.0000 | 0.0001 | 19/1 | SUPPORTED (first better) |

## 3. Exploratory contrasts (no multiplicity correction; interpret with care)

| contrast | mean | 95% CI | permutation p | seeds + / - | SD of per-seed difference |
|---|---|---|---|---|---|
| DUP-A - REP-A (LT+E1 - BS+E1, AODV primary; BSE found -1.17) | -1.11 | [-2.19, +0.00] | 0.0710 | 7/13 | 2.56 |
| interaction: (DUP-A - REP-A) - (DUP-S - REP-S) | -0.12 | [-1.14, +0.96] | 0.8254 | 8/12 | 2.47 |
| DUP-A - PO (LT+E1 over stock AODV) | +7.30 | [+5.75, +9.10] | 0.0000 | 20/0 | 3.94 |
| REP-A - PO (BS+E1 over stock AODV) | +8.42 | [+6.49, +10.59] | 0.0000 | 20/0 | 4.76 |
| DUP-S - DUP-A (source-routed vs AODV primary, duplication) | +13.76 | [+11.73, +15.90] | 0.0000 | 20/0 | 4.89 |
| REP-S - REP-A (source-routed vs AODV primary, replacement) | +13.63 | [+11.35, +16.03] | 0.0000 | 20/0 | 5.52 |

## 4. Per scenario, DUP-S - REP-S (exploratory; Holm over 7)

| scenario | mean | 95% CI | p | Holm p | seeds + / - |
|---|---|---|---|---|---|
| mf24 base | +0.17 | [-0.29, +0.66] | 0.5167 | 1.0000 | 12/6 |
| mf24 zone8 | +1.35 | [+0.26, +2.60] | 0.0273 | 0.1365 | 15/5 |
| mf24 hm | +0.55 | [-0.16, +1.44] | 0.2196 | 0.8784 | 13/5 |
| mf24 hl1 | +0.38 | [-0.34, +1.10] | 0.3549 | 1.0000 | 11/6 |
| mf24 nohello | +0.06 | [-0.18, +0.31] | 0.6821 | 1.0000 | 7/9 |
| mf96 base | -2.92 | [-4.07, -1.78] | 0.0001 | 0.0009 | 2/18 |
| mf144 base | -6.52 | [-8.15, -5.02] | 0.0001 | 0.0007 | 1/19 |

## 5. Mean timely delivery (%) and cost per arm (pooled over scenarios and seeds, equal scenario weights)

| arm | timely % | extra copies/msg | replacements/msg | source-routed primary share | no-P (AODV fallback) share | accounted airtime s/run |
|---|---|---|---|---|---|---|
| PO (AODV primary only) | 65.31 | 0.0000 | 0.0000 | 0.000 | 0.060 | 14.266 |
| SR-PO (source-routed primary only) | 84.81 | 0.0000 | 0.0000 | 0.937 | 0.063 | 16.478 |
| DUP-A (LT+E1, AODV primary) | 72.61 | 0.1266 | 0.0000 | 0.000 | 0.063 | 17.144 |
| REP-A (BS+E1, AODV primary) | 73.73 | 0.0000 | 0.1403 | 0.000 | 0.062 | 15.520 |
| DUP-S (duplication, source-routed primary) | 86.37 | 0.1261 | 0.0000 | 0.935 | 0.065 | 18.890 |
| REP-S (replacement, source-routed primary) | 87.36 | 0.0000 | 0.1248 | 0.809 | 0.067 | 16.565 |

## 6. Paired cost differences (95% bootstrap CI)

* DUP-S - REP-S, extra copies/msg: +0.1261 [+0.1051, +0.1498]
* DUP-S - REP-S, replacements/msg: -0.1248 [-0.1478, -0.1047]
* DUP-S - REP-S, accounted airtime s/run: +2.3255 [+2.0188, +2.6715]
* DUP-A - REP-A, extra copies/msg: +0.1266 [+0.1101, +0.1466]
* DUP-A - REP-A, replacements/msg: -0.1403 [-0.1629, -0.1211]
* DUP-A - REP-A, accounted airtime s/run: +1.6243 [+1.2062, +2.0885]

## 7. Mean timely delivery (%) per arm and scenario

| arm | mf24 base | mf24 zone8 | mf24 hm | mf24 hl1 | mf24 nohello | mf96 base | mf144 base |
|---|---|---|---|---|---|---|---|
| PO (AODV primary only) | 71.99 | 52.50 | 63.60 | 77.51 | 73.42 | 61.28 | 56.85 |
| SR-PO (source-routed primary only) | 89.37 | 75.36 | 84.70 | 91.19 | 92.19 | 85.91 | 74.95 |
| DUP-A (LT+E1, AODV primary) | 80.18 | 61.33 | 70.26 | 82.72 | 83.14 | 68.59 | 62.07 |
| REP-A (BS+E1, AODV primary) | 79.83 | 60.98 | 73.55 | 84.73 | 83.58 | 69.49 | 63.92 |
| DUP-S (duplication, source-routed primary) | 92.61 | 78.72 | 90.67 | 92.88 | 92.69 | 85.45 | 71.55 |
| REP-S (replacement, source-routed primary) | 92.44 | 77.37 | 90.12 | 92.51 | 92.64 | 88.38 | 78.08 |
