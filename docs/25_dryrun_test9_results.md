# docs/25 VAL10 final validation of LT+E1 (fixed N, seven scenarios, fresh seeds)

Design pre-declared in `docs/25_design_predeclared.md` (frozen before any run; hashes in `docs/25_freeze_manifest.json`). Seeds 5301-5343 (fresh, N fixed by power analysis). LT+E1 = frozen LT + frozen E1 (tau 0.5), unchanged. RND = random extra copy with probability set per seed and scenario from the realised LT+E1 extra-copy rate of that seed.

Seeds per cell (min/max over strategies): mf24 base: [20]; mf24 zone8: [20]; mf24 hm: [20]; mf24 hl1: [20]; mf24 nohello: [20]; mf96 base: [20]; mf144 base: [20]

## 1. Means over seeds

| scenario | strategy | timely share (2 s) | copies per message | extra-trigger copies per message | copy airtime (s/run) | total airtime (s/run) |
|---|---|---|---|---|---|---|
| mf24 base | primary_only | 0.7710 | 0.0000 | 0.0000 | 0.00 | 8.5 |
| mf24 base | lifetime_rule | 0.8038 | 0.0456 | 0.0000 | 0.26 | 8.9 |
| mf24 base | lt23:E1@0.5 | 0.8244 | 0.0990 | 0.0504 | 0.70 | 9.5 |
| mf24 base | RND | 0.8173 | 0.1012 | 0.0567 | 0.56 | 9.2 |
| mf24 base | always_copy | 0.8784 | 0.5308 | 0.0000 | 2.87 | 12.0 |
| mf24 base | no_shared_relays | 0.8192 | 0.0469 | 0.0000 | 0.26 | 8.9 |
| mf24 base | spatial_sep | 0.8026 | 0.0392 | 0.0000 | 0.25 | 8.9 |
| mf24 base | better_single | 0.8176 | 0.0000 | 0.0000 | 0.45 | 8.7 |
| mf24 zone8 | primary_only | 0.5729 | 0.0000 | 0.0000 | 0.00 | 10.7 |
| mf24 zone8 | lifetime_rule | 0.6058 | 0.0474 | 0.0000 | 0.38 | 11.2 |
| mf24 zone8 | lt23:E1@0.5 | 0.6439 | 0.1456 | 0.1009 | 1.32 | 12.0 |
| mf24 zone8 | RND | 0.6217 | 0.1489 | 0.1050 | 1.12 | 11.9 |
| mf24 zone8 | always_copy | 0.6639 | 0.5285 | 0.0000 | 3.79 | 14.3 |
| mf24 zone8 | no_shared_relays | 0.5804 | 0.0486 | 0.0000 | 0.40 | 10.9 |
| mf24 zone8 | spatial_sep | 0.5944 | 0.0444 | 0.0000 | 0.42 | 11.1 |
| mf24 zone8 | better_single | 0.6013 | 0.0000 | 0.0000 | 0.59 | 10.9 |
| mf24 hm | primary_only | 0.6861 | 0.0000 | 0.0000 | 0.00 | 8.7 |
| mf24 hm | lifetime_rule | 0.7292 | 0.0378 | 0.0000 | 0.19 | 9.3 |
| mf24 hm | lt23:E1@0.5 | 0.7660 | 0.0840 | 0.0458 | 0.57 | 9.6 |
| mf24 hm | RND | 0.7373 | 0.0876 | 0.0465 | 0.46 | 9.4 |
| mf24 hm | always_copy | 0.7984 | 0.4565 | 0.0000 | 2.39 | 11.9 |
| mf24 hm | no_shared_relays | 0.7283 | 0.0498 | 0.0000 | 0.28 | 9.1 |
| mf24 hm | spatial_sep | 0.7228 | 0.0512 | 0.0000 | 0.34 | 9.0 |
| mf24 hm | better_single | 0.7624 | 0.0000 | 0.0000 | 0.48 | 9.4 |
| mf24 hl1 | primary_only | 0.8281 | 0.0000 | 0.0000 | 0.00 | 9.5 |
| mf24 hl1 | lifetime_rule | 0.8701 | 0.0241 | 0.0000 | 0.13 | 9.6 |
| mf24 hl1 | lt23:E1@0.5 | 0.8615 | 0.0851 | 0.0571 | 0.65 | 10.2 |
| mf24 hl1 | RND | 0.8616 | 0.0862 | 0.0601 | 0.50 | 10.1 |
| mf24 hl1 | always_copy | 0.8963 | 0.5313 | 0.0000 | 2.95 | 13.6 |
| mf24 hl1 | no_shared_relays | 0.8601 | 0.0272 | 0.0000 | 0.16 | 9.9 |
| mf24 hl1 | spatial_sep | 0.8656 | 0.0257 | 0.0000 | 0.18 | 9.7 |
| mf24 hl1 | better_single | 0.8684 | 0.0000 | 0.0000 | 0.20 | 9.5 |
| mf24 nohello | primary_only | 0.7803 | 0.0000 | 0.0000 | 0.00 | 9.7 |
| mf24 nohello | lifetime_rule | 0.8422 | 0.0660 | 0.0000 | 0.36 | 10.1 |
| mf24 nohello | lt23:E1@0.5 | 0.8615 | 0.1217 | 0.0615 | 0.84 | 10.7 |
| mf24 nohello | RND | 0.8498 | 0.1385 | 0.0652 | 0.75 | 10.4 |
| mf24 nohello | always_copy | 0.8765 | 0.5662 | 0.0000 | 3.01 | 13.0 |
| mf24 nohello | no_shared_relays | 0.8192 | 0.0629 | 0.0000 | 0.32 | 10.0 |
| mf24 nohello | spatial_sep | 0.8372 | 0.0852 | 0.0000 | 0.57 | 10.4 |
| mf24 nohello | better_single | 0.8238 | 0.0000 | 0.0000 | 0.44 | 9.1 |
| mf96 base | primary_only | 0.6985 | 0.0000 | 0.0000 | 0.00 | 22.0 |
| mf96 base | lifetime_rule | 0.7258 | 0.0416 | 0.0000 | 1.18 | 24.3 |
| mf96 base | lt23:E1@0.5 | 0.7553 | 0.1119 | 0.0789 | 4.01 | 26.9 |
| mf96 base | RND | 0.7009 | 0.1225 | 0.0801 | 3.32 | 25.7 |
| mf96 base | always_copy | 0.7177 | 0.5210 | 0.0000 | 14.87 | 36.8 |
| mf96 base | no_shared_relays | 0.7099 | 0.0399 | 0.0000 | 1.03 | 22.9 |
| mf96 base | spatial_sep | 0.7010 | 0.0440 | 0.0000 | 1.44 | 23.4 |
| mf96 base | better_single | 0.7126 | 0.0000 | 0.0000 | 1.60 | 22.6 |
| mf144 base | primary_only | 0.5979 | 0.0000 | 0.0000 | 0.00 | 30.5 |
| mf144 base | lifetime_rule | 0.6317 | 0.0522 | 0.0000 | 2.22 | 33.4 |
| mf144 base | lt23:E1@0.5 | 0.6476 | 0.1515 | 0.1005 | 7.70 | 36.4 |
| mf144 base | RND | 0.6145 | 0.1736 | 0.1054 | 7.87 | 37.7 |
| mf144 base | always_copy | 0.5757 | 0.5254 | 0.0000 | 20.98 | 46.1 |
| mf144 base | no_shared_relays | 0.6302 | 0.0517 | 0.0000 | 2.50 | 32.0 |
| mf144 base | spatial_sep | 0.6186 | 0.0493 | 0.0000 | 2.61 | 32.2 |
| mf144 base | better_single | 0.6450 | 0.0000 | 0.0000 | 3.12 | 31.7 |

### Realised copy budget: LT+E1 versus RND (per scenario, mean over seeds)

