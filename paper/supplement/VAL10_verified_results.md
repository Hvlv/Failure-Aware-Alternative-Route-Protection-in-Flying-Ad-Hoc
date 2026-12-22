# docs/25 VAL10 final validation of LT+E1 (fixed N, seven scenarios, fresh seeds)

Design pre-declared in `docs/25_design_predeclared.md` (frozen before any run; hashes in `docs/25_freeze_manifest.json`). Seeds 5301-5343 (fresh, N fixed by power analysis). LT+E1 = frozen LT + frozen E1 (tau 0.5), unchanged. RND = random extra copy with probability set per seed and scenario from the realised LT+E1 extra-copy rate of that seed.

Seeds per cell (min/max over strategies): mf24 base: [43]; mf24 zone8: [43]; mf24 hm: [43]; mf24 hl1: [43]; mf24 nohello: [43]; mf96 base: [43]; mf144 base: [43]

## 1. Means over seeds

| scenario | strategy | timely share (2 s) | copies per message | extra-trigger copies per message | copy airtime (s/run) | total airtime (s/run) |
|---|---|---|---|---|---|---|
| mf24 base | primary_only | 0.7348 | 0.0000 | 0.0000 | 0.00 | 8.7 |
| mf24 base | lifetime_rule | 0.7537 | 0.0415 | 0.0000 | 0.25 | 9.0 |
| mf24 base | lt23:E1@0.5 | 0.8091 | 0.1097 | 0.0735 | 0.82 | 9.7 |
| mf24 base | RND | 0.7869 | 0.1055 | 0.0704 | 0.62 | 9.6 |
| mf24 base | always_copy | 0.8419 | 0.5020 | 0.0000 | 2.83 | 12.1 |
| mf24 base | no_shared_relays | 0.7760 | 0.0399 | 0.0000 | 0.22 | 9.0 |
| mf24 base | spatial_sep | 0.7567 | 0.0415 | 0.0000 | 0.29 | 8.9 |
| mf24 base | better_single | 0.7732 | 0.0000 | 0.0000 | 0.41 | 8.8 |
| mf24 zone8 | primary_only | 0.5224 | 0.0000 | 0.0000 | 0.00 | 10.6 |
| mf24 zone8 | lifetime_rule | 0.5459 | 0.0414 | 0.0000 | 0.33 | 11.2 |
| mf24 zone8 | lt23:E1@0.5 | 0.6066 | 0.1672 | 0.1236 | 1.54 | 12.3 |
| mf24 zone8 | RND | 0.5874 | 0.1643 | 0.1217 | 1.28 | 12.1 |
| mf24 zone8 | always_copy | 0.6422 | 0.4955 | 0.0000 | 3.71 | 14.5 |
| mf24 zone8 | no_shared_relays | 0.5593 | 0.0449 | 0.0000 | 0.37 | 11.1 |
| mf24 zone8 | spatial_sep | 0.5551 | 0.0492 | 0.0000 | 0.48 | 11.4 |
| mf24 zone8 | better_single | 0.5607 | 0.0000 | 0.0000 | 0.47 | 11.1 |
| mf24 hm | primary_only | 0.6919 | 0.0000 | 0.0000 | 0.00 | 9.3 |
| mf24 hm | lifetime_rule | 0.7556 | 0.0500 | 0.0000 | 0.28 | 9.9 |
| mf24 hm | lt23:E1@0.5 | 0.7646 | 0.1046 | 0.0534 | 0.71 | 10.3 |
| mf24 hm | RND | 0.7399 | 0.1057 | 0.0537 | 0.59 | 10.1 |
| mf24 hm | always_copy | 0.8177 | 0.4424 | 0.0000 | 2.40 | 12.2 |
| mf24 hm | no_shared_relays | 0.7463 | 0.0637 | 0.0000 | 0.36 | 9.8 |
| mf24 hm | spatial_sep | 0.7275 | 0.0633 | 0.0000 | 0.43 | 9.7 |
| mf24 hm | better_single | 0.7479 | 0.0000 | 0.0000 | 0.65 | 9.3 |
| mf24 hl1 | primary_only | 0.7939 | 0.0000 | 0.0000 | 0.00 | 9.5 |
| mf24 hl1 | lifetime_rule | 0.8149 | 0.0301 | 0.0000 | 0.18 | 9.7 |
| mf24 hl1 | lt23:E1@0.5 | 0.8360 | 0.0996 | 0.0686 | 0.79 | 10.4 |
| mf24 hl1 | RND | 0.8155 | 0.0980 | 0.0677 | 0.58 | 9.9 |
| mf24 hl1 | always_copy | 0.8611 | 0.5016 | 0.0000 | 2.89 | 12.8 |
| mf24 hl1 | no_shared_relays | 0.8150 | 0.0328 | 0.0000 | 0.18 | 9.7 |
| mf24 hl1 | spatial_sep | 0.8212 | 0.0319 | 0.0000 | 0.22 | 9.7 |
| mf24 hl1 | better_single | 0.8124 | 0.0000 | 0.0000 | 0.25 | 9.4 |
| mf24 nohello | primary_only | 0.7491 | 0.0000 | 0.0000 | 0.00 | 9.7 |
| mf24 nohello | lifetime_rule | 0.8090 | 0.0711 | 0.0000 | 0.41 | 10.1 |
| mf24 nohello | lt23:E1@0.5 | 0.8426 | 0.1301 | 0.0738 | 0.97 | 11.2 |
| mf24 nohello | RND | 0.8421 | 0.1339 | 0.0701 | 0.77 | 10.7 |
| mf24 nohello | always_copy | 0.8761 | 0.5347 | 0.0000 | 3.02 | 13.3 |
| mf24 nohello | no_shared_relays | 0.8138 | 0.0820 | 0.0000 | 0.44 | 10.3 |
| mf24 nohello | spatial_sep | 0.8204 | 0.0701 | 0.0000 | 0.46 | 10.3 |
| mf24 nohello | better_single | 0.8175 | 0.0000 | 0.0000 | 0.39 | 9.7 |
| mf96 base | primary_only | 0.6672 | 0.0000 | 0.0000 | 0.00 | 21.7 |
| mf96 base | lifetime_rule | 0.6938 | 0.0464 | 0.0000 | 1.31 | 23.0 |
| mf96 base | lt23:E1@0.5 | 0.7293 | 0.1382 | 0.0911 | 4.92 | 27.0 |
| mf96 base | RND | 0.6767 | 0.1362 | 0.0873 | 3.81 | 25.3 |
| mf96 base | always_copy | 0.7022 | 0.5065 | 0.0000 | 14.82 | 37.9 |
| mf96 base | no_shared_relays | 0.6958 | 0.0496 | 0.0000 | 1.38 | 23.0 |
| mf96 base | spatial_sep | 0.6872 | 0.0486 | 0.0000 | 1.64 | 23.3 |
| mf96 base | better_single | 0.6920 | 0.0000 | 0.0000 | 1.77 | 22.6 |
| mf144 base | primary_only | 0.5588 | 0.0000 | 0.0000 | 0.00 | 29.0 |
| mf144 base | lifetime_rule | 0.6111 | 0.0517 | 0.0000 | 2.32 | 32.9 |
| mf144 base | lt23:E1@0.5 | 0.6313 | 0.1831 | 0.1118 | 9.27 | 37.7 |
| mf144 base | RND | 0.5902 | 0.1812 | 0.1129 | 8.32 | 37.0 |
| mf144 base | always_copy | 0.5652 | 0.5126 | 0.0000 | 20.98 | 45.9 |
| mf144 base | no_shared_relays | 0.6012 | 0.0566 | 0.0000 | 2.56 | 32.6 |
| mf144 base | spatial_sep | 0.6013 | 0.0612 | 0.0000 | 3.34 | 32.9 |
| mf144 base | better_single | 0.6188 | 0.0000 | 0.0000 | 3.05 | 32.0 |

### Realised copy budget: LT+E1 versus RND (per scenario, mean over seeds)

