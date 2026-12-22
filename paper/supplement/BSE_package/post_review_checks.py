"""Post-review checks on STORED VAL10 results (2026-12-20). Nothing is re-simulated; no frozen file is read for writing.
(A) calibration of the frozen E1 miss probability on VAL10 (label = primary packet missed the 2 s deadline in the same LT+E1 run, eligible messages only)
(B) sensitivity of the pooled paired tests to the sign-flip assumption (t-test, Wilcoxon).
Post-hoc and descriptive: written after the confirmatory result was known; not part of any pre-declared family.
Run:  python tools/post_review_checks.py   -> writes docs/27_post_review_checks.md"""
import json, glob, os, io, contextlib
import pandas as pd, numpy as np
from scipy import stats, optimize
P = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    recs = []
    for f in glob.glob(P + '/runs/ns3_25_val10/w*.jsonl'):
        for line in open(f):
            r = json.loads(line); s = r['summary']
            if s['strategy'] != 'lt23:E1@0.5': continue
            for x in r['rows']:
                if not x['elig']: continue
                pa = x['primary_arrival']
                recs.append((s['workload'], s['scenario'], s['seed'], x['pmiss'], int((pa is None) or (pa - x['gen'] > 2.0))))
    d = pd.DataFrame(recs, columns=['w', 'sc', 'seed', 'p', 'y'])
    print('## A. Calibration of E1 on VAL10 (eligible messages of the LT+E1 runs)\n')
    print('eligible messages', len(d), '| runs', d.groupby(['w', 'sc', 'seed']).ngroups, '| observed primary-miss rate', round(d.y.mean(), 4), '\n')

    def rep(g):
        p = g.p.clip(1e-6, 1 - 1e-6).values; y = g.y.values
        brier = np.mean((p - y) ** 2); base = np.mean((y.mean() - y) ** 2)
        lg = np.log(p / (1 - p))
        b = optimize.minimize(lambda b: np.sum(np.logaddexp(0, b[0] + b[1] * lg) - y * (b[0] + b[1] * lg)), [0, 1]).x
        a = optimize.minimize_scalar(lambda a: np.sum(np.logaddexp(0, a + lg) - y * (a + lg))).x
        pred = p > 0.5 - 1e-12
        auc = stats.mannwhitneyu(p[y == 1], p[y == 0]).statistic / ((y == 1).sum() * (y == 0).sum()) if 0 < y.sum() < len(y) else np.nan
        return dict(n=len(y), miss_rate=y.mean(), mean_p=p.mean(), brier=brier, brier_skill=1 - brier / base, slope=b[1], intercept=b[0],
                    citl=a, prec_at_05=y[pred].mean() if pred.any() else np.nan, recall_at_05=pred[y == 1].mean() if (y == 1).any() else np.nan,
                    auc=auc, share_flagged=pred.mean())
    print('Pooled (all eligible messages):\n'); print(pd.Series(rep(d)).round(4).to_string(), '\n')
    d['bin'] = pd.cut(d.p, [0, .1, .2, .3, .4, .5, .6, .7, .8, 1.0], include_lowest=True)
    print('Reliability (predicted vs observed miss rate):\n'); print(d.groupby('bin', observed=True).agg(n=('y', 'size'), mean_p=('p', 'mean'), observed=('y', 'mean')).round(3).to_string(), '\n')
    print('Per scenario (slope = calibration slope, citl = calibration-in-the-large, logit units):\n')
    print(pd.DataFrame({f'{w}:{sc}': rep(g) for (w, sc), g in d.groupby(['w', 'sc'])}).T[['n', 'miss_rate', 'mean_p', 'brier_skill', 'slope', 'citl', 'prec_at_05', 'recall_at_05', 'auc']].round(3).to_string(), '\n')
    print('## B. Sensitivity of the pooled paired tests (unit = seed, equal scenario weights, 43 seeds)\n')
    c = pd.read_csv(P + '/docs/25_val10_cells.csv'); rng = np.random.default_rng(0)
    for col in ['gain_rnd', 'gain_lt', 'gain_po']:
        v = c.groupby('seed')[col].mean().values * 100; n = len(v); m = v.mean()
        sg = rng.choice([-1, 1], size=(20000, n)); perm = (np.abs((sg * v).mean(1)) >= abs(m) - 1e-12).mean()
        print(f'{col}: n={n} mean={m:+.2f}pp sd={v.std(ddof=1):.2f} skew={stats.skew(v):+.2f} | sign-flip p={perm:.4f} (floor 1/20000) | paired t p={stats.ttest_1samp(v, 0).pvalue:.1e} | Wilcoxon p={stats.wilcoxon(v).pvalue:.1e} | seeds>0: {(v > 0).sum()}/{n}')
hdr = ('# docs/27 Post-review checks on stored VAL10 results\n\nPost-hoc, descriptive; written after the confirmatory result was known; nothing re-simulated; the frozen E1 and all frozen files are unchanged. '
       'Script: `tools/post_review_checks.py`. Label for A: the primary packet of an eligible message missed the 2 s deadline in the same LT+E1 run (primary arrival is logged even when a copy was sent). '
       'A copy adds load, so the label is not strictly intervention-free.\n\n')
open(os.path.join(P, 'docs', '27_post_review_checks.md'), 'w').write(hdr + buf.getvalue() + '\n')
print(buf.getvalue())