| scenario | LT+E1 copies/msg | RND copies/msg | difference (RND - E1) | seeds with |difference| > 0.01 |
|---|---|---|---|---|
| mf24 base | 0.0990 | 0.1012 | +0.0023 | 9/20 |
| mf24 zone8 | 0.1456 | 0.1489 | +0.0033 | 12/20 |
| mf24 hm | 0.0840 | 0.0876 | +0.0036 | 9/20 |
| mf24 hl1 | 0.0851 | 0.0862 | +0.0010 | 8/20 |
| mf24 nohello | 0.1217 | 0.1385 | +0.0168 | 15/20 |
| mf96 base | 0.1119 | 0.1225 | +0.0106 | 16/20 |
| mf144 base | 0.1515 | 0.1736 | +0.0222 | 17/20 |

## 1. CONFIRMATORY family (Holm over 3): pooled over all seven scenarios, including hl1

| contrast (mean over the 7 scenarios of the per-seed difference) | seeds | d timely share | 95% CI | SD of per-seed d | p (perm) | p Holm | verdict |
|---|---|---|---|---|---|---|---|
| LT+E1 - matched random | 20 | +0.0224 | [+0.0127, +0.0327] | 0.0235 | 0.0003 | 0.0010 | SUPPORTED (better) |
| LT+E1 - better_single | 20 | +0.0184 | [+0.0048, +0.0326] | 0.0330 | 0.0224 | 0.0224 | SUPPORTED (better) |
| LT+E1 - LT | 20 | +0.0217 | [+0.0100, +0.0341] | 0.0286 | 0.0021 | 0.0043 | SUPPORTED (better) |

## 1b. SECONDARY pooled family (Holm over 4)

| contrast (mean over the 7 scenarios of the per-seed difference) | seeds | d timely share | 95% CI | SD of per-seed d | p (perm) | p Holm | verdict |
|---|---|---|---|---|---|---|---|
| LT+E1 - primary_only | 20 | +0.0608 | [+0.0435, +0.0789] | 0.0418 | 0.0000 | 0.0002 | SUPPORTED (better) |
| LT+E1 - always_copy | 20 | -0.0067 | [-0.0220, +0.0079] | 0.0350 | 0.4117 | 0.4117 | not supported / inconclusive |
| LT+E1 - no_shared_relays | 20 | +0.0304 | [+0.0201, +0.0418] | 0.0252 | 0.0000 | 0.0002 | SUPPORTED (better) |
| LT+E1 - spatial_sep | 20 | +0.0311 | [+0.0226, +0.0403] | 0.0206 | 0.0000 | 0.0002 | SUPPORTED (better) |

### Sign consistency across the seven scenarios (per-scenario mean difference > 0)

| contrast | scenarios with d > 0 (of 7) | scenarios (d in points) |
|---|---|---|
| LT+E1 - random | 6 | mf24-base +0.7; mf24-zone8 +2.2; mf24-hm +2.9; mf24-hl1 -0.0; mf24-nohello +1.2; mf96-base +5.4; mf144-base +3.3 |
| LT+E1 - BS | 6 | mf24-base +0.7; mf24-zone8 +4.3; mf24-hm +0.4; mf24-hl1 -0.7; mf24-nohello +3.8; mf96-base +4.3; mf144-base +0.3 |
| LT+E1 - LT | 6 | mf24-base +2.1; mf24-zone8 +3.8; mf24-hm +3.7; mf24-hl1 -0.9; mf24-nohello +1.9; mf96-base +3.0; mf144-base +1.6 |

## 1c. Replication overhead (pooled over the seven scenarios; per-seed mean over scenarios)

| strategy | timely share | copies per message | copy airtime (s/run) | total airtime (s/run) |
|---|---|---|---|---|
| primary_only | 0.7050 | 0.0000 | 0.00 | 14.2 |
| lifetime_rule | 0.7441 | 0.0450 | 0.67 | 15.2 |
| lt23:E1@0.5 | 0.7657 | 0.1141 | 2.26 | 16.5 |
| RND | 0.7433 | 0.1226 | 2.08 | 16.4 |
| always_copy | 0.7724 | 0.5228 | 7.26 | 21.1 |
| no_shared_relays | 0.7353 | 0.0467 | 0.71 | 14.8 |
| spatial_sep | 0.7346 | 0.0484 | 0.83 | 15.0 |
| better_single | 0.7473 | 0.0000 | 0.98 | 14.5 |

| contrast | d copies/msg [95% CI] | d copy airtime s/run [95% CI] | d total airtime s/run [95% CI] | timely gain per +0.01 copies/msg |
|---|---|---|---|---|
| LT+E1 - random | -0.0085 [-0.0147, -0.0024] | +0.1719 [-0.0111, +0.3435] | +0.1262 [-0.1410, +0.3763] | -2.63 points |
| LT+E1 - LT | +0.0691 [+0.0508, +0.0873] | +1.5818 [+1.1410, +2.0087] | +1.2324 [+0.7581, +1.7415] | +0.31 points |
| LT+E1 - BS | +0.1141 [+0.0937, +0.1353] | +1.2754 [+0.8965, +1.6453] | +1.9289 [+1.4645, +2.4189] | +0.16 points |
| LT+E1 - AC | -0.4087 [-0.4433, -0.3754] | -5.0092 [-5.4433, -4.5978] | -4.6012 [-5.0963, -4.0936] | +0.02 points |

Budget-match criterion (pre-declared): pooled realised copies per message of random minus LT+E1 = +0.0085; criterion |difference| <= 0.015 -> MET.

## 2. PER-SCENARIO contrasts, all seven scenarios (exploratory; Holm over 21; powered only for large effects)

| scenario | contrast (A - B) | seeds | d timely share | 95% CI | p (perm) | p Holm | d copies/msg | verdict |
|---|---|---|---|---|---|---|---|---|
| mf24 base | LT+E1 - matched random | 20 | +0.0072 | [-0.0285, +0.0373] | 0.7026 | 1.0000 | -0.0023 | not supported / inconclusive |
| mf24 base | LT+E1 - better_single | 20 | +0.0068 | [-0.0116, +0.0249] | 0.4865 | 1.0000 | +0.0990 | not supported / inconclusive |
| mf24 base | LT+E1 - LT | 20 | +0.0206 | [-0.0104, +0.0533] | 0.2321 | 1.0000 | +0.0533 | not supported / inconclusive |
| mf24 zone8 | LT+E1 - matched random | 20 | +0.0222 | [-0.0008, +0.0432] | 0.0774 | 1.0000 | -0.0033 | not supported / inconclusive |
| mf24 zone8 | LT+E1 - better_single | 20 | +0.0426 | [+0.0124, +0.0703] | 0.0121 | 0.2299 | +0.1456 | not supported / inconclusive |
| mf24 zone8 | LT+E1 - LT | 20 | +0.0381 | [+0.0044, +0.0703] | 0.0407 | 0.6105 | +0.0982 | not supported / inconclusive |
| mf24 hm | LT+E1 - matched random | 20 | +0.0287 | [+0.0081, +0.0506] | 0.0162 | 0.2762 | -0.0036 | not supported / inconclusive |
| mf24 hm | LT+E1 - better_single | 20 | +0.0035 | [-0.0341, +0.0385] | 0.8533 | 1.0000 | +0.0840 | not supported / inconclusive |
| mf24 hm | LT+E1 - LT | 20 | +0.0368 | [+0.0112, +0.0638] | 0.0150 | 0.2700 | +0.0461 | not supported / inconclusive |
| mf24 hl1 | LT+E1 - matched random | 20 | -0.0001 | [-0.0259, +0.0255] | 1.0000 | 1.0000 | -0.0010 | not supported / inconclusive |
| mf24 hl1 | LT+E1 - better_single | 20 | -0.0069 | [-0.0253, +0.0101] | 0.4746 | 1.0000 | +0.0851 | not supported / inconclusive |
| mf24 hl1 | LT+E1 - LT | 20 | -0.0086 | [-0.0383, +0.0243] | 0.6095 | 1.0000 | +0.0610 | not supported / inconclusive |
| mf24 nohello | LT+E1 - matched random | 20 | +0.0117 | [-0.0165, +0.0392] | 0.4404 | 1.0000 | -0.0168 | not supported / inconclusive |
| mf24 nohello | LT+E1 - better_single | 20 | +0.0376 | [-0.0014, +0.0793] | 0.1030 | 1.0000 | +0.1217 | not supported / inconclusive |
| mf24 nohello | LT+E1 - LT | 20 | +0.0193 | [-0.0056, +0.0431] | 0.1581 | 1.0000 | +0.0556 | not supported / inconclusive |
| mf96 base | LT+E1 - matched random | 20 | +0.0544 | [+0.0291, +0.0832] | 0.0004 | 0.0094 | -0.0106 | SUPPORTED (better) |
| mf96 base | LT+E1 - better_single | 20 | +0.0427 | [+0.0168, +0.0701] | 0.0064 | 0.1290 | +0.1119 | not supported / inconclusive |
| mf96 base | LT+E1 - LT | 20 | +0.0295 | [+0.0040, +0.0569] | 0.0446 | 0.6251 | +0.0704 | not supported / inconclusive |
| mf144 base | LT+E1 - matched random | 20 | +0.0331 | [+0.0057, +0.0589] | 0.0324 | 0.5184 | -0.0222 | not supported / inconclusive |
| mf144 base | LT+E1 - better_single | 20 | +0.0026 | [-0.0297, +0.0344] | 0.8740 | 1.0000 | +0.1515 | not supported / inconclusive |
| mf144 base | LT+E1 - LT | 20 | +0.0159 | [-0.0044, +0.0359] | 0.1484 | 1.0000 | +0.0993 | not supported / inconclusive |

