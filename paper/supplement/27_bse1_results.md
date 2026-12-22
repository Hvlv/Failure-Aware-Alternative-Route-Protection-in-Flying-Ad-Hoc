# docs/27 BS+E1 (replacement under the E1 trigger): results exactly as obtained

Run folder `runs/ns3_27_bse1`; fresh seeds 5401-5443; analysis rules fixed in `docs/27_bse1_design_predeclared.md` before the first run. Seeds with all 21 cells: 43 of 43.


## 1. Primary contrast (pooled, equal scenario weights, unit = seed; percentage points)

| contrast | n | mean | 95% CI | permutation p | seeds + / - | reading |
|---|---|---|---|---|---|---|
| LT+E1 - BS+E1 | 43 | -1.17 | [-1.86, -0.43] | 0.0037 | 11/32 | SUPPORTED (BS+E1 better) |

## 2. Secondary family (Holm over 2)

| contrast | mean | 95% CI | permutation p | Holm p | seeds + / - | reading |
|---|---|---|---|---|---|---|
| BS+E1 - BS (E1 trigger on replacement) | +3.01 | [+1.94, +4.13] | 0.0000 | 0.0001 | 35/8 | SUPPORTED (first better) |
| LT+E1 - BS (VAL10 contrast on fresh seeds) | +1.85 | [+0.80, +2.91] | 0.0019 | 0.0019 | 31/12 | SUPPORTED (first better) |

## 3. Per scenario, LT+E1 - BS+E1 (exploratory; Holm over 7)

| scenario | mean | 95% CI | p | Holm p | seeds + / - |
|---|---|---|---|---|---|
| mf24 base | +0.21 | [-1.79, +2.06] | 0.8479 | 1.0000 | 22/21 |
| mf24 zone8 | -1.88 | [-3.89, -0.04] | 0.0574 | 0.2872 | 16/26 |
| mf24 hm | +0.08 | [-1.47, +1.62] | 0.9189 | 1.0000 | 21/19 |
| mf24 hl1 | -0.55 | [-1.92, +0.88] | 0.4494 | 1.0000 | 17/25 |
| mf24 nohello | -1.49 | [-4.15, +1.09] | 0.2802 | 1.0000 | 20/23 |
| mf96 base | -1.86 | [-3.30, -0.43] | 0.0164 | 0.0984 | 17/26 |
| mf144 base | -2.68 | [-3.95, -1.38] | 0.0002 | 0.0017 | 13/30 |

## 4. Mean timely delivery (%) and cost per strategy (pooled over scenarios and seeds, equal scenario weights)

| strategy | timely % | extra copies/msg | replacements/msg | source-routed airtime s/run | accounted airtime s/run |
|---|---|---|---|---|---|
| LT+E1 | 71.61 | 0.1276 | 0.0000 | 2.591 | 16.753 |
| BS+E1 | 72.78 | 0.0000 | 0.1365 | 2.626 | 15.472 |
| BS | 69.76 | 0.0000 | 0.0653 | 0.960 | 14.706 |

## 5. Paired cost differences LT+E1 - BS+E1 (95% bootstrap CI)

* extra copies/msg: +0.1276 [+0.1152, +0.1412]
* replacements/msg: -0.1365 [-0.1484, -0.1249]
* source-routed airtime s/run: -0.0352 [-0.1372, +0.0663]
* accounted airtime s/run: +1.2812 [+1.0017, +1.5459]

## 6. Amendment A1 (control added after the primary result was known; exploratory): budget-matched random replacement (BS+RND)

BS+RND replaces a random share of the eligible messages equal to the realised E1 replacement rate of the BS+E1 run of the same scenario and seed.

| contrast | mean | 95% CI | permutation p | Holm p (over 2) | seeds + / - |
|---|---|---|---|---|---|
| BS+E1 - BS+RND (value of E1 selection under replacement) | +2.57 | [+1.64, +3.49] | 0.0000 | 0.0001 | 35/8 |
| LT+E1 - BS+RND | +1.40 | [+0.61, +2.26] | 0.0010 | 0.0010 | 33/10 |

BS+RND: timely 70.21%, replacements/msg 0.1379, source-routed airtime 2.090 s/run, accounted airtime 15.117 s/run.
Budget match (BS+RND - BS+E1 replacements/msg): +0.0014 [-0.0025, +0.0056]