| scenario | LT+E1 copies/msg | RND copies/msg | difference (RND - E1) | seeds with |difference| > 0.01 |
|---|---|---|---|---|
| mf24 base | 0.1097 | 0.1055 | -0.0042 | 21/43 |
| mf24 zone8 | 0.1672 | 0.1643 | -0.0028 | 26/43 |
| mf24 hm | 0.1046 | 0.1057 | +0.0012 | 19/43 |
| mf24 hl1 | 0.0996 | 0.0980 | -0.0016 | 26/43 |
| mf24 nohello | 0.1301 | 0.1339 | +0.0038 | 31/43 |
| mf96 base | 0.1382 | 0.1362 | -0.0020 | 31/43 |
| mf144 base | 0.1831 | 0.1812 | -0.0019 | 37/43 |

## 1. CONFIRMATORY family (Holm over 3): pooled over all seven scenarios, including hl1

| contrast (mean over the 7 scenarios of the per-seed difference) | seeds | d timely share | 95% CI | SD of per-seed d | p (perm) | p Holm | verdict |
|---|---|---|---|---|---|---|---|
| LT+E1 - matched random | 43 | +0.0258 | [+0.0170, +0.0345] | 0.0296 | 0.0000 | 0.0001 | SUPPORTED (better) |
| LT+E1 - better_single | 43 | +0.0281 | [+0.0189, +0.0381] | 0.0326 | 0.0000 | 0.0001 | SUPPORTED (better) |
| LT+E1 - LT | 43 | +0.0336 | [+0.0248, +0.0429] | 0.0306 | 0.0000 | 0.0001 | SUPPORTED (better) |

## 1b. SECONDARY pooled family (Holm over 4)

| contrast (mean over the 7 scenarios of the per-seed difference) | seeds | d timely share | 95% CI | SD of per-seed d | p (perm) | p Holm | verdict |
|---|---|---|---|---|---|---|---|
| LT+E1 - primary_only | 43 | +0.0716 | [+0.0582, +0.0858] | 0.0473 | 0.0000 | 0.0002 | SUPPORTED (better) |
| LT+E1 - always_copy | 43 | -0.0124 | [-0.0233, -0.0018] | 0.0362 | 0.0308 | 0.0308 | SIGNIFICANTLY WORSE |
| LT+E1 - no_shared_relays | 43 | +0.0303 | [+0.0200, +0.0409] | 0.0351 | 0.0000 | 0.0002 | SUPPORTED (better) |
| LT+E1 - spatial_sep | 43 | +0.0357 | [+0.0265, +0.0451] | 0.0317 | 0.0000 | 0.0002 | SUPPORTED (better) |

### Sign consistency across the seven scenarios (per-scenario mean difference > 0)

| contrast | scenarios with d > 0 (of 7) | scenarios (d in points) |
|---|---|---|
| LT+E1 - random | 7 | mf24-base +2.2; mf24-zone8 +1.9; mf24-hm +2.5; mf24-hl1 +2.0; mf24-nohello +0.1; mf96-base +5.3; mf144-base +4.1 |
| LT+E1 - BS | 7 | mf24-base +3.6; mf24-zone8 +4.6; mf24-hm +1.7; mf24-hl1 +2.4; mf24-nohello +2.5; mf96-base +3.7; mf144-base +1.3 |
| LT+E1 - LT | 7 | mf24-base +5.5; mf24-zone8 +6.1; mf24-hm +0.9; mf24-hl1 +2.1; mf24-nohello +3.4; mf96-base +3.5; mf144-base +2.0 |

## 1c. Replication overhead (pooled over the seven scenarios; per-seed mean over scenarios)

| strategy | timely share | copies per message | copy airtime (s/run) | total airtime (s/run) |
|---|---|---|---|---|
| primary_only | 0.6740 | 0.0000 | 0.00 | 14.1 |
| lifetime_rule | 0.7120 | 0.0474 | 0.72 | 15.1 |
| lt23:E1@0.5 | 0.7456 | 0.1332 | 2.72 | 17.0 |
| RND | 0.7198 | 0.1321 | 2.28 | 16.4 |
| always_copy | 0.7581 | 0.4993 | 7.24 | 21.2 |
| no_shared_relays | 0.7153 | 0.0528 | 0.79 | 15.1 |
| spatial_sep | 0.7099 | 0.0522 | 0.98 | 15.2 |
| better_single | 0.7175 | 0.0000 | 1.00 | 14.7 |

| contrast | d copies/msg [95% CI] | d copy airtime s/run [95% CI] | d total airtime s/run [95% CI] | timely gain per +0.01 copies/msg |
|---|---|---|---|---|
| LT+E1 - random | +0.0011 [-0.0028, +0.0052] | +0.4357 [+0.3187, +0.5523] | +0.5623 [+0.3249, +0.8160] | n/a (budget matched by design) |
| LT+E1 - LT | +0.0857 [+0.0730, +0.0998] | +1.9928 [+1.7199, +2.2755] | +1.8414 [+1.5598, +2.1290] | +0.39 points |
| LT+E1 - BS | +0.1332 [+0.1184, +0.1489] | +1.7204 [+1.4644, +1.9952] | +2.2667 [+1.9178, +2.6247] | +0.21 points |
| LT+E1 - AC | -0.3661 [-0.3923, -0.3380] | -4.5176 [-4.8863, -4.1310] | -4.2777 [-4.7082, -3.8009] | +0.03 points |

Budget-match criterion (pre-declared): pooled realised copies per message of random minus LT+E1 = -0.0011; criterion |difference| <= 0.015 -> MET.

## 2. PER-SCENARIO contrasts, all seven scenarios (exploratory; Holm over 21; powered only for large effects)

| scenario | contrast (A - B) | seeds | d timely share | 95% CI | p (perm) | p Holm | d copies/msg | verdict |
|---|---|---|---|---|---|---|---|---|
| mf24 base | LT+E1 - matched random | 43 | +0.0222 | [-0.0006, +0.0443] | 0.0592 | 0.4464 | +0.0042 | not supported / inconclusive |
| mf24 base | LT+E1 - better_single | 43 | +0.0359 | [+0.0109, +0.0614] | 0.0097 | 0.1365 | +0.1097 | not supported / inconclusive |
| mf24 base | LT+E1 - LT | 43 | +0.0554 | [+0.0370, +0.0766] | 0.0000 | 0.0010 | +0.0682 | SUPPORTED (better) |
| mf24 zone8 | LT+E1 - matched random | 43 | +0.0191 | [+0.0006, +0.0372] | 0.0496 | 0.4464 | +0.0028 | not supported / inconclusive |
| mf24 zone8 | LT+E1 - better_single | 43 | +0.0459 | [+0.0255, +0.0659] | 0.0002 | 0.0034 | +0.1672 | SUPPORTED (better) |
| mf24 zone8 | LT+E1 - LT | 43 | +0.0606 | [+0.0374, +0.0856] | 0.0000 | 0.0010 | +0.1258 | SUPPORTED (better) |
| mf24 hm | LT+E1 - matched random | 43 | +0.0247 | [+0.0022, +0.0453] | 0.0345 | 0.3800 | -0.0012 | not supported / inconclusive |
| mf24 hm | LT+E1 - better_single | 43 | +0.0167 | [-0.0116, +0.0460] | 0.2701 | 0.8104 | +0.1046 | not supported / inconclusive |
| mf24 hm | LT+E1 - LT | 43 | +0.0090 | [-0.0152, +0.0305] | 0.4487 | 0.8974 | +0.0546 | not supported / inconclusive |
| mf24 hl1 | LT+E1 - matched random | 43 | +0.0205 | [+0.0019, +0.0400] | 0.0435 | 0.4350 | +0.0016 | not supported / inconclusive |
| mf24 hl1 | LT+E1 - better_single | 43 | +0.0235 | [-0.0032, +0.0526] | 0.1144 | 0.6864 | +0.0996 | not supported / inconclusive |
| mf24 hl1 | LT+E1 - LT | 43 | +0.0211 | [+0.0028, +0.0389] | 0.0273 | 0.3276 | +0.0695 | not supported / inconclusive |
| mf24 nohello | LT+E1 - matched random | 43 | +0.0006 | [-0.0235, +0.0240] | 0.9645 | 0.9645 | -0.0038 | not supported / inconclusive |
| mf24 nohello | LT+E1 - better_single | 43 | +0.0251 | [-0.0068, +0.0581] | 0.1397 | 0.6985 | +0.1301 | not supported / inconclusive |
| mf24 nohello | LT+E1 - LT | 43 | +0.0336 | [+0.0025, +0.0665] | 0.0504 | 0.4464 | +0.0589 | not supported / inconclusive |
| mf96 base | LT+E1 - matched random | 43 | +0.0525 | [+0.0344, +0.0711] | 0.0000 | 0.0010 | +0.0020 | SUPPORTED (better) |
| mf96 base | LT+E1 - better_single | 43 | +0.0373 | [+0.0136, +0.0622] | 0.0046 | 0.0690 | +0.1382 | not supported / inconclusive |
| mf96 base | LT+E1 - LT | 43 | +0.0354 | [+0.0133, +0.0582] | 0.0035 | 0.0560 | +0.0918 | not supported / inconclusive |
| mf144 base | LT+E1 - matched random | 43 | +0.0411 | [+0.0272, +0.0569] | 0.0000 | 0.0010 | +0.0019 | SUPPORTED (better) |
| mf144 base | LT+E1 - better_single | 43 | +0.0126 | [-0.0042, +0.0297] | 0.1639 | 0.6985 | +0.1831 | not supported / inconclusive |
| mf144 base | LT+E1 - LT | 43 | +0.0202 | [+0.0059, +0.0346] | 0.0106 | 0.1384 | +0.1314 | not supported / inconclusive |