## 3. PER-SCENARIO reference contrasts (exploratory; Holm over 28)

| scenario | contrast (A - B) | seeds | d timely share | 95% CI | p (perm) | p Holm | d copies/msg | verdict |
|---|---|---|---|---|---|---|---|---|
| mf24 base | LT+E1 - PO | 20 | +0.0534 | [+0.0176, +0.0963] | 0.0059 | 0.1011 | +0.0990 | not supported / inconclusive |
| mf24 base | LT+E1 - AC | 20 | -0.0540 | [-0.0810, -0.0310] | 0.0001 | 0.0039 | -0.4318 | SIGNIFICANTLY WORSE |
| mf24 base | LT+E1 - NSR | 20 | +0.0053 | [-0.0283, +0.0433] | 0.7474 | 1.0000 | +0.0520 | not supported / inconclusive |
| mf24 base | LT+E1 - SS | 20 | +0.0218 | [-0.0106, +0.0582] | 0.2584 | 1.0000 | +0.0597 | not supported / inconclusive |
| mf24 zone8 | LT+E1 - PO | 20 | +0.0710 | [+0.0344, +0.1076] | 0.0016 | 0.0288 | +0.1456 | SUPPORTED (better) |
| mf24 zone8 | LT+E1 - AC | 20 | -0.0200 | [-0.0399, -0.0017] | 0.0577 | 0.5775 | -0.3830 | not supported / inconclusive |
| mf24 zone8 | LT+E1 - NSR | 20 | +0.0635 | [+0.0328, +0.0932] | 0.0013 | 0.0260 | +0.0969 | SUPPORTED (better) |
| mf24 zone8 | LT+E1 - SS | 20 | +0.0494 | [+0.0242, +0.0734] | 0.0013 | 0.0260 | +0.1012 | SUPPORTED (better) |
| mf24 hm | LT+E1 - PO | 20 | +0.0799 | [+0.0536, +0.1081] | 0.0000 | 0.0014 | +0.0840 | SUPPORTED (better) |
| mf24 hm | LT+E1 - AC | 20 | -0.0324 | [-0.0607, -0.0054] | 0.0405 | 0.4992 | -0.3726 | not supported / inconclusive |
| mf24 hm | LT+E1 - NSR | 20 | +0.0377 | [+0.0087, +0.0678] | 0.0213 | 0.3082 | +0.0342 | not supported / inconclusive |
| mf24 hm | LT+E1 - SS | 20 | +0.0432 | [+0.0208, +0.0704] | 0.0008 | 0.0178 | +0.0327 | SUPPORTED (better) |
| mf24 hl1 | LT+E1 - PO | 20 | +0.0335 | [-0.0006, +0.0719] | 0.0966 | 0.7728 | +0.0851 | not supported / inconclusive |
| mf24 hl1 | LT+E1 - AC | 20 | -0.0348 | [-0.0683, +0.0015] | 0.0737 | 0.6633 | -0.4462 | not supported / inconclusive |
| mf24 hl1 | LT+E1 - NSR | 20 | +0.0015 | [-0.0345, +0.0404] | 0.9421 | 1.0000 | +0.0580 | not supported / inconclusive |
| mf24 hl1 | LT+E1 - SS | 20 | -0.0040 | [-0.0351, +0.0302] | 0.8220 | 1.0000 | +0.0594 | not supported / inconclusive |
| mf24 nohello | LT+E1 - PO | 20 | +0.0811 | [+0.0537, +0.1078] | 0.0001 | 0.0027 | +0.1217 | SUPPORTED (better) |
| mf24 nohello | LT+E1 - AC | 20 | -0.0150 | [-0.0453, +0.0186] | 0.4001 | 1.0000 | -0.4445 | not supported / inconclusive |
| mf24 nohello | LT+E1 - NSR | 20 | +0.0423 | [+0.0108, +0.0729] | 0.0205 | 0.3082 | +0.0588 | not supported / inconclusive |
| mf24 nohello | LT+E1 - SS | 20 | +0.0242 | [-0.0014, +0.0533] | 0.1007 | 0.7728 | +0.0365 | not supported / inconclusive |
| mf96 base | LT+E1 - PO | 20 | +0.0568 | [+0.0327, +0.0815] | 0.0003 | 0.0075 | +0.1119 | SUPPORTED (better) |
| mf96 base | LT+E1 - AC | 20 | +0.0376 | [+0.0064, +0.0705] | 0.0384 | 0.4992 | -0.4091 | not supported / inconclusive |
| mf96 base | LT+E1 - NSR | 20 | +0.0454 | [+0.0150, +0.0785] | 0.0147 | 0.2360 | +0.0720 | not supported / inconclusive |
| mf96 base | LT+E1 - SS | 20 | +0.0543 | [+0.0297, +0.0809] | 0.0003 | 0.0084 | +0.0679 | SUPPORTED (better) |
| mf144 base | LT+E1 - PO | 20 | +0.0497 | [+0.0268, +0.0733] | 0.0004 | 0.0103 | +0.1515 | SUPPORTED (better) |
| mf144 base | LT+E1 - AC | 20 | +0.0718 | [+0.0403, +0.1023] | 0.0006 | 0.0132 | -0.3739 | SUPPORTED (better) |
| mf144 base | LT+E1 - NSR | 20 | +0.0173 | [-0.0049, +0.0397] | 0.1591 | 0.9546 | +0.0998 | not supported / inconclusive |
| mf144 base | LT+E1 - SS | 20 | +0.0289 | [+0.0028, +0.0537] | 0.0454 | 0.4994 | +0.1022 | not supported / inconclusive |

## 5. Scenario verification (pre-declared criteria; primary_only runs; relative to mf24 base)

| scenario | seeds | PO timely | RREQ/run | RERR/run | route true queue >= 3 share | link changes per pair-s (R=300 m) | criterion | result |
|---|---|---|---|---|---|---|---|---|
| mf24 base | 20 | 0.771 | 121 | 81 | 0.004 | 0.0450 | - | - |
| mf24 zone8 | 20 | 0.573 | 300 | 205 | 0.222 | 0.0450 | q>=3 share >= 10% | PASS (0.222) |
| mf24 hm | 20 | 0.686 | 217 | 132 | 0.008 | 0.0769 | link-change rate >= 1.25x base AND RERR >= 1.25x base | PASS (link-change x1.71, RERR x1.62) |
| mf24 hl1 | 20 | 0.828 | 245 | 189 | 0.009 | 0.0450 | RREQ >= 1.5x base AND RERR >= 1.5x base | PASS (RREQ x2.03, RERR x2.31) |
| mf24 nohello | 20 | 0.780 | 281 | 202 | 0.010 | 0.0450 | RREQ >= 1.5x base AND RERR >= 1.5x base | PASS (RREQ x2.33, RERR x2.48) |
| mf96 base | 20 | 0.698 | 245 | 258 | 0.053 | 0.0450 | q>=3 share >= 2x base AND PO timely < base | PASS (q ratio 11.93, d timely -0.073) |
| mf144 base | 20 | 0.598 | 352 | 518 | 0.164 | 0.0450 | q>=3 share >= 2x base AND PO timely < base | PASS (q ratio 37.09, d timely -0.173) |

