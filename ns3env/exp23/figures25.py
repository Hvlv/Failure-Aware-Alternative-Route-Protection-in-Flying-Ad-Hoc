"""Figures for the final validation (docs/25).  Reads only stored/derived outputs; changes nothing in the experiment.
  Fig 1  per-scenario and pooled difference in timely share, LT+E1 minus {matched random, LT, primary_only}  (docs/25_val10_cells.csv; unadjusted bootstrap 95% CI, 10,000 resamples, fixed seed)
  Fig 2  E1 as a failure detector, per scenario (docs/25_val10_mechanism.csv): precision of extra copies vs random, recall of eligible misses, no-backup share
  Fig 3  planned power vs N for the three confirmatory contrasts (docs/25_power.json)
  Fig 4  (only if the raw run directory is present) pooled timely share vs copies per message for all strategies
Usage: python figures25.py [out_dir] [run_dir]"""
import sys, os, json, csv, glob, collections
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'figures', 'final25'); os.makedirs(OUT, exist_ok=True)
RUN = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'runs', 'ns3_25_val10')
plt.rcParams.update({'font.size': 9, 'axes.labelsize': 9, 'axes.titlesize': 9, 'legend.fontsize': 8, 'xtick.labelsize': 8, 'ytick.labelsize': 8, 'axes.spines.top': False, 'axes.spines.right': False, 'savefig.dpi': 200, 'savefig.bbox': 'tight'})
SC = [('mf24', 'base'), ('mf24', 'zone8'), ('mf24', 'hm'), ('mf24', 'hl1'), ('mf24', 'nohello'), ('mf96', 'base'), ('mf144', 'base')]
LAB = ['mf24 base', 'mf24 zone8', 'mf24 hm', 'mf24 hl1', 'mf24 nohello', 'mf96 base', 'mf144 base']
COL = {'rnd': '#0072B2', 'lt': '#D55E00', 'po': '#555555'}
cells = list(csv.DictReader(open(os.path.join(ROOT, 'docs', '25_val10_cells.csv'))))
rng = np.random.default_rng(20251219)
def boot(x, B=10000):
    x = np.asarray(x); m = x[rng.integers(0, len(x), (B, len(x)))].mean(1); return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)
# ---- Fig 1
fig, ax = plt.subplots(figsize=(7.2, 4.4))
seeds = sorted({int(c['seed']) for c in cells})
per = {(c['w'], c['sc'], int(c['seed'])): c for c in cells}
rows = []; ys = []
series = [('gain_rnd', 'matched random trigger', 'rnd', -0.25), ('gain_lt', 'LT', 'lt', 0.0), ('gain_po', 'primary_only', 'po', 0.25)]
for gi, (col, name, ck, off) in enumerate(series):
    for i, (w, sc) in enumerate(SC):
        v = [float(per[(w, sc, s)][col]) for s in seeds]; m, lo, hi = boot(v) ; y = len(SC) - i + off - 0.0 + 1
        ax.errorbar(100 * m, y, xerr=[[100 * (m - lo)], [100 * (hi - m)]], fmt='o', color=COL[ck], ms=4, lw=1.2, label=name if i == 0 else None)
    pv = [np.mean([float(per[(w, sc, s)][col]) for (w, sc) in SC]) for s in seeds]; m, lo, hi = boot(pv)
    ax.errorbar(100 * m, 0 + off, xerr=[[100 * (m - lo)], [100 * (hi - m)]], fmt='D', color=COL[ck], ms=5, lw=1.8)