## 3. PER-SCENARIO reference contrasts (exploratory; Holm over 28)

| scenario | contrast (A - B) | seeds | d timely share | 95% CI | p (perm) | p Holm | d copies/msg | verdict |
|---|---|---|---|---|---|---|---|---|
| mf24 base | LT+E1 - PO | 43 | +0.0744 | [+0.0474, +0.1026] | 0.0000 | 0.0014 | +0.1097 | SUPPORTED (better) |
| mf24 base | LT+E1 - AC | 43 | -0.0328 | [-0.0611, -0.0064] | 0.0238 | 0.1666 | -0.3923 | not supported / inconclusive |
| mf24 base | LT+E1 - NSR | 43 | +0.0331 | [+0.0132, +0.0540] | 0.0028 | 0.0364 | +0.0698 | SUPPORTED (better) |
| mf24 base | LT+E1 - SS | 43 | +0.0524 | [+0.0275, +0.0783] | 0.0002 | 0.0040 | +0.0682 | SUPPORTED (better) |
| mf24 zone8 | LT+E1 - PO | 43 | +0.0842 | [+0.0551, +0.1135] | 0.0000 | 0.0014 | +0.1672 | SUPPORTED (better) |
| mf24 zone8 | LT+E1 - AC | 43 | -0.0357 | [-0.0542, -0.0177] | 0.0005 | 0.0093 | -0.3284 | SIGNIFICANTLY WORSE |
| mf24 zone8 | LT+E1 - NSR | 43 | +0.0473 | [+0.0226, +0.0717] | 0.0008 | 0.0136 | +0.1223 | SUPPORTED (better) |
| mf24 zone8 | LT+E1 - SS | 43 | +0.0515 | [+0.0304, +0.0730] | 0.0001 | 0.0031 | +0.1180 | SUPPORTED (better) |
| mf24 hm | LT+E1 - PO | 43 | +0.0727 | [+0.0421, +0.1028] | 0.0001 | 0.0023 | +0.1046 | SUPPORTED (better) |
| mf24 hm | LT+E1 - AC | 43 | -0.0531 | [-0.0791, -0.0277] | 0.0003 | 0.0057 | -0.3378 | SIGNIFICANTLY WORSE |
| mf24 hm | LT+E1 - NSR | 43 | +0.0183 | [-0.0118, +0.0449] | 0.2364 | 0.3866 | +0.0409 | not supported / inconclusive |
| mf24 hm | LT+E1 - SS | 43 | +0.0371 | [+0.0127, +0.0617] | 0.0047 | 0.0500 | +0.0413 | not supported / inconclusive |
| mf24 hl1 | LT+E1 - PO | 43 | +0.0421 | [+0.0168, +0.0664] | 0.0014 | 0.0210 | +0.0996 | SUPPORTED (better) |
| mf24 hl1 | LT+E1 - AC | 43 | -0.0251 | [-0.0433, -0.0075] | 0.0090 | 0.0720 | -0.4021 | not supported / inconclusive |
| mf24 hl1 | LT+E1 - NSR | 43 | +0.0210 | [-0.0002, +0.0437] | 0.0727 | 0.3635 | +0.0668 | not supported / inconclusive |
| mf24 hl1 | LT+E1 - SS | 43 | +0.0148 | [-0.0053, +0.0353] | 0.1686 | 0.3866 | +0.0677 | not supported / inconclusive |
| mf24 nohello | LT+E1 - PO | 43 | +0.0935 | [+0.0585, +0.1286] | 0.0000 | 0.0014 | +0.1301 | SUPPORTED (better) |
| mf24 nohello | LT+E1 - AC | 43 | -0.0334 | [-0.0586, -0.0103] | 0.0064 | 0.0580 | -0.4046 | not supported / inconclusive |
| mf24 nohello | LT+E1 - NSR | 43 | +0.0289 | [-0.0053, +0.0659] | 0.1164 | 0.3866 | +0.0481 | not supported / inconclusive |
| mf24 nohello | LT+E1 - SS | 43 | +0.0222 | [-0.0026, +0.0471] | 0.0966 | 0.3866 | +0.0600 | not supported / inconclusive |
| mf96 base | LT+E1 - PO | 43 | +0.0620 | [+0.0334, +0.0927] | 0.0001 | 0.0023 | +0.1382 | SUPPORTED (better) |
| mf96 base | LT+E1 - AC | 43 | +0.0271 | [+0.0033, +0.0501] | 0.0291 | 0.1749 | -0.3683 | not supported / inconclusive |
| mf96 base | LT+E1 - NSR | 43 | +0.0335 | [+0.0120, +0.0543] | 0.0045 | 0.0500 | +0.0886 | not supported / inconclusive |
| mf96 base | LT+E1 - SS | 43 | +0.0421 | [+0.0173, +0.0685] | 0.0029 | 0.0364 | +0.0895 | SUPPORTED (better) |
| mf144 base | LT+E1 - PO | 43 | +0.0726 | [+0.0474, +0.0988] | 0.0000 | 0.0014 | +0.1831 | SUPPORTED (better) |
| mf144 base | LT+E1 - AC | 43 | +0.0661 | [+0.0493, +0.0836] | 0.0000 | 0.0014 | -0.3296 | SUPPORTED (better) |
| mf144 base | LT+E1 - NSR | 43 | +0.0302 | [+0.0130, +0.0484] | 0.0018 | 0.0252 | +0.1264 | SUPPORTED (better) |
| mf144 base | LT+E1 - SS | 43 | +0.0300 | [+0.0141, +0.0462] | 0.0005 | 0.0090 | +0.1219 | SUPPORTED (better) |

## 5. Scenario verification (pre-declared criteria; primary_only runs; relative to mf24 base)

| scenario | seeds | PO timely | RREQ/run | RERR/run | route true queue >= 3 share | link changes per pair-s (R=300 m) | criterion | result |
|---|---|---|---|---|---|---|---|---|
| mf24 base | 43 | 0.735 | 156 | 94 | 0.007 | 0.0415 | - | - |
| mf24 zone8 | 43 | 0.522 | 299 | 189 | 0.246 | 0.0416 | q>=3 share >= 10% | PASS (0.246) |
| mf24 hm | 43 | 0.692 | 184 | 154 | 0.011 | 0.0756 | link-change rate >= 1.25x base AND RERR >= 1.25x base | PASS (link-change x1.82, RERR x1.64) |
| mf24 hl1 | 43 | 0.794 | 259 | 175 | 0.009 | 0.0415 | RREQ >= 1.5x base AND RERR >= 1.5x base | PASS (RREQ x1.66, RERR x1.86) |
| mf24 nohello | 43 | 0.749 | 293 | 202 | 0.012 | 0.0415 | RREQ >= 1.5x base AND RERR >= 1.5x base | PASS (RREQ x1.88, RERR x2.15) |
| mf96 base | 43 | 0.667 | 278 | 260 | 0.061 | 0.0415 | q>=3 share >= 2x base AND PO timely < base | PASS (q ratio 9.18, d timely -0.068) |
| mf144 base | 43 | 0.559 | 350 | 438 | 0.137 | 0.0415 | q>=3 share >= 2x base AND PO timely < base | PASS (q ratio 20.56, d timely -0.176) |