## 6. Message-level detection and cost (all messages of all seeds pooled; from per-message logs)

Primary miss = the primary path alone did not deliver within 2 s (taken from the same run). "Feasible backup" = a backup that passes Deadline Feasibility, Per-Hop Survival and A_M >= theta_M (row field `copy` or `elig`). Rescue = primary missed and the extra copy arrived within 2 s.

### 6.a LT+E1

| scenario | msgs | primary miss rate | copies/msg | trigger | copies | precision P(primary miss given copy) [95% CI] | unnecessary (primary timely) | rescues (primary missed, copy timely) | useless (both missed) | rescues per copy |
|---|---|---|---|---|---|---|---|---|---|---|
| mf24 base | 14400 | 0.247 | 0.099 | all copies | 1425 | 0.740 [0.716, 0.762] | 371 (0.26) | 1026 | 28 | 0.720 |
| mf24 base | 14400 | 0.247 | 0.099 | LT trigger | 699 | 0.893 [0.868, 0.914] | 75 (0.11) | 613 | 11 | 0.877 |
| mf24 base | 14400 | 0.247 | 0.099 | E1 extra | 726 | 0.592 [0.556, 0.627] | 296 (0.41) | 413 | 17 | 0.569 |
| mf24 zone8 | 14400 | 0.443 | 0.146 | all copies | 2096 | 0.837 [0.821, 0.852] | 341 (0.16) | 1253 | 502 | 0.598 |
| mf24 zone8 | 14400 | 0.443 | 0.146 | LT trigger | 643 | 0.913 [0.889, 0.932] | 56 (0.09) | 447 | 140 | 0.695 |
| mf24 zone8 | 14400 | 0.443 | 0.146 | E1 extra | 1453 | 0.804 [0.783, 0.823] | 285 (0.20) | 806 | 362 | 0.555 |
| mf24 hm | 14400 | 0.295 | 0.084 | all copies | 1209 | 0.755 [0.730, 0.779] | 296 (0.24) | 879 | 34 | 0.727 |
| mf24 hm | 14400 | 0.295 | 0.084 | LT trigger | 549 | 0.871 [0.840, 0.896] | 71 (0.13) | 469 | 9 | 0.854 |
| mf24 hm | 14400 | 0.295 | 0.084 | E1 extra | 660 | 0.659 [0.622, 0.694] | 225 (0.34) | 410 | 25 | 0.621 |
| mf24 hl1 | 14400 | 0.189 | 0.085 | all copies | 1226 | 0.612 [0.584, 0.639] | 476 (0.39) | 723 | 27 | 0.590 |
| mf24 hl1 | 14400 | 0.189 | 0.085 | LT trigger | 404 | 0.814 [0.774, 0.849] | 75 (0.19) | 320 | 9 | 0.792 |
| mf24 hl1 | 14400 | 0.189 | 0.085 | E1 extra | 822 | 0.512 [0.478, 0.546] | 401 (0.49) | 403 | 18 | 0.490 |
| mf24 nohello | 14400 | 0.224 | 0.122 | all copies | 1752 | 0.719 [0.698, 0.740] | 492 (0.28) | 1224 | 36 | 0.699 |
| mf24 nohello | 14400 | 0.224 | 0.122 | LT trigger | 867 | 0.926 [0.907, 0.942] | 64 (0.07) | 784 | 19 | 0.904 |
| mf24 nohello | 14400 | 0.224 | 0.122 | E1 extra | 885 | 0.516 [0.483, 0.549] | 428 (0.48) | 440 | 17 | 0.497 |
| mf96 base | 57600 | 0.319 | 0.112 | all copies | 6447 | 0.756 [0.745, 0.766] | 1573 (0.24) | 4255 | 619 | 0.660 |
| mf96 base | 57600 | 0.319 | 0.112 | LT trigger | 1903 | 0.848 [0.831, 0.863] | 290 (0.15) | 1457 | 156 | 0.766 |
| mf96 base | 57600 | 0.319 | 0.112 | E1 extra | 4544 | 0.718 [0.704, 0.731] | 1283 (0.28) | 2798 | 463 | 0.616 |
| mf144 base | 86400 | 0.450 | 0.151 | all copies | 13088 | 0.889 [0.884, 0.895] | 1447 (0.11) | 8432 | 3209 | 0.644 |
| mf144 base | 86400 | 0.450 | 0.151 | LT trigger | 4406 | 0.921 [0.912, 0.928] | 349 (0.08) | 2993 | 1064 | 0.679 |
| mf144 base | 86400 | 0.450 | 0.151 | E1 extra | 8682 | 0.874 [0.866, 0.880] | 1098 (0.13) | 5439 | 2145 | 0.626 |

| scenario | recall: share of ALL primary misses that got a copy [95% CI] | recall among misses that had a feasible backup | primary misses with NO feasible backup | primary misses rescued by the copy (share of all misses) |
|---|---|---|---|---|
| mf24 base | 0.297 [0.282, 0.312] | 0.660 [0.636, 0.682] | 0.550 | 0.289 |
| mf24 zone8 | 0.275 [0.264, 0.286] | 0.597 [0.579, 0.614] | 0.539 | 0.196 |
| mf24 hm | 0.215 [0.203, 0.227] | 0.543 [0.519, 0.567] | 0.604 | 0.207 |
| mf24 hl1 | 0.276 [0.260, 0.293] | 0.592 [0.565, 0.619] | 0.534 | 0.266 |
| mf24 nohello | 0.391 [0.375, 0.408] | 0.721 [0.699, 0.741] | 0.457 | 0.380 |
| mf96 base | 0.266 [0.259, 0.272] | 0.575 [0.564, 0.585] | 0.538 | 0.232 |
| mf144 base | 0.299 [0.295, 0.304] | 0.633 [0.626, 0.640] | 0.527 | 0.217 |

### 6.b LT

| scenario | msgs | primary miss rate | copies/msg | trigger | copies | precision P(primary miss given copy) [95% CI] | unnecessary (primary timely) | rescues (primary missed, copy timely) | useless (both missed) | rescues per copy |
|---|---|---|---|---|---|---|---|---|---|---|
| mf24 base | 14400 | 0.236 | 0.046 | all copies | 657 | 0.884 [0.858, 0.907] | 76 (0.12) | 572 | 9 | 0.871 |
| mf24 base | 14400 | 0.236 | 0.046 | LT trigger | 657 | 0.884 [0.858, 0.907] | 76 (0.12) | 572 | 9 | 0.871 |
| mf24 zone8 | 14400 | 0.427 | 0.047 | all copies | 682 | 0.896 [0.871, 0.917] | 71 (0.10) | 479 | 132 | 0.702 |
| mf24 zone8 | 14400 | 0.427 | 0.047 | LT trigger | 682 | 0.896 [0.871, 0.917] | 71 (0.10) | 479 | 132 | 0.702 |
| mf24 hm | 14400 | 0.304 | 0.038 | all copies | 545 | 0.873 [0.843, 0.899] | 69 (0.13) | 471 | 5 | 0.864 |
| mf24 hm | 14400 | 0.304 | 0.038 | LT trigger | 545 | 0.873 [0.843, 0.899] | 69 (0.13) | 471 | 5 | 0.864 |
| mf24 hl1 | 14400 | 0.147 | 0.024 | all copies | 347 | 0.723 [0.674, 0.768] | 96 (0.28) | 243 | 8 | 0.700 |
| mf24 hl1 | 14400 | 0.147 | 0.024 | LT trigger | 347 | 0.723 [0.674, 0.768] | 96 (0.28) | 243 | 8 | 0.700 |
| mf24 nohello | 14400 | 0.218 | 0.066 | all copies | 951 | 0.921 [0.902, 0.937] | 75 (0.08) | 867 | 9 | 0.912 |
| mf24 nohello | 14400 | 0.218 | 0.066 | LT trigger | 951 | 0.921 [0.902, 0.937] | 75 (0.08) | 867 | 9 | 0.912 |
| mf96 base | 57600 | 0.310 | 0.042 | all copies | 2394 | 0.901 [0.888, 0.912] | 238 (0.10) | 2075 | 81 | 0.867 |
| mf96 base | 57600 | 0.310 | 0.042 | LT trigger | 2394 | 0.901 [0.888, 0.912] | 238 (0.10) | 2075 | 81 | 0.867 |
| mf144 base | 86400 | 0.408 | 0.052 | all copies | 4510 | 0.909 [0.900, 0.917] | 411 (0.09) | 3456 | 643 | 0.766 |
| mf144 base | 86400 | 0.408 | 0.052 | LT trigger | 4510 | 0.909 [0.900, 0.917] | 411 (0.09) | 3456 | 643 | 0.766 |

