# docs/20 — FINAL EVALUATION RESULTS (seeds 1001–1030)

Reported exactly as obtained from the frozen suite and the frozen analysis script (`ns3env/suite20.py`, `ns3env/analysis20.py`; design `docs/20_final_design_predeclared.md`; manifest `docs/20_freeze_manifest.json`, all 24 hashed files unchanged after the run). 2,880 runs completed (30 seeds × 4 workloads × 6 strategies × [3 replicates local information + 1 replicate oracle information]); no run was repeated, dropped or replaced; no result from any other seed pool is in this document. Unit of analysis = seed (mean over its replicates). Tests: two-sided paired sign-flip permutation (20,000), paired bootstrap 95 % CI (10,000); Holm over the 20 pre-declared primary tests. p = "<0.0001" means no permutation in 20,000 was as extreme.

## 0. Reading of the final results (applying the pre-declared reading rules)

A difference is called supported only if Holm p < 0.05, the paired 95 % CI excludes 0 and the sign is as stated. Non-significance is **not** read as equivalence.

**Supported by the final evaluation**
1. **LT delivers more messages on time than primary_only** (2 s, local information): single stream +0.0546 [+0.0421, +0.0678] (Holm 0.0010; LT higher in 29 of 30 seeds), mf96 +0.0412 [+0.0206, +0.0622] (Holm 0.016), mf144 +0.0326 [+0.0151, +0.0497] (Holm 0.015). At **mf24** the difference is +0.0371 [+0.0139, +0.0599] with raw p 0.0035 but **Holm p 0.053**: by the rule fixed in advance it is *not* supported after correction (the CI excludes 0 and the direction is the same as in the other workloads). The same direction holds at 1 s and 3 s (secondary) and in the exploratory TEST2 data.
2. **The gain is bought with few extra copies and little overhead**: LT sends 0.039–0.059 copies per message (0.11–0.15 extra hops per message) and adds +0.21 (single), +0.61 (mf24), +0.55 (mf96), +0.40 (mf144) PHY transmissions per message, i.e. +0.07 %, +4.8 %, +9.0 %, +7.1 % over primary_only, and +0.35 / +0.85 / +0.83 / +0.63 ms of airtime per message. Only 0.002–0.005 copies per message were unnecessary (primary on time anyway); backup failures were 0.001–0.006 per message. These are descriptive means with the CIs in the CSVs, not separately tested.
3. **always_copy is better than LT in the light-load workloads, at about 8–13 times the copies**: single stream −0.0980 [−0.1202, −0.0781] (Holm 0.0010; AC higher in 30 of 30 seeds) and mf24 −0.0740 [−0.1018, −0.0469] (Holm 0.0018), with AC sending 0.49–0.51 copies per message against 0.04–0.06 for LT (Δ copies −0.43 / −0.47). The final evaluation therefore does **not** support the idea that LT matches always_copy; it supports the weaker claim that LT recovers a share of its gain at a fraction of the copies (descriptive ratios of mean gains over primary_only: single 36 %, mf24 33 %, mf96 53 %, from 8–12 % of the copies; not tested).

**Not supported / not demonstrated**
4. **LT versus always_copy under heavy load** is unresolved after correction: mf96 −0.0362 [−0.0661, −0.0065] (raw p 0.027, Holm 0.29) and mf144 +0.0404 [+0.0138, +0.0673] (raw p 0.0077, Holm 0.11). In the descriptive means always_copy lowers the *primary* traffic's on-time share sharply (mf96 0.512 vs 0.636 for primary_only; mf144 0.374 vs 0.576), which is the mechanism behind its weaker result at mf144; this is an association from the means and was not tested as a mediator.
5. **LT versus no_shared_relays and spatial_sep**: no difference demonstrated in any workload (|Δ| ≤ 0.011; CIs of about ±0.02; Holm p ≥ 0.94). With 30 seeds these intervals cannot exclude differences up to about 0.02 in either direction.
6. **LT versus better_single** (the backup replaces the primary, no extra copy): better_single is nominally higher than LT in all four workloads (Δ LT−BS = −0.0202 [−0.0348, −0.0058], −0.0155 [−0.0417, +0.0095], −0.0157 [−0.0299, −0.0004], −0.0154 [−0.0265, −0.0038]), with Holm p of 0.13 / 1.0 / 0.51 / 0.16, so by the rule fixed in advance the final evaluation demonstrates **neither** that LT is better **nor** that BS is better. The consistent sign across the four workloads (BS higher in 19 / 19 / 22 / 21 of 30 seeds) and the unadjusted oracle-information contrasts (BS higher at mf24, mf96, mf144, nominal p 0.024 / 0.010 / 0.0011) point the same way; they are secondary and not corrected for multiplicity. What the data do **not** show is any advantage of LT's extra copy over replacing the primary.