## 6. Message-level detection and cost (all messages of all seeds pooled; from per-message logs)

Primary miss = the primary path alone did not deliver within 2 s (taken from the same run). "Feasible backup" = a backup that passes Deadline Feasibility, Per-Hop Survival and A_M >= theta_M (row field `copy` or `elig`). Rescue = primary missed and the extra copy arrived within 2 s.

### 6.a LT+E1

| scenario | msgs | primary miss rate | copies/msg | trigger | copies | precision P(primary miss given copy) [95% CI] | unnecessary (primary timely) | rescues (primary missed, copy timely) | useless (both missed) | rescues per copy |
|---|---|---|---|---|---|---|---|---|---|---|
| mf24 base | 30960 | 0.267 | 0.110 | all copies | 3397 | 0.716 [0.701, 0.731] | 965 (0.28) | 2364 | 68 | 0.696 |
| mf24 base | 30960 | 0.267 | 0.110 | LT trigger | 1120 | 0.844 [0.821, 0.864] | 175 (0.16) | 925 | 20 | 0.826 |
| mf24 base | 30960 | 0.267 | 0.110 | E1 extra | 2277 | 0.653 [0.633, 0.672] | 790 (0.35) | 1439 | 48 | 0.632 |
| mf24 zone8 | 30960 | 0.491 | 0.167 | all copies | 5175 | 0.837 [0.827, 0.847] | 843 (0.16) | 3014 | 1318 | 0.582 |
| mf24 zone8 | 30960 | 0.491 | 0.167 | LT trigger | 1348 | 0.901 [0.884, 0.916] | 133 (0.10) | 901 | 314 | 0.668 |
| mf24 zone8 | 30960 | 0.491 | 0.167 | E1 extra | 3827 | 0.814 [0.802, 0.826] | 710 (0.19) | 2113 | 1004 | 0.552 |
| mf24 hm | 30960 | 0.310 | 0.105 | all copies | 3238 | 0.735 [0.719, 0.750] | 859 (0.27) | 2304 | 75 | 0.712 |
| mf24 hm | 30960 | 0.310 | 0.105 | LT trigger | 1586 | 0.841 [0.822, 0.858] | 252 (0.16) | 1306 | 28 | 0.823 |
| mf24 hm | 30960 | 0.310 | 0.105 | E1 extra | 1652 | 0.633 [0.609, 0.655] | 607 (0.37) | 998 | 47 | 0.604 |
| mf24 hl1 | 30960 | 0.218 | 0.100 | all copies | 3083 | 0.567 [0.550, 0.585] | 1334 (0.43) | 1680 | 69 | 0.545 |
| mf24 hl1 | 30960 | 0.218 | 0.100 | LT trigger | 959 | 0.786 [0.759, 0.811] | 205 (0.21) | 735 | 19 | 0.766 |
| mf24 hl1 | 30960 | 0.218 | 0.100 | E1 extra | 2124 | 0.468 [0.447, 0.490] | 1129 (0.53) | 945 | 50 | 0.445 |
| mf24 nohello | 30960 | 0.238 | 0.130 | all copies | 4027 | 0.637 [0.622, 0.652] | 1461 (0.36) | 2494 | 72 | 0.619 |
| mf24 nohello | 30960 | 0.238 | 0.130 | LT trigger | 1741 | 0.902 [0.888, 0.915] | 170 (0.10) | 1534 | 37 | 0.881 |
| mf24 nohello | 30960 | 0.238 | 0.130 | E1 extra | 2286 | 0.435 [0.415, 0.456] | 1291 (0.56) | 960 | 35 | 0.420 |
| mf96 base | 123840 | 0.373 | 0.138 | all copies | 17110 | 0.817 [0.811, 0.822] | 3137 (0.18) | 12670 | 1303 | 0.741 |
| mf96 base | 123840 | 0.373 | 0.138 | LT trigger | 5831 | 0.895 [0.887, 0.902] | 613 (0.11) | 4863 | 355 | 0.834 |
| mf96 base | 123840 | 0.373 | 0.138 | E1 extra | 11279 | 0.776 [0.768, 0.784] | 2524 (0.22) | 7807 | 948 | 0.692 |
| mf144 base | 185760 | 0.489 | 0.183 | all copies | 34007 | 0.897 [0.894, 0.901] | 3487 (0.10) | 22274 | 8246 | 0.655 |
| mf144 base | 185760 | 0.489 | 0.183 | LT trigger | 13231 | 0.944 [0.940, 0.948] | 737 (0.06) | 9614 | 2880 | 0.727 |
| mf144 base | 185760 | 0.489 | 0.183 | E1 extra | 20776 | 0.868 [0.863, 0.872] | 2750 (0.13) | 12660 | 5366 | 0.609 |

| scenario | recall: share of ALL primary misses that got a copy [95% CI] | recall among misses that had a feasible backup | primary misses with NO feasible backup | primary misses rescued by the copy (share of all misses) |
|---|---|---|---|---|
| mf24 base | 0.294 [0.284, 0.304] | 0.634 [0.618, 0.649] | 0.536 | 0.286 |
| mf24 zone8 | 0.285 [0.278, 0.292] | 0.634 [0.622, 0.645] | 0.550 | 0.198 |
| mf24 hm | 0.248 [0.239, 0.257] | 0.591 [0.576, 0.606] | 0.580 | 0.240 |
| mf24 hl1 | 0.259 [0.249, 0.269] | 0.598 [0.580, 0.616] | 0.567 | 0.249 |
| mf24 nohello | 0.348 [0.338, 0.359] | 0.723 [0.708, 0.737] | 0.518 | 0.339 |
| mf96 base | 0.302 [0.298, 0.307] | 0.631 [0.625, 0.638] | 0.521 | 0.274 |
| mf144 base | 0.336 [0.333, 0.339] | 0.681 [0.676, 0.685] | 0.506 | 0.245 |

### 6.b LT

| scenario | msgs | primary miss rate | copies/msg | trigger | copies | precision P(primary miss given copy) [95% CI] | unnecessary (primary timely) | rescues (primary missed, copy timely) | useless (both missed) | rescues per copy |
|---|---|---|---|---|---|---|---|---|---|---|
| mf24 base | 30960 | 0.281 | 0.041 | all copies | 1284 | 0.865 [0.845, 0.883] | 173 (0.13) | 1085 | 26 | 0.845 |
| mf24 base | 30960 | 0.281 | 0.041 | LT trigger | 1284 | 0.865 [0.845, 0.883] | 173 (0.13) | 1085 | 26 | 0.845 |
| mf24 zone8 | 30960 | 0.482 | 0.041 | all copies | 1281 | 0.859 [0.839, 0.877] | 180 (0.14) | 868 | 233 | 0.678 |
| mf24 zone8 | 30960 | 0.482 | 0.041 | LT trigger | 1281 | 0.859 [0.839, 0.877] | 180 (0.14) | 868 | 233 | 0.678 |
| mf24 hm | 30960 | 0.286 | 0.050 | all copies | 1547 | 0.852 [0.833, 0.869] | 229 (0.15) | 1291 | 27 | 0.835 |
| mf24 hm | 30960 | 0.286 | 0.050 | LT trigger | 1547 | 0.852 [0.833, 0.869] | 229 (0.15) | 1291 | 27 | 0.835 |
| mf24 hl1 | 30960 | 0.208 | 0.030 | all copies | 932 | 0.797 [0.770, 0.822] | 189 (0.20) | 725 | 18 | 0.778 |
| mf24 hl1 | 30960 | 0.208 | 0.030 | LT trigger | 932 | 0.797 [0.770, 0.822] | 189 (0.20) | 725 | 18 | 0.778 |
| mf24 nohello | 30960 | 0.256 | 0.071 | all copies | 2202 | 0.926 [0.914, 0.936] | 163 (0.07) | 2003 | 36 | 0.910 |
| mf24 nohello | 30960 | 0.256 | 0.071 | LT trigger | 2202 | 0.926 [0.914, 0.936] | 163 (0.07) | 2003 | 36 | 0.910 |
| mf96 base | 123840 | 0.346 | 0.046 | all copies | 5740 | 0.903 [0.895, 0.910] | 559 (0.10) | 4991 | 190 | 0.870 |
| mf96 base | 123840 | 0.346 | 0.046 | LT trigger | 5740 | 0.903 [0.895, 0.910] | 559 (0.10) | 4991 | 190 | 0.870 |
| mf144 base | 185760 | 0.432 | 0.052 | all copies | 9606 | 0.920 [0.915, 0.926] | 764 (0.08) | 7982 | 860 | 0.831 |
| mf144 base | 185760 | 0.432 | 0.052 | LT trigger | 9606 | 0.920 [0.915, 0.926] | 764 (0.08) | 7982 | 860 | 0.831 |