| scenario | recall: share of ALL primary misses that got a copy [95% CI] | recall among misses that had a feasible backup | primary misses with NO feasible backup | primary misses rescued by the copy (share of all misses) |
|---|---|---|---|---|
| mf24 base | 0.171 [0.159, 0.184] | - (not logged for LT rows) | - | 0.168 |
| mf24 zone8 | 0.099 [0.092, 0.107] | - (not logged for LT rows) | - | 0.078 |
| mf24 hm | 0.109 [0.100, 0.118] | - (not logged for LT rows) | - | 0.108 |
| mf24 hl1 | 0.119 [0.106, 0.133] | - (not logged for LT rows) | - | 0.115 |
| mf24 nohello | 0.279 [0.264, 0.295] | - (not logged for LT rows) | - | 0.276 |
| mf96 base | 0.121 [0.116, 0.126] | - (not logged for LT rows) | - | 0.116 |
| mf144 base | 0.116 [0.113, 0.120] | - (not logged for LT rows) | - | 0.098 |

### 6.c matched random

| scenario | msgs | primary miss rate | copies/msg | trigger | copies | precision P(primary miss given copy) [95% CI] | unnecessary (primary timely) | rescues (primary missed, copy timely) | useless (both missed) | rescues per copy |
|---|---|---|---|---|---|---|---|---|---|---|
| mf24 base | 14400 | 0.233 | 0.101 | all copies | 1458 | 0.510 [0.484, 0.535] | 715 (0.49) | 728 | 15 | 0.499 |
| mf24 base | 14400 | 0.233 | 0.101 | LT trigger | 642 | 0.874 [0.846, 0.897] | 81 (0.13) | 550 | 11 | 0.857 |
| mf24 base | 14400 | 0.233 | 0.101 | E1 extra | 816 | 0.223 [0.196, 0.253] | 634 (0.78) | 178 | 4 | 0.218 |
| mf24 zone8 | 14400 | 0.440 | 0.149 | all copies | 2144 | 0.549 [0.528, 0.570] | 967 (0.45) | 895 | 282 | 0.417 |
| mf24 zone8 | 14400 | 0.440 | 0.149 | LT trigger | 632 | 0.903 [0.878, 0.924] | 61 (0.10) | 432 | 139 | 0.684 |
| mf24 zone8 | 14400 | 0.440 | 0.149 | E1 extra | 1512 | 0.401 [0.376, 0.426] | 906 (0.60) | 463 | 143 | 0.306 |
| mf24 hm | 14400 | 0.309 | 0.088 | all copies | 1261 | 0.540 [0.512, 0.567] | 580 (0.46) | 662 | 19 | 0.525 |
| mf24 hm | 14400 | 0.309 | 0.088 | LT trigger | 591 | 0.882 [0.853, 0.905] | 70 (0.12) | 506 | 15 | 0.856 |
| mf24 hm | 14400 | 0.309 | 0.088 | E1 extra | 670 | 0.239 [0.208, 0.273] | 510 (0.76) | 156 | 4 | 0.233 |
| mf24 hl1 | 14400 | 0.168 | 0.086 | all copies | 1241 | 0.359 [0.332, 0.386] | 796 (0.64) | 425 | 20 | 0.342 |
| mf24 hl1 | 14400 | 0.168 | 0.086 | LT trigger | 376 | 0.779 [0.735, 0.818] | 83 (0.22) | 284 | 9 | 0.755 |
| mf24 hl1 | 14400 | 0.168 | 0.086 | E1 extra | 865 | 0.176 [0.152, 0.203] | 713 (0.82) | 141 | 11 | 0.163 |
| mf24 nohello | 14400 | 0.231 | 0.138 | all copies | 1994 | 0.590 [0.569, 0.612] | 817 (0.41) | 1158 | 19 | 0.581 |
| mf24 nohello | 14400 | 0.231 | 0.138 | LT trigger | 1055 | 0.942 [0.926, 0.955] | 61 (0.06) | 979 | 15 | 0.928 |
| mf24 nohello | 14400 | 0.231 | 0.138 | E1 extra | 939 | 0.195 [0.171, 0.221] | 756 (0.81) | 179 | 4 | 0.191 |
| mf96 base | 57600 | 0.360 | 0.122 | all copies | 7055 | 0.535 [0.523, 0.546] | 3282 (0.47) | 3518 | 255 | 0.499 |
| mf96 base | 57600 | 0.360 | 0.122 | LT trigger | 2444 | 0.904 [0.892, 0.915] | 235 (0.10) | 2091 | 118 | 0.856 |
| mf96 base | 57600 | 0.360 | 0.122 | E1 extra | 4611 | 0.339 [0.326, 0.353] | 3047 (0.66) | 1427 | 137 | 0.309 |
| mf144 base | 86400 | 0.473 | 0.174 | all copies | 15003 | 0.644 [0.636, 0.652] | 5340 (0.36) | 7560 | 2103 | 0.504 |
| mf144 base | 86400 | 0.473 | 0.174 | LT trigger | 5897 | 0.953 [0.948, 0.958] | 275 (0.05) | 4332 | 1290 | 0.735 |
| mf144 base | 86400 | 0.473 | 0.174 | E1 extra | 9106 | 0.444 [0.434, 0.454] | 5065 (0.56) | 3228 | 813 | 0.354 |

| scenario | recall: share of ALL primary misses that got a copy [95% CI] | recall among misses that had a feasible backup | primary misses with NO feasible backup | primary misses rescued by the copy (share of all misses) |
|---|---|---|---|---|
| mf24 base | 0.221 [0.207, 0.236] | 0.459 [0.435, 0.484] | 0.519 | 0.217 |
| mf24 zone8 | 0.186 [0.176, 0.195] | 0.401 [0.384, 0.419] | 0.538 | 0.141 |
| mf24 hm | 0.153 [0.143, 0.164] | 0.391 [0.368, 0.414] | 0.608 | 0.149 |
| mf24 hl1 | 0.184 [0.169, 0.200] | 0.401 [0.373, 0.430] | 0.541 | 0.176 |
| mf24 nohello | 0.354 [0.338, 0.371] | 0.604 [0.582, 0.625] | 0.413 | 0.349 |
| mf96 base | 0.182 [0.177, 0.187] | 0.372 [0.362, 0.381] | 0.510 | 0.170 |
| mf144 base | 0.236 [0.232, 0.241] | 0.457 [0.450, 0.463] | 0.482 | 0.185 |

### 6.d always_copy (reference: every message with a feasible backup is copied; its feasibility test does not include the A_M threshold, so its no-backup share is not identical to the E1/RND rows)