**Not tested here** (no component ablation is part of the final evaluation): the contribution of the risk trigger, the per-hop feasibility test, the mobility-diversity gate θ_M or path diversity to any difference above. No improvement is attributed to any single component.

**Information degradation (secondary, descriptive; oracle uses one replicate).** LT − primary_only under oracle information: +0.0847 (single), +0.1430 (mf24), +0.1242 (mf96), +0.1219 (mf144), against +0.055 / +0.037 / +0.041 / +0.033 under local information, with LT's copies per message about 0.08 / 0.15 / 0.15 / 0.16 (oracle) versus 0.06 / 0.04 / 0.04 / 0.06 (local). Realistic information halves or worse the benefit seen with perfect information.

## 1. Per-strategy means, local information (primary), 2 s deadline
Mean over 30 seeds (each a mean of 3 replicates); on-time CI = bootstrap 95 % CI of the mean; copies and overhead per foreground message. "Primary on-time" = share of messages whose *primary* copy arrived on time (the copy's effect on other traffic shows here). tx = PHY transmissions per message including retries, ACKs, AODV/ARP control and reports; air = airtime per message (ms).

| workload | strategy | on-time 2 s [95 % CI] | 1 s | 3 s | primary on-time | copies/msg | copy hops/msg | tx/msg | air ms/msg | rescued/msg | unnecessary copies/msg | backup failures/msg |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| single | PO | 0.6876 [0.6588, 0.7160] | 0.6488 | 0.6934 | 0.6876 | 0.0000 | 0.0000 | 290.14 | 242.75 | 0.0000 | 0.0000 | 0.0000 |
| single | LT | 0.7423 [0.7075, 0.7721] | 0.7024 | 0.7490 | 0.6858 | 0.0594 | 0.1466 | 290.35 | 243.10 | 0.0565 | 0.0018 | 0.0011 |
| single | AC | 0.8403 [0.8151, 0.8628] | 0.8149 | 0.8435 | 0.6865 | 0.4854 | 1.2435 | 292.75 | 246.73 | 0.1537 | 0.3281 | 0.0086 |
| single | NSR | 0.7472 [0.7160, 0.7767] | 0.7073 | 0.7537 | 0.6885 | 0.0639 | 0.1434 | 290.27 | 243.06 | 0.0587 | 0.0020 | 0.0033 |
| single | SS | 0.7508 [0.7197, 0.7809] | 0.7097 | 0.7568 | 0.6945 | 0.0619 | 0.1781 | 290.54 | 243.30 | 0.0563 | 0.0020 | 0.0036 |
| single | BS | 0.7625 [0.7322, 0.7893] | 0.7188 | 0.7683 | 0.6958 | 0.0000 | 0.0000 | 290.44 | 242.57 | 0.0667 | 0.0000 | 0.0000 |
| mf24 | PO | 0.7090 [0.6498, 0.7617] | 0.7046 | 0.7107 | 0.7090 | 0.0000 | 0.0000 | 12.61 | 12.41 | 0.0000 | 0.0000 | 0.0000 |
| mf24 | LT | 0.7461 [0.6936, 0.7910] | 0.7413 | 0.7479 | 0.7130 | 0.0393 | 0.1110 | 13.22 | 13.25 | 0.0331 | 0.0053 | 0.0010 |
| mf24 | AC | 0.8201 [0.7805, 0.8578] | 0.8166 | 0.8220 | 0.6757 | 0.5096 | 1.3083 | 15.64 | 16.96 | 0.1444 | 0.3599 | 0.0116 |
| mf24 | NSR | 0.7488 [0.7005, 0.7974] | 0.7434 | 0.7507 | 0.7102 | 0.0458 | 0.1229 | 12.96 | 12.89 | 0.0387 | 0.0050 | 0.0024 |
| mf24 | SS | 0.7461 [0.6958, 0.7959] | 0.7407 | 0.7480 | 0.7096 | 0.0441 | 0.1370 | 13.19 | 13.17 | 0.0365 | 0.0047 | 0.0030 |
| mf24 | BS | 0.7617 [0.7105, 0.8117] | 0.7570 | 0.7634 | 0.6868 | 0.0000 | 0.0000 | 12.94 | 12.82 | 0.0749 | 0.0000 | 0.0000 |
| mf96 | PO | 0.6363 [0.5857, 0.6852] | 0.6335 | 0.6378 | 0.6363 | 0.0000 | 0.0000 | 6.20 | 7.33 | 0.0000 | 0.0000 | 0.0000 |
| mf96 | LT | 0.6774 [0.6293, 0.7209] | 0.6741 | 0.6795 | 0.6426 | 0.0411 | 0.1118 | 6.75 | 8.16 | 0.0348 | 0.0045 | 0.0019 |
| mf96 | AC | 0.7136 [0.6859, 0.7395] | 0.7098 | 0.7156 | 0.5121 | 0.5034 | 1.2750 | 9.68 | 12.86 | 0.2015 | 0.2620 | 0.0549 |
| mf96 | NSR | 0.6730 [0.6312, 0.7126] | 0.6699 | 0.6750 | 0.6321 | 0.0484 | 0.1236 | 6.69 | 8.08 | 0.0410 | 0.0044 | 0.0033 |
| mf96 | SS | 0.6824 [0.6354, 0.7278] | 0.6793 | 0.6845 | 0.6384 | 0.0527 | 0.1644 | 6.80 | 8.25 | 0.0440 | 0.0043 | 0.0046 |
| mf96 | BS | 0.6931 [0.6491, 0.7362] | 0.6900 | 0.6950 | 0.6315 | 0.0000 | 0.0000 | 6.69 | 8.03 | 0.0617 | 0.0000 | 0.0000 |
| mf144 | PO | 0.5763 [0.5279, 0.6232] | 0.5729 | 0.5781 | 0.5763 | 0.0000 | 0.0000 | 5.57 | 6.96 | 0.0000 | 0.0000 | 0.0000 |
| mf144 | LT | 0.6089 [0.5708, 0.6469] | 0.6054 | 0.6104 | 0.5635 | 0.0550 | 0.1530 | 5.96 | 7.58 | 0.0453 | 0.0036 | 0.0062 |
| mf144 | AC | 0.5685 [0.5418, 0.5925] | 0.5625 | 0.5701 | 0.3741 | 0.5150 | 1.3077 | 7.65 | 10.80 | 0.1944 | 0.1906 | 0.1519 |
| mf144 | NSR | 0.6021 [0.5633, 0.6371] | 0.5983 | 0.6042 | 0.5563 | 0.0587 | 0.1520 | 5.98 | 7.65 | 0.0458 | 0.0036 | 0.0096 |
| mf144 | SS | 0.5981 [0.5610, 0.6354] | 0.5947 | 0.5998 | 0.5516 | 0.0614 | 0.1894 | 5.92 | 7.59 | 0.0466 | 0.0036 | 0.0117 |
| mf144 | BS | 0.6243 [0.5850, 0.6635] | 0.6206 | 0.6259 | 0.5664 | 0.0000 | 0.0000 | 6.02 | 7.59 | 0.0578 | 0.0000 | 0.0000 |

Strategy codes: PO primary_only; LT lifetime_rule (the proposed method); AC always_copy; NSR no_shared_relays; SS spatial_sep; BS better_single (the backup *replaces* the primary; no extra copy).

## 2. PRIMARY analysis: LT minus each other strategy, 2 s on-time, local information (20 tests, Holm)
Positive = LT better. "better/worse" = number of seeds where LT was higher/lower. Overhead columns are paired mean differences LT − other, per message.

| workload | contrast | Δ on-time [95 % CI] | p (perm) | p (Holm, 20) | seeds LT better/worse | Δ copies | Δ copy hops | Δ tx | Δ air ms | Δ primary on-time |
|---|---|---|---|---|---|---|---|---|---|---|
| single | LT - PO | +0.0546 [+0.0421, +0.0678] | <0.0001 | 0.0010 | 29/1 | +0.0594 | +0.1466 | +0.2095 | +0.3502 | -0.0018 |
| single | LT - AC | -0.0980 [-0.1202, -0.0781] | <0.0001 | 0.0010 | 0/30 | -0.4260 | -1.0969 | -2.4026 | -3.6296 | -0.0007 |
| single | LT - NSR | -0.0049 [-0.0148, +0.0046] | 0.3464 | 1.0000 | 9/15 | -0.0046 | +0.0033 | +0.0787 | +0.0349 | -0.0027 |
| single | LT - SS | -0.0086 [-0.0193, +0.0016] | 0.1272 | 1.0000 | 11/18 | -0.0026 | -0.0315 | -0.1887 | -0.2009 | -0.0087 |
| single | LT - BS | -0.0202 [-0.0348, -0.0058] | 0.0100 | 0.1300 | 8/19 | +0.0594 | +0.1466 | -0.0902 | +0.5254 | -0.0100 |
| mf24 | LT - PO | +0.0371 [+0.0139, +0.0599] | 0.0035 | 0.0532 | 22/7 | +0.0393 | +0.1110 | +0.6065 | +0.8454 | +0.0041 |
| mf24 | LT - AC | -0.0740 [-0.1018, -0.0469] | 0.0001 | 0.0018 | 3/27 | -0.4703 | -1.1973 | -2.4268 | -3.7094 | +0.0373 |
| mf24 | LT - NSR | -0.0027 [-0.0236, +0.0197] | 0.8130 | 1.0000 | 13/17 | -0.0066 | -0.0119 | +0.2571 | +0.3629 | +0.0029 |
| mf24 | LT - SS | +0.0000 [-0.0185, +0.0197] | 0.9974 | 1.0000 | 17/13 | -0.0048 | -0.0260 | +0.0254 | +0.0817 | +0.0035 |
| mf24 | LT - BS | -0.0155 [-0.0417, +0.0095] | 0.2578 | 1.0000 | 11/19 | +0.0393 | +0.1110 | +0.2749 | +0.4360 | +0.0263 |
| mf96 | LT - PO | +0.0412 [+0.0206, +0.0622] | 0.0010 | 0.0160 | 23/7 | +0.0411 | +0.1118 | +0.5547 | +0.8271 | +0.0064 |
| mf96 | LT - AC | -0.0362 [-0.0661, -0.0065] | 0.0266 | 0.2926 | 10/20 | -0.4623 | -1.1632 | -2.9243 | -4.7091 | +0.1305 |
| mf96 | LT - NSR | +0.0044 [-0.0169, +0.0260] | 0.6968 | 1.0000 | 15/15 | -0.0073 | -0.0118 | +0.0647 | +0.0742 | +0.0105 |
| mf96 | LT - SS | -0.0050 [-0.0261, +0.0169] | 0.6634 | 1.0000 | 12/18 | -0.0116 | -0.0526 | -0.0433 | -0.0942 | +0.0042 |
| mf96 | LT - BS | -0.0157 [-0.0299, -0.0004] | 0.0510 | 0.5105 | 8/22 | +0.0411 | +0.1118 | +0.0687 | +0.1293 | +0.0112 |
| mf144 | LT - PO | +0.0326 [+0.0151, +0.0497] | 0.0009 | 0.0153 | 24/6 | +0.0550 | +0.1530 | +0.3963 | +0.6255 | -0.0128 |
| mf144 | LT - AC | +0.0404 [+0.0138, +0.0673] | 0.0077 | 0.1085 | 20/10 | -0.4600 | -1.1547 | -1.6873 | -3.2144 | +0.1895 |
| mf144 | LT - NSR | +0.0068 [-0.0054, +0.0191] | 0.2959 | 1.0000 | 16/14 | -0.0037 | +0.0010 | -0.0209 | -0.0642 | +0.0073 |
| mf144 | LT - SS | +0.0107 [-0.0012, +0.0229] | 0.1045 | 0.9405 | 19/11 | -0.0064 | -0.0364 | +0.0402 | -0.0135 | +0.0119 |
| mf144 | LT - BS | -0.0154 [-0.0265, -0.0038] | 0.0130 | 0.1566 | 9/21 | +0.0550 | +0.1530 | -0.0607 | -0.0084 | -0.0029 |

CSV: `docs/20_final_primary_contrasts.csv` (also t-test and Wilcoxon p-values).

## 3. Secondary analyses (unadjusted, descriptive, NOT part of the Holm family)
Oracle information uses replicate 0 only (one run per seed); 1 s and 3 s deadlines use the same local-information runs as section 2. Unadjusted p-values over 40 contrasts: a nominal p < 0.05 here is expected to occur by chance in about 2 of 40.

| info | workload | deadline | contrast | Δ [95 % CI] | p (unadj.) | seeds LT better/worse |
|---|---|---|---|---|---|---|
| oracle | single | 2s | LT - PO | +0.0847 [+0.0628, +0.1066] | <0.0001 | 26/2 |
| oracle | single | 2s | LT - AC | -0.0902 [-0.1142, -0.0661] | <0.0001 | 1/28 |
| oracle | single | 2s | LT - NSR | +0.0077 [-0.0066, +0.0219] | 0.3495 | 14/8 |
| oracle | single | 2s | LT - SS | +0.0000 [-0.0164, +0.0164] | 1.0000 | 13/14 |
| oracle | single | 2s | LT - BS | -0.0022 [-0.0279, +0.0219] | 0.9030 | 13/14 |
| oracle | mf24 | 2s | LT - PO | +0.1430 [+0.0926, +0.1997] | <0.0001 | 27/3 |
| oracle | mf24 | 2s | LT - AC | -0.0479 [-0.0811, -0.0194] | 0.0027 | 7/23 |
| oracle | mf24 | 2s | LT - NSR | -0.0070 [-0.0397, +0.0305] | 0.7099 | 12/18 |
| oracle | mf24 | 2s | LT - SS | -0.0013 [-0.0260, +0.0252] | 0.9281 | 17/12 |
| oracle | mf24 | 2s | LT - BS | -0.0294 [-0.0533, -0.0054] | 0.0242 | 9/20 |
| oracle | mf96 | 2s | LT - PO | +0.1242 [+0.0756, +0.1752] | 0.0001 | 25/5 |
| oracle | mf96 | 2s | LT - AC | +0.0025 [-0.0171, +0.0215] | 0.8034 | 19/11 |
| oracle | mf96 | 2s | LT - NSR | +0.0030 [-0.0204, +0.0278] | 0.8097 | 15/15 |
| oracle | mf96 | 2s | LT - SS | -0.0048 [-0.0203, +0.0115] | 0.5756 | 14/16 |
| oracle | mf96 | 2s | LT - BS | -0.0377 [-0.0642, -0.0110] | 0.0100 | 5/25 |
| oracle | mf144 | 2s | LT - PO | +0.1219 [+0.0826, +0.1639] | <0.0001 | 26/4 |
| oracle | mf144 | 2s | LT - AC | +0.0883 [+0.0658, +0.1099] | <0.0001 | 26/4 |
| oracle | mf144 | 2s | LT - NSR | +0.0040 [-0.0127, +0.0199] | 0.6375 | 16/14 |
| oracle | mf144 | 2s | LT - SS | +0.0313 [+0.0100, +0.0550] | 0.0078 | 20/10 |
| oracle | mf144 | 2s | LT - BS | -0.0333 [-0.0504, -0.0162] | 0.0011 | 6/24 |
| local | single | 1s | LT - PO | +0.0536 [+0.0393, +0.0689] | <0.0001 | 27/3 |
| local | single | 1s | LT - AC | -0.1126 [-0.1361, -0.0905] | <0.0001 | 0/30 |
| local | single | 1s | LT - NSR | -0.0049 [-0.0155, +0.0047] | 0.3807 | 12/11 |
| local | single | 1s | LT - SS | -0.0073 [-0.0202, +0.0046] | 0.2868 | 13/17 |
| local | single | 1s | LT - BS | -0.0164 [-0.0326, -0.0005] | 0.0659 | 9/18 |
| local | mf24 | 1s | LT - PO | +0.0367 [+0.0149, +0.0587] | 0.0041 | 23/7 |
| local | mf24 | 1s | LT - AC | -0.0753 [-0.1021, -0.0479] | <0.0001 | 3/27 |
| local | mf24 | 1s | LT - NSR | -0.0021 [-0.0227, +0.0195] | 0.8519 | 14/16 |
| local | mf24 | 1s | LT - SS | +0.0006 [-0.0176, +0.0201] | 0.9484 | 18/12 |
| local | mf24 | 1s | LT - BS | -0.0157 [-0.0415, +0.0095] | 0.2487 | 11/19 |
| local | mf96 | 1s | LT - PO | +0.0406 [+0.0199, +0.0618] | 0.0010 | 23/7 |
| local | mf96 | 1s | LT - AC | -0.0358 [-0.0660, -0.0055] | 0.0292 | 10/20 |
| local | mf96 | 1s | LT - NSR | +0.0042 [-0.0166, +0.0259] | 0.7061 | 15/15 |
| local | mf96 | 1s | LT - SS | -0.0052 [-0.0266, +0.0168] | 0.6406 | 11/18 |
| local | mf96 | 1s | LT - BS | -0.0160 [-0.0300, -0.0007] | 0.0445 | 7/23 |
| local | mf144 | 1s | LT - PO | +0.0326 [+0.0156, +0.0497] | 0.0006 | 24/6 |
| local | mf144 | 1s | LT - AC | +0.0429 [+0.0160, +0.0695] | 0.0047 | 21/9 |
| local | mf144 | 1s | LT - NSR | +0.0071 [-0.0049, +0.0189] | 0.2587 | 17/13 |
| local | mf144 | 1s | LT - SS | +0.0107 [-0.0014, +0.0226] | 0.0969 | 19/11 |
| local | mf144 | 1s | LT - BS | -0.0152 [-0.0261, -0.0038] | 0.0130 | 10/20 |
| local | single | 3s | LT - PO | +0.0556 [+0.0432, +0.0692] | <0.0001 | 29/1 |
| local | single | 3s | LT - AC | -0.0945 [-0.1158, -0.0756] | <0.0001 | 0/30 |
| local | single | 3s | LT - NSR | -0.0047 [-0.0149, +0.0051] | 0.3858 | 10/16 |
| local | single | 3s | LT - SS | -0.0078 [-0.0188, +0.0024] | 0.1787 | 10/18 |
| local | single | 3s | LT - BS | -0.0193 [-0.0335, -0.0055] | 0.0138 | 8/19 |
| local | mf24 | 3s | LT - PO | +0.0372 [+0.0144, +0.0601] | 0.0038 | 22/7 |
| local | mf24 | 3s | LT - AC | -0.0740 [-0.1013, -0.0471] | <0.0001 | 3/27 |
| local | mf24 | 3s | LT - NSR | -0.0028 [-0.0243, +0.0192] | 0.8098 | 13/17 |
| local | mf24 | 3s | LT - SS | -0.0000 [-0.0183, +0.0202] | 0.9966 | 16/14 |
| local | mf24 | 3s | LT - BS | -0.0155 [-0.0424, +0.0109] | 0.2603 | 11/19 |
| local | mf96 | 3s | LT - PO | +0.0417 [+0.0209, +0.0633] | 0.0008 | 23/7 |
| local | mf96 | 3s | LT - AC | -0.0362 [-0.0665, -0.0065] | 0.0262 | 10/20 |
| local | mf96 | 3s | LT - NSR | +0.0045 [-0.0166, +0.0255] | 0.6961 | 15/14 |
| local | mf96 | 3s | LT - SS | -0.0050 [-0.0255, +0.0167] | 0.6639 | 11/19 |
| local | mf96 | 3s | LT - BS | -0.0155 [-0.0297, -0.0001] | 0.0546 | 7/23 |
| local | mf144 | 3s | LT - PO | +0.0323 [+0.0142, +0.0501] | 0.0010 | 24/6 |
| local | mf144 | 3s | LT - AC | +0.0403 [+0.0134, +0.0677] | 0.0082 | 20/10 |
| local | mf144 | 3s | LT - NSR | +0.0061 [-0.0061, +0.0183] | 0.3408 | 15/15 |
| local | mf144 | 3s | LT - SS | +0.0106 [-0.0017, +0.0226] | 0.1072 | 19/11 |
| local | mf144 | 3s | LT - BS | -0.0155 [-0.0268, -0.0040] | 0.0127 | 9/21 |

CSV: `docs/20_final_secondary_contrasts.csv`. Oracle-information means are in `docs/20_final_means.csv`.