| scenario | recall: share of ALL primary misses that got a copy [95% CI] | recall among misses that had a feasible backup | primary misses with NO feasible backup | primary misses rescued by the copy (share of all misses) |
|---|---|---|---|---|
| mf24 base | 0.128 [0.121, 0.135] | - (not logged for LT rows) | - | 0.125 |
| mf24 zone8 | 0.074 [0.070, 0.078] | - (not logged for LT rows) | - | 0.058 |
| mf24 hm | 0.149 [0.142, 0.156] | - (not logged for LT rows) | - | 0.146 |
| mf24 hl1 | 0.115 [0.108, 0.123] | - (not logged for LT rows) | - | 0.112 |
| mf24 nohello | 0.258 [0.248, 0.267] | - (not logged for LT rows) | - | 0.253 |
| mf96 base | 0.121 [0.118, 0.124] | - (not logged for LT rows) | - | 0.116 |
| mf144 base | 0.110 [0.108, 0.112] | - (not logged for LT rows) | - | 0.100 |

### 6.c matched random

| scenario | msgs | primary miss rate | copies/msg | trigger | copies | precision P(primary miss given copy) [95% CI] | unnecessary (primary timely) | rescues (primary missed, copy timely) | useless (both missed) | rescues per copy |
|---|---|---|---|---|---|---|---|---|---|---|
| mf24 base | 30960 | 0.260 | 0.105 | all copies | 3266 | 0.458 [0.441, 0.475] | 1770 (0.54) | 1453 | 43 | 0.445 |
| mf24 base | 30960 | 0.260 | 0.105 | LT trigger | 1087 | 0.793 [0.768, 0.816] | 225 (0.21) | 844 | 18 | 0.776 |
| mf24 base | 30960 | 0.260 | 0.105 | E1 extra | 2179 | 0.291 [0.272, 0.310] | 1545 (0.71) | 609 | 25 | 0.279 |
| mf24 zone8 | 30960 | 0.479 | 0.164 | all copies | 5088 | 0.561 [0.548, 0.575] | 2232 (0.44) | 2059 | 797 | 0.405 |
| mf24 zone8 | 30960 | 0.479 | 0.164 | LT trigger | 1321 | 0.889 [0.871, 0.905] | 147 (0.11) | 839 | 335 | 0.635 |
| mf24 zone8 | 30960 | 0.479 | 0.164 | E1 extra | 3767 | 0.447 [0.431, 0.462] | 2085 (0.55) | 1220 | 462 | 0.324 |
| mf24 hm | 30960 | 0.318 | 0.106 | all copies | 3274 | 0.562 [0.545, 0.579] | 1435 (0.44) | 1792 | 47 | 0.547 |
| mf24 hm | 30960 | 0.318 | 0.106 | LT trigger | 1611 | 0.858 [0.840, 0.874] | 229 (0.14) | 1346 | 36 | 0.836 |
| mf24 hm | 30960 | 0.318 | 0.106 | E1 extra | 1663 | 0.275 [0.254, 0.297] | 1206 (0.73) | 446 | 11 | 0.268 |
| mf24 hl1 | 30960 | 0.223 | 0.098 | all copies | 3034 | 0.410 [0.393, 0.428] | 1790 (0.59) | 1201 | 43 | 0.396 |
| mf24 hl1 | 30960 | 0.223 | 0.098 | LT trigger | 937 | 0.814 [0.788, 0.838] | 174 (0.19) | 741 | 22 | 0.791 |
| mf24 hl1 | 30960 | 0.223 | 0.098 | E1 extra | 2097 | 0.229 [0.212, 0.248] | 1616 (0.77) | 460 | 21 | 0.219 |
| mf24 nohello | 30960 | 0.225 | 0.134 | all copies | 4146 | 0.509 [0.494, 0.524] | 2036 (0.49) | 2070 | 40 | 0.499 |
| mf24 nohello | 30960 | 0.225 | 0.134 | LT trigger | 1976 | 0.903 [0.889, 0.915] | 192 (0.10) | 1759 | 25 | 0.890 |
| mf24 nohello | 30960 | 0.225 | 0.134 | E1 extra | 2170 | 0.150 [0.136, 0.166] | 1844 (0.85) | 311 | 15 | 0.143 |
| mf96 base | 123840 | 0.395 | 0.136 | all copies | 16865 | 0.564 [0.556, 0.571] | 7357 (0.44) | 8941 | 567 | 0.530 |
| mf96 base | 123840 | 0.395 | 0.136 | LT trigger | 6050 | 0.903 [0.896, 0.911] | 584 (0.10) | 5224 | 242 | 0.863 |
| mf96 base | 123840 | 0.395 | 0.136 | E1 extra | 10815 | 0.374 [0.365, 0.383] | 6773 (0.63) | 3717 | 325 | 0.344 |
| mf144 base | 185760 | 0.505 | 0.181 | all copies | 33658 | 0.647 [0.642, 0.652] | 11877 (0.35) | 17762 | 4019 | 0.528 |
| mf144 base | 185760 | 0.505 | 0.181 | LT trigger | 12692 | 0.953 [0.949, 0.956] | 599 (0.05) | 10001 | 2092 | 0.788 |
| mf144 base | 185760 | 0.505 | 0.181 | E1 extra | 20966 | 0.462 [0.455, 0.469] | 11278 (0.54) | 7761 | 1927 | 0.370 |

| scenario | recall: share of ALL primary misses that got a copy [95% CI] | recall among misses that had a feasible backup | primary misses with NO feasible backup | primary misses rescued by the copy (share of all misses) |
|---|---|---|---|---|
| mf24 base | 0.186 [0.177, 0.194] | 0.414 [0.398, 0.430] | 0.551 | 0.180 |
| mf24 zone8 | 0.193 [0.186, 0.199] | 0.427 [0.415, 0.439] | 0.549 | 0.139 |
| mf24 hm | 0.187 [0.179, 0.195] | 0.433 [0.418, 0.448] | 0.569 | 0.182 |
| mf24 hl1 | 0.180 [0.171, 0.189] | 0.418 [0.401, 0.436] | 0.570 | 0.174 |
| mf24 nohello | 0.303 [0.292, 0.314] | 0.639 [0.623, 0.656] | 0.526 | 0.297 |
| mf96 base | 0.194 [0.191, 0.198] | 0.417 [0.411, 0.424] | 0.535 | 0.183 |
| mf144 base | 0.232 [0.229, 0.235] | 0.468 [0.463, 0.472] | 0.504 | 0.189 |

### 6.d always_copy (reference: every message with a feasible backup is copied; its feasibility test does not include the A_M threshold, so its no-backup share is not identical to the E1/RND rows)