| scenario | msgs | primary miss rate | copies/msg | trigger | copies | precision P(primary miss given copy) [95% CI] | unnecessary (primary timely) | rescues (primary missed, copy timely) | useless (both missed) | rescues per copy |
|---|---|---|---|---|---|---|---|---|---|---|
| mf24 base | 14400 | 0.221 | 0.531 | all copies | 7643 | 0.194 [0.185, 0.203] | 6162 (0.81) | 1430 | 51 | 0.187 |
| mf24 base | 14400 | 0.221 | 0.531 | LT trigger | 7643 | 0.194 [0.185, 0.203] | 6162 (0.81) | 1430 | 51 | 0.187 |
| mf24 zone8 | 14400 | 0.503 | 0.529 | all copies | 7611 | 0.465 [0.453, 0.476] | 4075 (0.54) | 2397 | 1139 | 0.315 |
| mf24 zone8 | 14400 | 0.503 | 0.529 | LT trigger | 7611 | 0.465 [0.453, 0.476] | 4075 (0.54) | 2397 | 1139 | 0.315 |
| mf24 hm | 14400 | 0.326 | 0.457 | all copies | 6574 | 0.279 [0.268, 0.290] | 4740 (0.72) | 1785 | 49 | 0.272 |
| mf24 hm | 14400 | 0.326 | 0.457 | LT trigger | 6574 | 0.279 [0.268, 0.290] | 4740 (0.72) | 1785 | 49 | 0.272 |
| mf24 hl1 | 14400 | 0.193 | 0.531 | all copies | 7651 | 0.171 [0.163, 0.180] | 6340 (0.83) | 1283 | 28 | 0.168 |
| mf24 hl1 | 14400 | 0.193 | 0.531 | LT trigger | 7651 | 0.171 [0.163, 0.180] | 6340 (0.83) | 1283 | 28 | 0.168 |
| mf24 nohello | 14400 | 0.278 | 0.566 | all copies | 8153 | 0.280 [0.270, 0.289] | 5874 (0.72) | 2217 | 62 | 0.272 |
| mf24 nohello | 14400 | 0.278 | 0.566 | LT trigger | 8153 | 0.280 [0.270, 0.289] | 5874 (0.72) | 2217 | 62 | 0.272 |
| mf96 base | 57600 | 0.486 | 0.521 | all copies | 30011 | 0.481 [0.475, 0.487] | 15580 (0.52) | 11716 | 2715 | 0.390 |
| mf96 base | 57600 | 0.486 | 0.521 | LT trigger | 30011 | 0.481 [0.475, 0.487] | 15580 (0.52) | 11716 | 2715 | 0.390 |
| mf144 base | 86400 | 0.610 | 0.525 | all copies | 45396 | 0.606 [0.602, 0.611] | 17873 (0.39) | 16019 | 11504 | 0.353 |
| mf144 base | 86400 | 0.610 | 0.525 | LT trigger | 45396 | 0.606 [0.602, 0.611] | 17873 (0.39) | 16019 | 11504 | 0.353 |

| scenario | recall: share of ALL primary misses that got a copy [95% CI] | recall among misses that had a feasible backup | primary misses with NO feasible backup | primary misses rescued by the copy (share of all misses) |
|---|---|---|---|---|
| mf24 base | 0.466 [0.448, 0.483] | 1.000 [0.997, 1.000] | 0.534 | 0.450 |
| mf24 zone8 | 0.489 [0.477, 0.500] | 1.000 [0.999, 1.000] | 0.511 | 0.331 |
| mf24 hm | 0.391 [0.377, 0.405] | 1.000 [0.998, 1.000] | 0.609 | 0.381 |
| mf24 hl1 | 0.472 [0.454, 0.491] | 1.000 [0.997, 1.000] | 0.528 | 0.462 |
| mf24 nohello | 0.570 [0.555, 0.586] | 1.000 [0.998, 1.000] | 0.430 | 0.555 |
| mf96 base | 0.516 [0.510, 0.522] | 1.000 [1.000, 1.000] | 0.484 | 0.419 |
| mf144 base | 0.522 [0.518, 0.527] | 1.000 [1.000, 1.000] | 0.478 | 0.304 |

## 6e. Primary-path timely share and rescues (post-hoc diagnostic, NOT part of the pre-declared families)

Primary-path timely share = share of messages whose primary path alone delivered within 2 s, in that strategy's own run. The difference to primary_only measures the side effect of copies on the primary paths (extra load) plus run-to-run divergence. Rescue share = messages whose primary missed but whose copy was timely, per message sent. Extra-trigger rescue share counts only rescues by copies sent because of E1 (or the random trigger).

| scenario | strategy | primary-path timely | d vs primary_only [95% CI] | rescues per message (all copies) | rescues per message (extra trigger only) |
|---|---|---|---|---|---|
| mf24 base | primary_only | 0.7710 | +0.0000 [+0.0000, +0.0000] | 0.0000 | 0.0000 |
| mf24 base | lifetime_rule | 0.7641 | -0.0069 [-0.0407, +0.0225] | 0.0397 | 0.0000 |
| mf24 base | lt23:E1@0.5 | 0.7532 | -0.0178 [-0.0429, +0.0096] | 0.0713 | 0.0287 |
| mf24 base | RND | 0.7667 | -0.0043 [-0.0447, +0.0381] | 0.0506 | 0.0124 |
| mf24 base | always_copy | 0.7791 | +0.0081 [-0.0232, +0.0428] | 0.0993 | 0.0000 |
| mf24 zone8 | primary_only | 0.5729 | +0.0000 [+0.0000, +0.0000] | 0.0000 | 0.0000 |
| mf24 zone8 | lifetime_rule | 0.5725 | -0.0004 [-0.0306, +0.0310] | 0.0333 | 0.0000 |
| mf24 zone8 | lt23:E1@0.5 | 0.5569 | -0.0160 [-0.0487, +0.0151] | 0.0870 | 0.0560 |
| mf24 zone8 | RND | 0.5595 | -0.0134 [-0.0437, +0.0165] | 0.0622 | 0.0322 |
| mf24 zone8 | always_copy | 0.4974 | -0.0755 [-0.1055, -0.0460] | 0.1665 | 0.0000 |
| mf24 hm | primary_only | 0.6861 | +0.0000 [+0.0000, +0.0000] | 0.0000 | 0.0000 |
| mf24 hm | lifetime_rule | 0.6965 | +0.0103 [-0.0174, +0.0391] | 0.0327 | 0.0000 |
| mf24 hm | lt23:E1@0.5 | 0.7049 | +0.0188 [-0.0063, +0.0464] | 0.0610 | 0.0285 |
| mf24 hm | RND | 0.6913 | +0.0052 [-0.0209, +0.0324] | 0.0460 | 0.0108 |
| mf24 hm | always_copy | 0.6744 | -0.0117 [-0.0365, +0.0128] | 0.1240 | 0.0000 |
| mf24 hl1 | primary_only | 0.8281 | +0.0000 [+0.0000, +0.0000] | 0.0000 | 0.0000 |
| mf24 hl1 | lifetime_rule | 0.8533 | +0.0252 [-0.0168, +0.0754] | 0.0169 | 0.0000 |
| mf24 hl1 | lt23:E1@0.5 | 0.8113 | -0.0167 [-0.0566, +0.0236] | 0.0502 | 0.0280 |
| mf24 hl1 | RND | 0.8321 | +0.0040 [-0.0292, +0.0420] | 0.0295 | 0.0098 |
| mf24 hl1 | always_copy | 0.8072 | -0.0208 [-0.0793, +0.0385] | 0.0891 | 0.0000 |
| mf24 nohello | primary_only | 0.7803 | +0.0000 [+0.0000, +0.0000] | 0.0000 | 0.0000 |
| mf24 nohello | lifetime_rule | 0.7819 | +0.0016 [-0.0277, +0.0306] | 0.0602 | 0.0000 |
| mf24 nohello | lt23:E1@0.5 | 0.7765 | -0.0039 [-0.0319, +0.0218] | 0.0850 | 0.0306 |
| mf24 nohello | RND | 0.7694 | -0.0110 [-0.0406, +0.0170] | 0.0804 | 0.0124 |
| mf24 nohello | always_copy | 0.7225 | -0.0578 [-0.1135, -0.0133] | 0.1540 | 0.0000 |
| mf96 base | primary_only | 0.6985 | +0.0000 [+0.0000, +0.0000] | 0.0000 | 0.0000 |
| mf96 base | lifetime_rule | 0.6898 | -0.0087 [-0.0367, +0.0188] | 0.0360 | 0.0000 |
| mf96 base | lt23:E1@0.5 | 0.6814 | -0.0170 [-0.0420, +0.0080] | 0.0739 | 0.0486 |
| mf96 base | RND | 0.6398 | -0.0586 [-0.0928, -0.0254] | 0.0611 | 0.0248 |
| mf96 base | always_copy | 0.5143 | -0.1841 [-0.2296, -0.1405] | 0.2034 | 0.0000 |
| mf144 base | primary_only | 0.5979 | +0.0000 [+0.0000, +0.0000] | 0.0000 | 0.0000 |
| mf144 base | lifetime_rule | 0.5917 | -0.0062 [-0.0321, +0.0177] | 0.0400 | 0.0000 |
| mf144 base | lt23:E1@0.5 | 0.5500 | -0.0479 [-0.0683, -0.0294] | 0.0976 | 0.0630 |
| mf144 base | RND | 0.5270 | -0.0709 [-0.1024, -0.0406] | 0.0875 | 0.0374 |
| mf144 base | always_copy | 0.3903 | -0.2076 [-0.2459, -0.1696] | 0.1854 | 0.0000 |

