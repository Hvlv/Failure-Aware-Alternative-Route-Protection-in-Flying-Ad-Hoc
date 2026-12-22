# docs/23 integration test of the validated predictor component (E1) into LT (test8)

Strategies: always_copy, better_single, lifetime_rule, lt23:E1@0.5, lt23:RND@0.2122, lt23:RND@0.2580, primary_only. Seeds per cell: [0, 20]. Unit = seed.

## 1. Means over seeds

| scenario | strategy | timely share (2 s) | copies per message | extra-trigger copies per message | channel airtime of copies (s/run) |
|---|---|---|---|---|---|
| mf24 base | always_copy | 0.8313 | 0.4969 | 0.0000 | 2.73 |
| mf24 base | better_single | 0.8035 | 0.0000 | 0.0000 | 0.45 |
| mf24 base | lifetime_rule | 0.7742 | 0.0444 | 0.0000 | 0.25 |
| mf24 base | lt23:E1@0.5 | 0.8108 | 0.1090 | 0.0638 | 0.80 |
| mf24 base | lt23:RND@0.2122 | 0.7892 | 0.1391 | 0.0933 | 0.76 |
| mf24 base | primary_only | 0.7170 | 0.0000 | 0.0000 | 0.00 |
| mf24 zone8 | always_copy | 0.6348 | 0.4899 | 0.0000 | 3.78 |
| mf24 zone8 | better_single | 0.5715 | 0.0000 | 0.0000 | 0.58 |
| mf24 zone8 | lifetime_rule | 0.5801 | 0.0486 | 0.0000 | 0.43 |
| mf24 zone8 | lt23:E1@0.5 | 0.6262 | 0.1363 | 0.0978 | 1.34 |
| mf24 zone8 | lt23:RND@0.2580 | 0.5799 | 0.1704 | 0.1129 | 1.36 |
| mf24 zone8 | primary_only | 0.5433 | 0.0000 | 0.0000 | 0.00 |

## 2. PRIMARY family (Holm over 2 scenarios x 2 contrasts): does E1 improve LT, and does it beat a copy-budget-matched random trigger?

| scenario | contrast (A - B) | seeds | d timely share | 95% CI | p (perm) | p Holm | d copies per message | verdict |
|---|---|---|---|---|---|---|---|---|
| mf24 base | LT+E1 - LT | 20 | +0.0367 | [-0.0051, +0.0761] | 0.1012 | 0.2024 | +0.0645 | not supported / inconclusive |
| mf24 base | LT+E1 - matched random | 20 | +0.0217 | [-0.0085, +0.0522] | 0.1893 | 0.2024 | -0.0301 | not supported / inconclusive |
| mf24 zone8 | LT+E1 - LT | 20 | +0.0461 | [+0.0112, +0.0870] | 0.0180 | 0.0540 | +0.0877 | not supported / inconclusive |
| mf24 zone8 | LT+E1 - matched random | 20 | +0.0463 | [+0.0159, +0.0853] | 0.0042 | 0.0168 | -0.0341 | SUPPORTED (better) |

## 3. SECONDARY family (Holm): reference strategies

| scenario | contrast (A - B) | seeds | d timely share | 95% CI | p (perm) | p Holm | d copies per message | verdict |
|---|---|---|---|---|---|---|---|---|
| mf24 base | LT+E1 - primary_only | 20 | +0.0938 | [+0.0440, +0.1433] | 0.0029 | 0.0206 | +0.1090 | SUPPORTED (better) |
| mf24 base | LT - primary_only | 20 | +0.0572 | [+0.0176, +0.0959] | 0.0127 | 0.0765 | +0.0444 | not supported / inconclusive |
| mf24 base | LT+E1 - always_copy | 20 | -0.0204 | [-0.0519, +0.0112] | 0.2390 | 0.7170 | -0.3879 | not supported / inconclusive |
| mf24 base | LT+E1 - better_single | 20 | +0.0074 | [-0.0273, +0.0398] | 0.6954 | 1.0000 | +0.1090 | not supported / inconclusive |
| mf24 zone8 | LT+E1 - primary_only | 20 | +0.0828 | [+0.0345, +0.1329] | 0.0023 | 0.0188 | +0.1363 | SUPPORTED (better) |
| mf24 zone8 | LT - primary_only | 20 | +0.0367 | [+0.0025, +0.0698] | 0.0522 | 0.2088 | +0.0486 | not supported / inconclusive |
| mf24 zone8 | LT+E1 - always_copy | 20 | -0.0086 | [-0.0408, +0.0222] | 0.6163 | 1.0000 | -0.3536 | not supported / inconclusive |
| mf24 zone8 | LT+E1 - better_single | 20 | +0.0547 | [+0.0145, +0.0983] | 0.0144 | 0.0765 | +0.1363 | not supported / inconclusive |