| scenario | msgs | primary miss rate | copies/msg | trigger | copies | precision P(primary miss given copy) [95% CI] | unnecessary (primary timely) | rescues (primary missed, copy timely) | useless (both missed) | rescues per copy |
|---|---|---|---|---|---|---|---|---|---|---|
| mf24 base | 30960 | 0.287 | 0.502 | all copies | 15543 | 0.264 [0.257, 0.271] | 11440 (0.74) | 3982 | 121 | 0.256 |
| mf24 base | 30960 | 0.287 | 0.502 | LT trigger | 15543 | 0.264 [0.257, 0.271] | 11440 (0.74) | 3982 | 121 | 0.256 |
| mf24 zone8 | 30960 | 0.532 | 0.496 | all copies | 15341 | 0.506 [0.498, 0.514] | 7573 (0.49) | 5408 | 2360 | 0.353 |
| mf24 zone8 | 30960 | 0.532 | 0.496 | LT trigger | 15341 | 0.506 [0.498, 0.514] | 7573 (0.49) | 5408 | 2360 | 0.353 |
| mf24 hm | 30960 | 0.321 | 0.442 | all copies | 13697 | 0.324 [0.316, 0.332] | 9263 (0.68) | 4305 | 129 | 0.314 |
| mf24 hm | 30960 | 0.321 | 0.442 | LT trigger | 13697 | 0.324 [0.316, 0.332] | 9263 (0.68) | 4305 | 129 | 0.314 |
| mf24 hl1 | 30960 | 0.246 | 0.502 | all copies | 15531 | 0.221 [0.215, 0.228] | 12092 (0.78) | 3328 | 111 | 0.214 |
| mf24 hl1 | 30960 | 0.246 | 0.502 | LT trigger | 15531 | 0.221 [0.215, 0.228] | 12092 (0.78) | 3328 | 111 | 0.214 |
| mf24 nohello | 30960 | 0.258 | 0.535 | all copies | 16553 | 0.256 [0.250, 0.263] | 12309 (0.74) | 4150 | 94 | 0.251 |
| mf24 nohello | 30960 | 0.258 | 0.535 | LT trigger | 16553 | 0.256 [0.250, 0.263] | 12309 (0.74) | 4150 | 94 | 0.251 |
| mf96 base | 123840 | 0.490 | 0.506 | all copies | 62720 | 0.472 [0.468, 0.476] | 33105 (0.53) | 23819 | 5796 | 0.380 |
| mf96 base | 123840 | 0.490 | 0.506 | LT trigger | 62720 | 0.472 [0.468, 0.476] | 33105 (0.53) | 23819 | 5796 | 0.380 |
| mf144 base | 185760 | 0.617 | 0.513 | all copies | 95227 | 0.619 [0.616, 0.622] | 36268 (0.38) | 33752 | 25207 | 0.354 |
| mf144 base | 185760 | 0.617 | 0.513 | LT trigger | 95227 | 0.619 [0.616, 0.622] | 36268 (0.38) | 33752 | 25207 | 0.354 |

| scenario | recall: share of ALL primary misses that got a copy [95% CI] | recall among misses that had a feasible backup | primary misses with NO feasible backup | primary misses rescued by the copy (share of all misses) |
|---|---|---|---|---|
| mf24 base | 0.462 [0.452, 0.473] | 1.000 [0.999, 1.000] | 0.538 | 0.449 |
| mf24 zone8 | 0.471 [0.464, 0.479] | 1.000 [1.000, 1.000] | 0.529 | 0.328 |
| mf24 hm | 0.446 [0.436, 0.455] | 1.000 [0.999, 1.000] | 0.554 | 0.433 |
| mf24 hl1 | 0.451 [0.440, 0.462] | 1.000 [0.999, 1.000] | 0.549 | 0.436 |
| mf24 nohello | 0.531 [0.520, 0.542] | 1.000 [0.999, 1.000] | 0.469 | 0.520 |
| mf96 base | 0.488 [0.484, 0.492] | 1.000 [1.000, 1.000] | 0.512 | 0.392 |
| mf144 base | 0.515 [0.512, 0.518] | 1.000 [1.000, 1.000] | 0.485 | 0.295 |

## 6e. Primary-path timely share and rescues (post-hoc diagnostic, NOT part of the pre-declared families)

Primary-path timely share = share of messages whose primary path alone delivered within 2 s, in that strategy's own run. The difference to primary_only measures the side effect of copies on the primary paths (extra load) plus run-to-run divergence. Rescue share = messages whose primary missed but whose copy was timely, per message sent. Extra-trigger rescue share counts only rescues by copies sent because of E1 (or the random trigger).

| scenario | strategy | primary-path timely | d vs primary_only [95% CI] | rescues per message (all copies) | rescues per message (extra trigger only) |
|---|---|---|---|---|---|
| mf24 base | primary_only | 0.7348 | +0.0000 [+0.0000, +0.0000] | 0.0000 | 0.0000 |
| mf24 base | lifetime_rule | 0.7187 | -0.0161 [-0.0402, +0.0086] | 0.0350 | 0.0000 |
| mf24 base | lt23:E1@0.5 | 0.7328 | -0.0020 [-0.0357, +0.0301] | 0.0764 | 0.0465 |
| mf24 base | RND | 0.7400 | +0.0052 [-0.0261, +0.0349] | 0.0469 | 0.0197 |
| mf24 base | always_copy | 0.7133 | -0.0214 [-0.0562, +0.0146] | 0.1286 | 0.0000 |
| mf24 zone8 | primary_only | 0.5224 | +0.0000 [+0.0000, +0.0000] | 0.0000 | 0.0000 |
| mf24 zone8 | lifetime_rule | 0.5179 | -0.0045 [-0.0296, +0.0186] | 0.0280 | 0.0000 |
| mf24 zone8 | lt23:E1@0.5 | 0.5092 | -0.0132 [-0.0394, +0.0109] | 0.0974 | 0.0682 |
| mf24 zone8 | RND | 0.5209 | -0.0015 [-0.0230, +0.0195] | 0.0665 | 0.0394 |
| mf24 zone8 | always_copy | 0.4676 | -0.0548 [-0.0825, -0.0288] | 0.1747 | 0.0000 |
| mf24 hm | primary_only | 0.6919 | +0.0000 [+0.0000, +0.0000] | 0.0000 | 0.0000 |
| mf24 hm | lifetime_rule | 0.7139 | +0.0219 [+0.0022, +0.0424] | 0.0417 | 0.0000 |
| mf24 hm | lt23:E1@0.5 | 0.6902 | -0.0017 [-0.0325, +0.0263] | 0.0744 | 0.0322 |
| mf24 hm | RND | 0.6820 | -0.0099 [-0.0420, +0.0180] | 0.0579 | 0.0144 |
| mf24 hm | always_copy | 0.6786 | -0.0133 [-0.0535, +0.0257] | 0.1391 | 0.0000 |
| mf24 hl1 | primary_only | 0.7939 | +0.0000 [+0.0000, +0.0000] | 0.0000 | 0.0000 |
| mf24 hl1 | lifetime_rule | 0.7915 | -0.0024 [-0.0274, +0.0207] | 0.0234 | 0.0000 |
| mf24 hl1 | lt23:E1@0.5 | 0.7817 | -0.0121 [-0.0368, +0.0113] | 0.0543 | 0.0305 |
| mf24 hl1 | RND | 0.7767 | -0.0172 [-0.0476, +0.0105] | 0.0388 | 0.0149 |
| mf24 hl1 | always_copy | 0.7536 | -0.0402 [-0.0720, -0.0102] | 0.1075 | 0.0000 |
| mf24 nohello | primary_only | 0.7491 | +0.0000 [+0.0000, +0.0000] | 0.0000 | 0.0000 |
| mf24 nohello | lifetime_rule | 0.7443 | -0.0047 [-0.0395, +0.0294] | 0.0647 | 0.0000 |
| mf24 nohello | lt23:E1@0.5 | 0.7621 | +0.0130 [-0.0300, +0.0532] | 0.0806 | 0.0310 |
| mf24 nohello | RND | 0.7752 | +0.0261 [-0.0123, +0.0649] | 0.0669 | 0.0100 |
| mf24 nohello | always_copy | 0.7420 | -0.0071 [-0.0501, +0.0337] | 0.1340 | 0.0000 |
| mf96 base | primary_only | 0.6672 | +0.0000 [+0.0000, +0.0000] | 0.0000 | 0.0000 |
| mf96 base | lifetime_rule | 0.6535 | -0.0137 [-0.0334, +0.0062] | 0.0403 | 0.0000 |
| mf96 base | lt23:E1@0.5 | 0.6269 | -0.0403 [-0.0691, -0.0124] | 0.1023 | 0.0630 |
| mf96 base | RND | 0.6045 | -0.0627 [-0.0910, -0.0365] | 0.0722 | 0.0300 |
| mf96 base | always_copy | 0.5098 | -0.1574 [-0.1907, -0.1216] | 0.1923 | 0.0000 |
| mf144 base | primary_only | 0.5588 | +0.0000 [+0.0000, +0.0000] | 0.0000 | 0.0000 |
| mf144 base | lifetime_rule | 0.5681 | +0.0094 [-0.0118, +0.0330] | 0.0430 | 0.0000 |
| mf144 base | lt23:E1@0.5 | 0.5114 | -0.0473 [-0.0703, -0.0235] | 0.1199 | 0.0682 |
| mf144 base | RND | 0.4946 | -0.0641 [-0.0894, -0.0399] | 0.0956 | 0.0418 |
| mf144 base | always_copy | 0.3835 | -0.1753 [-0.2097, -0.1421] | 0.1817 | 0.0000 |