| scenario | extra-trigger rescues per message: LT+E1 | random | difference (E1 - random) [95% CI, paired over seeds] | p (perm) |
|---|---|---|---|---|
| mf24 base | 0.0287 | 0.0124 | +0.0163 [+0.0094, +0.0244] | 0.0000 |
| mf24 zone8 | 0.0560 | 0.0322 | +0.0238 [+0.0151, +0.0324] | 0.0002 |
| mf24 hm | 0.0285 | 0.0108 | +0.0176 [+0.0123, +0.0238] | 0.0000 |
| mf24 hl1 | 0.0280 | 0.0098 | +0.0182 [+0.0099, +0.0288] | 0.0000 |
| mf24 nohello | 0.0306 | 0.0124 | +0.0181 [+0.0097, +0.0287] | 0.0000 |
| mf96 base | 0.0486 | 0.0248 | +0.0238 [+0.0148, +0.0334] | 0.0002 |
| mf144 base | 0.0630 | 0.0374 | +0.0256 [+0.0175, +0.0341] | 0.0000 |

## 6f. E1 as a classifier on the eligible messages (feasible backup, not flagged by LT), LT+E1 runs, pooled

Positive = the primary path missed the 2-s deadline in the same run. Trigger = E1 P(miss) >= 0.5 (unchanged).

| scenario | eligible msgs | primary-miss rate among eligible | AUC of E1 P(miss) | triggers | precision [95% CI] | recall among eligible misses [95% CI] | false-positive rate |
|---|---|---|---|---|---|---|---|
| mf24 base | 6845 | 0.142 | 0.899 | 726 | 0.592 [0.556, 0.627] | 0.441 [0.411, 0.473] | 0.050 |
| mf24 zone8 | 6826 | 0.345 | 0.864 | 1453 | 0.804 [0.783, 0.823] | 0.496 [0.476, 0.516] | 0.064 |
| mf24 hm | 6056 | 0.199 | 0.879 | 660 | 0.659 [0.622, 0.694] | 0.362 [0.335, 0.389] | 0.046 |
| mf24 hl1 | 7254 | 0.129 | 0.883 | 822 | 0.512 [0.478, 0.546] | 0.449 [0.418, 0.481] | 0.063 |
| mf24 nohello | 7117 | 0.133 | 0.859 | 885 | 0.516 [0.483, 0.549] | 0.484 [0.452, 0.515] | 0.069 |
| mf96 base | 27430 | 0.250 | 0.871 | 4544 | 0.718 [0.704, 0.731] | 0.475 [0.463, 0.487] | 0.062 |
| mf144 base | 38921 | 0.368 | 0.898 | 8682 | 0.874 [0.866, 0.880] | 0.529 [0.521, 0.538] | 0.045 |

### Power note: spread of the per-seed contrasts (standard deviation over 20 seeds) and the effect that 20 seeds can resolve

| scenario | SD of per-seed d (LT+E1 - LT) | SD of per-seed d (LT+E1 - random) | half-width of a 95% CI (approx., 1.96 SD/sqrt(n)) for LT+E1 - random |
|---|---|---|---|
| mf24 base | 0.0735 | 0.0774 | 0.0339 |
| mf24 zone8 | 0.0763 | 0.0525 | 0.0230 |
| mf24 hm | 0.0617 | 0.0494 | 0.0216 |
| mf24 hl1 | 0.0726 | 0.0596 | 0.0261 |
| mf24 nohello | 0.0582 | 0.0655 | 0.0287 |
| mf96 base | 0.0613 | 0.0634 | 0.0278 |
| mf144 base | 0.0471 | 0.0620 | 0.0272 |

## 7. Failure causes of the primary path (classifier of docs/17: `ns3env/causes.py`; from the raw trace logs)

For LT+E1 runs: of the messages whose primary path failed with a given cause, how many received a copy (`copied`), how many were rescued, and how many had no feasible backup at all. Primary_only rows give the cause mix without any copies.

