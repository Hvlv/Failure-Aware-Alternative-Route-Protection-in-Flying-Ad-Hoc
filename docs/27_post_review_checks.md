# docs/27 Post-review checks on stored VAL10 results

Post-hoc, descriptive; written after the confirmatory result was known; nothing re-simulated; the frozen E1 and all frozen files are unchanged. Script: `tools/post_review_checks.py`. Label for A: the primary packet of an eligible message missed the 2 s deadline in the same LT+E1 run (primary arrival is logged even when a copy was sent). A copy adds load, so the label is not strictly intervention-free.

## A. Calibration of E1 on VAL10 (eligible messages of the LT+E1 runs)

eligible messages 206000 | runs 301 | observed primary-miss rate 0.3137 

Pooled (all eligible messages):

n                206000.0000
miss_rate             0.3137
mean_p                0.3410
brier                 0.1357
brier_skill           0.3696
slope                 1.5965
intercept             0.1480
citl                 -0.1596
prec_at_05            0.7784
recall_at_05          0.5327
auc                   0.8647
share_flagged         0.2147 

Reliability (predicted vs observed miss rate):

                n  mean_p  observed
bin                                
(0.1, 0.2]  84379   0.142     0.058
(0.2, 0.3]  39366   0.277     0.166
(0.3, 0.4]   9609   0.349     0.339
(0.4, 0.5]  28425   0.463     0.544
(0.5, 0.6]   9751   0.546     0.604
(0.6, 0.7]  16236   0.656     0.776
(0.7, 0.8]   8173   0.751     0.817
(0.8, 1.0]  10061   0.871     0.920 

Per scenario (slope = calibration slope, citl = calibration-in-the-large, logit units):

                    n  miss_rate  mean_p  brier_skill  slope   citl  prec_at_05  recall_at_05    auc
mf144:base    80578.0      0.402   0.360        0.412  1.741  0.234       0.868         0.557  0.887
mf24:base     14405.0      0.201   0.317        0.238  1.629 -0.746       0.653         0.514  0.867
mf24:hl1      14436.0      0.150   0.312        0.013  1.364 -1.129       0.468         0.459  0.839
mf24:hm       11940.0      0.225   0.306        0.234  1.488 -0.492       0.633         0.388  0.827
mf24:nohello  14276.0      0.139   0.322       -0.091  1.365 -1.277       0.435         0.503  0.834
mf24:zone8    13642.0      0.412   0.371        0.365  1.521  0.230       0.814         0.554  0.866
mf96:base     56723.0      0.298   0.332        0.373  1.660 -0.202       0.776         0.518  0.875 

## B. Sensitivity of the pooled paired tests (unit = seed, equal scenario weights, 43 seeds)

gain_rnd: n=43 mean=+2.58pp sd=2.96 skew=-0.01 | sign-flip p=0.0001 (floor 1/20000) | paired t p=1.0e-06 | Wilcoxon p=5.9e-07 | seeds>0: 37/43
gain_lt: n=43 mean=+3.36pp sd=3.06 skew=+0.25 | sign-flip p=0.0000 (floor 1/20000) | paired t p=7.3e-09 | Wilcoxon p=4.4e-09 | seeds>0: 37/43
gain_po: n=43 mean=+7.16pp sd=4.73 skew=+0.47 | sign-flip p=0.0000 (floor 1/20000) | paired t p=1.4e-12 | Wilcoxon p=4.3e-12 | seeds>0: 41/43