| scenario | extra-trigger rescues per message: LT+E1 | random | difference (E1 - random) [95% CI, paired over seeds] | p (perm) |
|---|---|---|---|---|
| mf24 base | 0.0465 | 0.0197 | +0.0268 [+0.0165, +0.0389] | 0.0000 |
| mf24 zone8 | 0.0682 | 0.0394 | +0.0288 [+0.0223, +0.0353] | 0.0000 |
| mf24 hm | 0.0322 | 0.0144 | +0.0178 [+0.0138, +0.0219] | 0.0000 |
| mf24 hl1 | 0.0305 | 0.0149 | +0.0157 [+0.0101, +0.0218] | 0.0000 |
| mf24 nohello | 0.0310 | 0.0100 | +0.0210 [+0.0140, +0.0300] | 0.0000 |
| mf96 base | 0.0630 | 0.0300 | +0.0330 [+0.0260, +0.0406] | 0.0000 |
| mf144 base | 0.0682 | 0.0418 | +0.0264 [+0.0216, +0.0313] | 0.0000 |

## 6f. E1 as a classifier on the eligible messages (feasible backup, not flagged by LT), LT+E1 runs, pooled

Positive = the primary path missed the 2-s deadline in the same run. Trigger = E1 P(miss) >= 0.5 (unchanged).

| scenario | eligible msgs | primary-miss rate among eligible | AUC of E1 P(miss) | triggers | precision [95% CI] | recall among eligible misses [95% CI] | false-positive rate |
|---|---|---|---|---|---|---|---|
| mf24 base | 14405 | 0.201 | 0.867 | 2277 | 0.653 [0.633, 0.672] | 0.514 [0.496, 0.532] | 0.069 |
| mf24 zone8 | 13642 | 0.412 | 0.866 | 3827 | 0.814 [0.802, 0.826] | 0.554 [0.541, 0.567] | 0.089 |
| mf24 hm | 11940 | 0.225 | 0.827 | 1652 | 0.633 [0.609, 0.655] | 0.388 [0.370, 0.407] | 0.066 |
| mf24 hl1 | 14436 | 0.150 | 0.839 | 2124 | 0.468 [0.447, 0.490] | 0.459 [0.438, 0.480] | 0.092 |
| mf24 nohello | 14276 | 0.139 | 0.834 | 2286 | 0.435 [0.415, 0.456] | 0.503 [0.481, 0.525] | 0.105 |
| mf96 base | 56723 | 0.298 | 0.875 | 11279 | 0.776 [0.768, 0.784] | 0.518 [0.510, 0.525] | 0.063 |
| mf144 base | 80578 | 0.402 | 0.887 | 20776 | 0.868 [0.863, 0.872] | 0.557 [0.552, 0.563] | 0.057 |

### Power note: spread of the per-seed contrasts (standard deviation over 20 seeds) and the effect that 20 seeds can resolve

| scenario | SD of per-seed d (LT+E1 - LT) | SD of per-seed d (LT+E1 - random) | half-width of a 95% CI (approx., 1.96 SD/sqrt(n)) for LT+E1 - random |
|---|---|---|---|
| mf24 base | 0.0669 | 0.0748 | 0.0223 |
| mf24 zone8 | 0.0812 | 0.0617 | 0.0184 |
| mf24 hm | 0.0766 | 0.0739 | 0.0221 |
| mf24 hl1 | 0.0608 | 0.0645 | 0.0193 |
| mf24 nohello | 0.1083 | 0.0796 | 0.0238 |
| mf96 base | 0.0743 | 0.0624 | 0.0186 |
| mf144 base | 0.0488 | 0.0512 | 0.0153 |

## 7. Failure causes of the primary path (classifier of docs/17: `ns3env/causes.py`; from the raw trace logs)

For LT+E1 runs: of the messages whose primary path failed with a given cause, how many received a copy (`copied`), how many were rescued, and how many had no feasible backup at all. Primary_only rows give the cause mix without any copies.