| scenario | run | cause | share of all messages | (LT+E1 only) copied / cause | rescued / cause | no feasible backup / cause |
|---|---|---|---|---|---|---|
| mf24 base | primary_only | late_wait | 0.0067 | - | - | - |
| mf24 base | primary_only | late_net | 0.0003 | - | - | - |
| mf24 base | primary_only | lost_noroute | 0.0518 | - | - | - |
| mf24 base | primary_only | lost_mobility | 0.1244 | - | - | - |
| mf24 base | primary_only | lost_interference | 0.0003 | - | - | - |
| mf24 base | primary_only | lost_routing | 0.0455 | - | - | - |
| mf24 base | LT+E1 | late_wait | 0.0082 | 0.03 | 0.03 | 0.97 |
| mf24 base | LT+E1 | late_net | 0.0001 | 0.00 | 0.00 | 1.00 |
| mf24 base | LT+E1 | lost_noroute | 0.0599 | 0.52 | 0.51 | 0.37 |
| mf24 base | LT+E1 | lost_mobility | 0.1169 | 0.29 | 0.28 | 0.50 |
| mf24 base | LT+E1 | lost_interference | 0.0010 | 0.20 | 0.13 | 0.53 |
| mf24 base | LT+E1 | lost_routing | 0.0607 | 0.12 | 0.12 | 0.77 |
| mf24 zone8 | primary_only | late_wait | 0.0118 | - | - | - |
| mf24 zone8 | primary_only | late_net | 0.0011 | - | - | - |
| mf24 zone8 | primary_only | lost_noroute | 0.0878 | - | - | - |
| mf24 zone8 | primary_only | lost_mobility | 0.1493 | - | - | - |
| mf24 zone8 | primary_only | lost_interference | 0.0338 | - | - | - |
| mf24 zone8 | primary_only | lost_congestion | 0.0138 | - | - | - |
| mf24 zone8 | primary_only | lost_routing | 0.1294 | - | - | - |
| mf24 zone8 | LT+E1 | late_wait | 0.0145 | 0.11 | 0.06 | 0.77 |
| mf24 zone8 | LT+E1 | late_net | 0.0010 | 0.00 | 0.00 | 0.87 |
| mf24 zone8 | LT+E1 | lost_noroute | 0.1083 | 0.34 | 0.26 | 0.48 |
| mf24 zone8 | LT+E1 | lost_mobility | 0.1286 | 0.34 | 0.25 | 0.48 |
| mf24 zone8 | LT+E1 | lost_interference | 0.0344 | 0.09 | 0.06 | 0.53 |
| mf24 zone8 | LT+E1 | lost_congestion | 0.0172 | 0.34 | 0.16 | 0.42 |
| mf24 zone8 | LT+E1 | lost_routing | 0.1391 | 0.22 | 0.15 | 0.63 |
| mf24 hm | primary_only | late_wait | 0.0103 | - | - | - |
| mf24 hm | primary_only | late_net | 0.0001 | - | - | - |
| mf24 hm | primary_only | lost_noroute | 0.0624 | - | - | - |
| mf24 hm | primary_only | lost_mobility | 0.1717 | - | - | - |
| mf24 hm | primary_only | lost_interference | 0.0006 | - | - | - |
| mf24 hm | primary_only | lost_congestion | 0.0001 | - | - | - |
| mf24 hm | primary_only | lost_routing | 0.0688 | - | - | - |
| mf24 hm | LT+E1 | late_wait | 0.0132 | 0.06 | 0.06 | 0.94 |
| mf24 hm | LT+E1 | late_net | 0.0003 | 0.40 | 0.40 | 0.20 |
| mf24 hm | LT+E1 | lost_noroute | 0.0623 | 0.24 | 0.23 | 0.57 |
| mf24 hm | LT+E1 | lost_mobility | 0.1604 | 0.26 | 0.25 | 0.56 |
| mf24 hm | LT+E1 | lost_interference | 0.0007 | 0.10 | 0.10 | 0.70 |
| mf24 hm | LT+E1 | lost_congestion | 0.0003 | 0.25 | 0.25 | 0.75 |
| mf24 hm | LT+E1 | lost_routing | 0.0578 | 0.10 | 0.10 | 0.67 |
| mf24 hl1 | primary_only | late_wait | 0.0099 | - | - | - |
| mf24 hl1 | primary_only | late_net | 0.0002 | - | - | - |
| mf24 hl1 | primary_only | lost_noroute | 0.0311 | - | - | - |
| mf24 hl1 | primary_only | lost_mobility | 0.0838 | - | - | - |
| mf24 hl1 | primary_only | lost_interference | 0.0012 | - | - | - |
| mf24 hl1 | primary_only | lost_routing | 0.0458 | - | - | - |
| mf24 hl1 | LT+E1 | late_wait | 0.0090 | 0.01 | 0.01 | 0.98 |
| mf24 hl1 | LT+E1 | late_net | 0.0003 | 0.25 | 0.00 | 0.50 |
| mf24 hl1 | LT+E1 | lost_noroute | 0.0365 | 0.42 | 0.40 | 0.47 |
| mf24 hl1 | LT+E1 | lost_mobility | 0.0725 | 0.35 | 0.34 | 0.38 |
| mf24 hl1 | LT+E1 | lost_interference | 0.0017 | 0.25 | 0.17 | 0.46 |
| mf24 hl1 | LT+E1 | lost_congestion | 0.0001 | 1.00 | 1.00 | 0.00 |
| mf24 hl1 | LT+E1 | lost_routing | 0.0686 | 0.16 | 0.15 | 0.68 |
| mf24 nohello | primary_only | late_wait | 0.0091 | - | - | - |
| mf24 nohello | primary_only | late_net | 0.0002 | - | - | - |
| mf24 nohello | primary_only | lost_noroute | 0.0421 | - | - | - |
| mf24 nohello | primary_only | lost_mobility | 0.1208 | - | - | - |
| mf24 nohello | primary_only | lost_interference | 0.0009 | - | - | - |
| mf24 nohello | primary_only | lost_congestion | 0.0008 | - | - | - |
| mf24 nohello | primary_only | lost_routing | 0.0458 | - | - | - |
| mf24 nohello | LT+E1 | late_wait | 0.0085 | 0.11 | 0.10 | 0.89 |
| mf24 nohello | LT+E1 | late_net | 0.0001 | 0.00 | 0.00 | 1.00 |
| mf24 nohello | LT+E1 | lost_noroute | 0.0340 | 0.27 | 0.25 | 0.54 |
| mf24 nohello | LT+E1 | lost_mobility | 0.1256 | 0.57 | 0.56 | 0.29 |
| mf24 nohello | LT+E1 | lost_interference | 0.0015 | 0.14 | 0.14 | 0.45 |
| mf24 nohello | LT+E1 | lost_congestion | 0.0005 | 0.43 | 0.43 | 0.14 |
| mf24 nohello | LT+E1 | lost_routing | 0.0534 | 0.11 | 0.10 | 0.72 |
| mf96 base | primary_only | late_wait | 0.0113 | - | - | - |
| mf96 base | primary_only | late_net | 0.0001 | - | - | - |
| mf96 base | primary_only | lost_noroute | 0.0763 | - | - | - |
| mf96 base | primary_only | lost_mobility | 0.1251 | - | - | - |
| mf96 base | primary_only | lost_interference | 0.0052 | - | - | - |
| mf96 base | primary_only | lost_congestion | 0.0035 | - | - | - |
| mf96 base | primary_only | lost_routing | 0.0799 | - | - | - |
| mf96 base | LT+E1 | late_wait | 0.0070 | 0.18 | 0.15 | 0.77 |
| mf96 base | LT+E1 | late_net | 0.0004 | 0.23 | 0.23 | 0.73 |
| mf96 base | LT+E1 | lost_noroute | 0.0690 | 0.31 | 0.28 | 0.45 |
| mf96 base | LT+E1 | lost_mobility | 0.1190 | 0.27 | 0.25 | 0.49 |
| mf96 base | LT+E1 | lost_interference | 0.0085 | 0.18 | 0.15 | 0.54 |
| mf96 base | LT+E1 | lost_congestion | 0.0110 | 0.49 | 0.32 | 0.44 |
| mf96 base | LT+E1 | lost_routing | 0.1036 | 0.21 | 0.18 | 0.64 |
| mf144 base | primary_only | late_wait | 0.0074 | - | - | - |
| mf144 base | primary_only | late_net | 0.0001 | - | - | - |
| mf144 base | primary_only | lost_noroute | 0.0833 | - | - | - |
| mf144 base | primary_only | lost_mobility | 0.1671 | - | - | - |
| mf144 base | primary_only | lost_interference | 0.0123 | - | - | - |
| mf144 base | primary_only | lost_congestion | 0.0215 | - | - | - |
| mf144 base | primary_only | lost_routing | 0.1103 | - | - | - |
| mf144 base | LT+E1 | late_wait | 0.0082 | 0.26 | 0.15 | 0.67 |
| mf144 base | LT+E1 | late_net | 0.0001 | 0.50 | 0.50 | 0.40 |
| mf144 base | LT+E1 | lost_noroute | 0.1041 | 0.35 | 0.29 | 0.44 |
| mf144 base | LT+E1 | lost_mobility | 0.1458 | 0.31 | 0.24 | 0.54 |
| mf144 base | LT+E1 | lost_interference | 0.0134 | 0.16 | 0.11 | 0.52 |
| mf144 base | LT+E1 | lost_congestion | 0.0435 | 0.53 | 0.25 | 0.39 |
| mf144 base | LT+E1 | lost_routing | 0.1350 | 0.19 | 0.14 | 0.63 |

## 8. What explains where LT+E1 helps? Spearman correlation over scenario x seed cells

| benefit | explanatory variable | n | Spearman rho | p |
|---|---|---|---|---|
| gain_rnd | pmiss | 140 | +0.108 | 0.2056 |
| gain_rnd | prec | 140 | +0.108 | 0.2055 |
| gain_rnd | nobackup | 140 | -0.179 | 0.03431 |
| gain_rnd | copies | 140 | +0.217 | 0.009976 |
| gain_lt | pmiss | 140 | +0.187 | 0.02707 |
| gain_lt | prec | 140 | +0.155 | 0.06676 |
| gain_lt | nobackup | 140 | -0.127 | 0.1354 |
| gain_lt | copies | 140 | +0.239 | 0.004493 |
| gain_po | pmiss | 140 | +0.252 | 0.002688 |
| gain_po | prec | 140 | +0.155 | 0.0667 |
| gain_po | nobackup | 140 | -0.266 | 0.001496 |
| gain_po | copies | 140 | +0.415 | 3.539e-07 |