ax.axvline(0, color='k', lw=0.8)
ax.set_yticks([0] + [len(SC) - i + 1 for i in range(len(SC))]); ax.set_yticklabels(['pooled (7 scenarios)'] + LAB)
ax.set_xlabel('difference in share of messages delivered within 2 s, LT+E1 minus comparator (percentage points)')
ax.set_title('LT+E1 against three comparators, 43 seeds (bars: unadjusted bootstrap 95% CI)'); ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.14), ncol=3, frameon=False)
fig.savefig(os.path.join(OUT, 'fig1_gain_by_scenario.png')); plt.close(fig)
# ---- Fig 2
mech = list(csv.DictReader(open(os.path.join(ROOT, 'docs', '25_val10_mechanism.csv'))))
get = lambda st, key: [float(next(r for r in mech if r['strategy'] == st and r['scenario'] == f'{w}_{s}')[key]) for (w, s) in SC]
fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.2), sharey=False)
x = np.arange(len(SC)); wd = 0.38
ax[0].bar(x - wd / 2, get('lt23:E1@0.5', 'precision'), wd, color='#0072B2', label='E1 extra copies'); ax[0].bar(x + wd / 2, get('RND', 'precision'), wd, color='#999999', label='random extra copies')
ax[0].set_ylim(0, 1.3); ax[0].set_yticks([0, .2, .4, .6, .8, 1.0]); ax[0].set_ylabel('share of extra copies whose primary missed'); ax[0].set_xticks(x); ax[0].set_xticklabels(LAB, rotation=60, ha='right'); ax[0].legend(frameon=False, loc='upper left')
ax[1].bar(x - wd / 2, get('lt23:E1@0.5', 'recall_avail'), wd, color='#0072B2', label='recall of misses with a feasible backup'); ax[1].bar(x + wd / 2, get('lt23:E1@0.5', 'nobackup'), wd, color='#CC79A7', label='misses with no feasible backup')
ax[1].set_ylim(0, 1.3); ax[1].set_yticks([0, .2, .4, .6, .8, 1.0]); ax[1].set_ylabel('share of primary misses'); ax[1].set_xticks(x); ax[1].set_xticklabels(LAB, rotation=60, ha='right'); ax[1].legend(frameon=False, loc='upper left')
fig.tight_layout(); fig.savefig(os.path.join(OUT, 'fig2_e1_mechanism.png')); plt.close(fig)
# ---- Fig 3
pw = json.load(open(os.path.join(ROOT, 'docs', '25_power.json')))
fig, ax = plt.subplots(figsize=(3.6, 2.9))
from math import erf, sqrt
def Phi(z): return 0.5 * (1 + erf(z / sqrt(2)))
zc = 2.394   # two-sided alpha 0.05/3 (normal approximation)
for name, key, c in (('vs matched random', 'RND', '#0072B2'), ('vs LT', 'LT', '#D55E00'), ('vs better_single', 'BS', '#009E73')):
    sd = {r[0]: r[3] for r in pw['rows']}[key]; N = np.arange(10, 101); ax.plot(N, [Phi(0.02 / (sd / sqrt(n)) - zc) for n in N], color=c, label=name)
ax.axvline(43, color='k', ls=':', lw=1); ax.axhline(0.8, color='#999999', lw=0.8); ax.set_xlabel('number of seeds N'); ax.set_ylabel('power for a 2-point effect'); ax.legend(frameon=False, loc='lower right'); ax.set_ylim(0, 1.02)
ax.set_title('Planning SD (80% upper bound); N = 43 used'); fig.savefig(os.path.join(OUT, 'fig3_power.png')); plt.close(fig)
# ---- Fig 4 (raw data only)
if glob.glob(os.path.join(RUN, 'w*.jsonl')):
    acc = collections.defaultdict(lambda: [[], []])
    per_seed = collections.defaultdict(dict)
    for f in glob.glob(os.path.join(RUN, 'w*.jsonl')):
        for ln in open(f):
            o = json.loads(ln); s = o['summary']; st = 'RND' if s['strategy'].startswith('lt23:RND@') else s['strategy']; r = o['rows']
            per_seed[(s['workload'], s['scenario'], s['seed'])][st] = (sum(bool(x['timely_2s']) for x in r) / len(r), sum(bool(x['copy']) for x in r) / len(r))
    names = {'primary_only': 'primary_only', 'lifetime_rule': 'LT', 'lt23:E1@0.5': 'LT+E1', 'RND': 'matched random', 'better_single': 'better_single', 'always_copy': 'always_copy', 'no_shared_relays': 'no_shared_relays', 'spatial_sep': 'spatial_sep'}
    OFF = {'better_single': (-6, 9), 'LT': (-24, -13), 'spatial_sep': (8, -9), 'no_shared_relays': (8, 2), 'matched random': (7, 5), 'LT+E1': (7, 4)}
    fig, ax = plt.subplots(figsize=(4.8, 3.5))
    for st, nm in names.items():
        t = []; cpy = []
        for (w, sc) in SC:
            v = [d[st] for (ww, ss, sd), d in per_seed.items() if (ww, ss) == (w, sc) and st in d]
            if v: t.append(np.mean([a for a, _ in v])); cpy.append(np.mean([b for _, b in v]))
        if len(t) == len(SC):
            hl = nm == 'LT+E1'; ax.scatter(np.mean(cpy), 100 * np.mean(t), s=60 if hl else 25, color='#D55E00' if hl else '#555555', zorder=3)
            ax.annotate(nm, (np.mean(cpy), 100 * np.mean(t)), textcoords='offset points', xytext=OFF.get(nm, (5, 3)), fontsize=8)
    ax.set_xlabel('copies per message (mean over 7 scenarios)'); ax.set_ylabel('timely share, % (mean over 7 scenarios)'); ax.margins(0.12); ax.text(0.99, 0.02, 'better_single replaces the route: no extra copy', transform=ax.transAxes, ha='right', fontsize=7, color='#555555')
    fig.savefig(os.path.join(OUT, 'fig4_timely_vs_copies.png')); plt.close(fig)
print('figures written to', OUT, sorted(os.listdir(OUT)))