| scenario | run | cause | share of all messages | (LT+E1 only) copied / cause | rescued / cause | no feasible backup / cause |
|---|---|---|---|---|---|---|
| mf24 base | primary_only | late_wait | 0.0091 | - | - | - |
| mf24 base | primary_only | late_net | 0.0003 | - | - | - |
| mf24 base | primary_only | lost_noroute | 0.0570 | - | - | - |
| mf24 base | primary_only | lost_mobility | 0.1288 | - | - | - |
| mf24 base | primary_only | lost_interference | 0.0005 | - | - | - |
| mf24 base | primary_only | lost_congestion | 0.0000 | - | - | - |
| mf24 base | primary_only | lost_routing | 0.0695 | - | - | - |
| mf24 base | LT+E1 | late_wait | 0.0098 | 0.09 | 0.08 | 0.86 |
| mf24 base | LT+E1 | late_net | 0.0002 | 0.00 | 0.00 | 0.40 |
| mf24 base | LT+E1 | lost_noroute | 0.0563 | 0.37 | 0.36 | 0.46 |
| mf24 base | LT+E1 | lost_mobility | 0.1429 | 0.34 | 0.33 | 0.50 |
| mf24 base | LT+E1 | lost_interference | 0.0009 | 0.18 | 0.18 | 0.57 |
| mf24 base | LT+E1 | lost_congestion | 0.0002 | 0.40 | 0.20 | 0.60 |
| mf24 base | LT+E1 | lost_routing | 0.0571 | 0.14 | 0.13 | 0.66 |
| mf24 zone8 | primary_only | late_wait | 0.0137 | - | - | - |
| mf24 zone8 | primary_only | late_net | 0.0010 | - | - | - |
| mf24 zone8 | primary_only | lost_noroute | 0.1097 | - | - | - |
| mf24 zone8 | primary_only | lost_mobility | 0.1580 | - | - | - |
| mf24 zone8 | primary_only | lost_interference | 0.0410 | - | - | - |
| mf24 zone8 | primary_only | lost_congestion | 0.0161 | - | - | - |
| mf24 zone8 | primary_only | lost_routing | 0.1382 | - | - | - |
| mf24 zone8 | LT+E1 | late_wait | 0.0156 | 0.22 | 0.13 | 0.68 |
| mf24 zone8 | LT+E1 | late_net | 0.0005 | 0.00 | 0.00 | 0.80 |
| mf24 zone8 | LT+E1 | lost_noroute | 0.1053 | 0.32 | 0.23 | 0.47 |
| mf24 zone8 | LT+E1 | lost_mobility | 0.1592 | 0.33 | 0.25 | 0.56 |
| mf24 zone8 | LT+E1 | lost_interference | 0.0393 | 0.17 | 0.09 | 0.53 |
| mf24 zone8 | LT+E1 | lost_congestion | 0.0219 | 0.42 | 0.19 | 0.41 |
| mf24 zone8 | LT+E1 | lost_routing | 0.1489 | 0.23 | 0.15 | 0.61 |
| mf24 hm | primary_only | late_wait | 0.0072 | - | - | - |
| mf24 hm | primary_only | late_net | 0.0001 | - | - | - |
| mf24 hm | primary_only | lost_noroute | 0.0687 | - | - | - |
| mf24 hm | primary_only | lost_mobility | 0.1757 | - | - | - |
| mf24 hm | primary_only | lost_interference | 0.0005 | - | - | - |
| mf24 hm | primary_only | lost_congestion | 0.0006 | - | - | - |
| mf24 hm | primary_only | lost_routing | 0.0553 | - | - | - |
| mf24 hm | LT+E1 | late_wait | 0.0097 | 0.01 | 0.01 | 0.94 |
| mf24 hm | LT+E1 | late_net | 0.0002 | 0.20 | 0.20 | 0.80 |
| mf24 hm | LT+E1 | lost_noroute | 0.0628 | 0.36 | 0.35 | 0.42 |
| mf24 hm | LT+E1 | lost_mobility | 0.1751 | 0.27 | 0.26 | 0.57 |
| mf24 hm | LT+E1 | lost_interference | 0.0013 | 0.03 | 0.03 | 0.74 |
| mf24 hm | LT+E1 | lost_congestion | 0.0016 | 0.29 | 0.27 | 0.71 |
| mf24 hm | LT+E1 | lost_routing | 0.0593 | 0.12 | 0.12 | 0.70 |
| mf24 hl1 | primary_only | late_wait | 0.0113 | - | - | - |
| mf24 hl1 | primary_only | late_net | 0.0002 | - | - | - |
| mf24 hl1 | primary_only | lost_noroute | 0.0377 | - | - | - |
| mf24 hl1 | primary_only | lost_mobility | 0.0951 | - | - | - |
| mf24 hl1 | primary_only | lost_interference | 0.0011 | - | - | - |
| mf24 hl1 | primary_only | lost_congestion | 0.0001 | - | - | - |
| mf24 hl1 | primary_only | lost_routing | 0.0607 | - | - | - |
| mf24 hl1 | LT+E1 | late_wait | 0.0109 | 0.08 | 0.07 | 0.87 |
| mf24 hl1 | LT+E1 | late_net | 0.0001 | 0.50 | 0.50 | 0.50 |
| mf24 hl1 | LT+E1 | lost_noroute | 0.0394 | 0.30 | 0.28 | 0.52 |
| mf24 hl1 | LT+E1 | lost_mobility | 0.1075 | 0.33 | 0.32 | 0.46 |
| mf24 hl1 | LT+E1 | lost_interference | 0.0011 | 0.14 | 0.14 | 0.66 |
| mf24 hl1 | LT+E1 | lost_congestion | 0.0004 | 0.00 | 0.00 | 0.91 |
| mf24 hl1 | LT+E1 | lost_routing | 0.0589 | 0.13 | 0.12 | 0.72 |
| mf24 nohello | primary_only | late_wait | 0.0096 | - | - | - |
| mf24 nohello | primary_only | late_net | 0.0001 | - | - | - |
| mf24 nohello | primary_only | lost_noroute | 0.0393 | - | - | - |
| mf24 nohello | primary_only | lost_mobility | 0.1395 | - | - | - |
| mf24 nohello | primary_only | lost_interference | 0.0016 | - | - | - |
| mf24 nohello | primary_only | lost_congestion | 0.0010 | - | - | - |
| mf24 nohello | primary_only | lost_routing | 0.0598 | - | - | - |
| mf24 nohello | LT+E1 | late_wait | 0.0078 | 0.08 | 0.08 | 0.87 |
| mf24 nohello | LT+E1 | late_net | 0.0002 | 0.43 | 0.29 | 0.43 |
| mf24 nohello | LT+E1 | lost_noroute | 0.0314 | 0.29 | 0.27 | 0.50 |
| mf24 nohello | LT+E1 | lost_mobility | 0.1170 | 0.52 | 0.51 | 0.34 |
| mf24 nohello | LT+E1 | lost_interference | 0.0017 | 0.13 | 0.11 | 0.70 |
| mf24 nohello | LT+E1 | lost_congestion | 0.0007 | 0.09 | 0.05 | 0.86 |
| mf24 nohello | LT+E1 | lost_routing | 0.0791 | 0.16 | 0.15 | 0.74 |
| mf96 base | primary_only | late_wait | 0.0081 | - | - | - |
| mf96 base | primary_only | late_net | 0.0001 | - | - | - |
| mf96 base | primary_only | lost_noroute | 0.0856 | - | - | - |
| mf96 base | primary_only | lost_mobility | 0.1269 | - | - | - |
| mf96 base | primary_only | lost_interference | 0.0059 | - | - | - |
| mf96 base | primary_only | lost_congestion | 0.0058 | - | - | - |
| mf96 base | primary_only | lost_routing | 0.1005 | - | - | - |
| mf96 base | LT+E1 | late_wait | 0.0087 | 0.12 | 0.11 | 0.79 |
| mf96 base | LT+E1 | late_net | 0.0001 | 0.09 | 0.00 | 0.55 |
| mf96 base | LT+E1 | lost_noroute | 0.1026 | 0.37 | 0.34 | 0.44 |
| mf96 base | LT+E1 | lost_mobility | 0.1490 | 0.30 | 0.29 | 0.52 |
| mf96 base | LT+E1 | lost_interference | 0.0076 | 0.22 | 0.17 | 0.49 |
| mf96 base | LT+E1 | lost_congestion | 0.0112 | 0.43 | 0.26 | 0.50 |
| mf96 base | LT+E1 | lost_routing | 0.0939 | 0.24 | 0.21 | 0.58 |
| mf144 base | primary_only | late_wait | 0.0052 | - | - | - |
| mf144 base | primary_only | late_net | 0.0001 | - | - | - |
| mf144 base | primary_only | lost_noroute | 0.1138 | - | - | - |
| mf144 base | primary_only | lost_mobility | 0.1714 | - | - | - |
| mf144 base | primary_only | lost_interference | 0.0106 | - | - | - |
| mf144 base | primary_only | lost_congestion | 0.0135 | - | - | - |
| mf144 base | primary_only | lost_routing | 0.1267 | - | - | - |
| mf144 base | LT+E1 | late_wait | 0.0080 | 0.10 | 0.06 | 0.82 |
| mf144 base | LT+E1 | late_net | 0.0002 | 0.25 | 0.21 | 0.54 |
| mf144 base | LT+E1 | lost_noroute | 0.1278 | 0.39 | 0.33 | 0.41 |
| mf144 base | LT+E1 | lost_mobility | 0.1341 | 0.32 | 0.26 | 0.51 |
| mf144 base | LT+E1 | lost_interference | 0.0134 | 0.15 | 0.10 | 0.52 |
| mf144 base | LT+E1 | lost_congestion | 0.0520 | 0.60 | 0.30 | 0.33 |
| mf144 base | LT+E1 | lost_routing | 0.1531 | 0.24 | 0.17 | 0.63 |

## 8. What explains where LT+E1 helps? Spearman correlation over scenario x seed cells

| benefit | explanatory variable | n | Spearman rho | p |
|---|---|---|---|---|
| gain_rnd | pmiss | 301 | -0.086 | 0.1381 |
| gain_rnd | prec | 301 | -0.047 | 0.4204 |
| gain_rnd | nobackup | 301 | +0.039 | 0.4971 |
| gain_rnd | copies | 301 | +0.040 | 0.4856 |
| gain_lt | pmiss | 301 | +0.110 | 0.05567 |
| gain_lt | prec | 301 | +0.131 | 0.0226 |
| gain_lt | nobackup | 301 | +0.037 | 0.5208 |
| gain_lt | copies | 301 | +0.163 | 0.004579 |
| gain_po | pmiss | 301 | +0.128 | 0.02608 |
| gain_po | prec | 301 | +0.064 | 0.2664 |
| gain_po | nobackup | 301 | -0.048 | 0.4112 |
| gain_po | copies | 301 | +0.278 | 9.873e-07 |
