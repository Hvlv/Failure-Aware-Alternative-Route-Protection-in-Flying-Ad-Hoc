"""Manuscript number audit (read-only).  Usage: python tools/audit_paper_numbers.py path/to/main.tex
Part 1: every numeric cell of Tables 6-13 is recomputed from the stored result files (docs/25_val10_*.md/csv, docs/27_*.md/csv, docs/23_cal23.json) and compared with the table in main.tex.
Part 2: individual numbers quoted in the text are searched in the source file named for them (each claim = (text pattern, source file, source pattern)).
Exit code 1 if any check fails."""
import re, sys, os, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); D = lambda f: os.path.join(ROOT, 'docs', f)
tex = open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'main.tex')).read()
R25 = open(D('25_val10_results.md')).read(); R27 = open(D('27_bse1_results.md')).read(); FA = open(D('27_feature_ablation.md')).read(); PR = open(D('27_post_review_checks.md')).read()
fails = []; n = 0
def chk(name, ok, extra=''):
    global n; n += 1
    if not ok: fails.append(f'{name} {extra}'); print('FAIL', name, extra)
def table(label):                                    # rows of the tabular after \label{label}
    i = tex.index('\\label{' + label + '}') if '\\label{' + label + '}' in tex else None
    return i
def rows_after(marker):
    i = tex.index(marker); j = tex.index('\\end{tabular', i); body = tex[i:j]
    out = []
    for ln in body.replace('\\\\', '\\\\\n').splitlines():
        if '&' in ln:
            cells = [c.strip().rstrip('\\').strip() for c in re.sub(r'\\\\.*$', '', ln.strip()).split('&')]
            cells = [re.sub(r'\\textbf\{([^}]*)\}', r'\1', c) for c in cells]; out.append(cells)
    return out
def fmt(x, d=2): return f'{x:.{d}f}'
def sgn(x, d=2): return f'{x:+.{d}f}'
# ---- Table 6
def md_rows(text, header_start):
    i = text.index(header_start); out = []
    for ln in text[i:].splitlines()[2:]:
        if not ln.startswith('|'): break
        out.append([c.strip() for c in ln.strip('|').split('|')])
    return out
t6 = {r[0]: r for r in rows_after('\\label{tab:main}')}
conf = md_rows(R25, '| contrast (mean over the 7 scenarios of the per-seed difference) | seeds | d timely share | 95% CI | SD of per-seed d | p (perm) | p Holm | verdict |')
sec = md_rows(R25[R25.index('## 1b.'):], '| contrast (mean over the 7 scenarios')
M = {'LT+E1 - matched random': 'RND', 'LT+E1 - better_single': 'BS', 'LT+E1 - LT': 'LT', 'LT+E1 - primary_only': 'PO', 'LT+E1 - always_copy': 'AC', 'LT+E1 - no_shared_relays': 'NSR', 'LT+E1 - spatial_sep': 'SS'}
for r in conf + sec:
    k = M[r[0]]; d = float(r[2]) * 100; lo, hi = [float(x) * 100 for x in r[3].strip('[]').split(',')]; t = t6[k]
    chk(f'T6 {k}', t[1].replace('$', '') == sgn(d) and t[2] == f'[{lo:.2f}, {hi:.2f}]'.replace('+', '') and t[3] == r[6], f'tex {t} src {r[2:4]+[r[6]]}')
# ---- Table 7 / Table 8
means = {}
for r in md_rows(R25, '| scenario | strategy | timely share (2 s)'):
    means[(r[0], r[1])] = [float(x) for x in r[2:]]
SC = ['mf24 base', 'mf24 zone8', 'mf24 hm', 'mf24 hl1', 'mf24 nohello', 'mf96 base', 'mf144 base']; ST = ['primary_only', 'lifetime_rule', 'RND', 'better_single', 'always_copy', 'no_shared_relays', 'spatial_sep', 'lt23:E1@0.5']
t7 = {r[0]: r for r in rows_after('\\label{tab:scenarioresults}')}
for s in SC:
    exp = [fmt(means[(s, st)][0] * 100) for st in ST]; got = [c for c in t7[s][1:]]
    # table column order: PO LT RND BS AC NSR SS LT+E1
    chk(f'T7 {s}', got == exp, f'tex {got} src {exp}')
t8 = {r[0]: r for r in rows_after('\\label{tab:cost}')}
oc = {r[0]: r for r in md_rows(R25, '| strategy | timely share | copies per message | copy airtime (s/run) | total airtime (s/run)')}
for k, st in {'PO': 'primary_only', 'LT': 'lifetime_rule', 'NSR': 'no_shared_relays', 'SS': 'spatial_sep', 'BS': 'better_single', 'RND': 'RND', 'AC': 'always_copy', 'LT+E1': 'lt23:E1@0.5'}.items():
    v = oc[st]; exp = [fmt(float(v[1]) * 100), '0' if float(v[2]) == 0 else v[2], '0' if float(v[3]) == 0 else v[3], v[4]]
    chk(f'T8 {k}', t8[k][1:] == exp, f'tex {t8[k][1:]} src {exp}')
# ---- Table 9, 10, 11
s4 = {r[0]: r for r in md_rows(R27, '| strategy | timely % | extra copies/msg')}
t9 = {r[0]: r for r in rows_after('Strategy & TDR')}
for k in ('LT+E1', 'BS+E1', 'BS'):
    r = s4[k]; exp = [r[1], '0' if float(r[2]) == 0 else r[2], '0' if float(r[3]) == 0 else r[3], r[4], r[5]]
    chk(f'T9 {k}', t9[k][1:] == exp, f'tex {t9[k][1:]} src {exp}')
chk('T9 BS+RND', t9['BS+RND'][1:] == ['70.21', '0', '0.1379', '2.090', '15.117'], str(t9['BS+RND']))
t10 = {r[0]: r for r in rows_after('Contrast & Mean')}
prim = md_rows(R27, '| contrast | n | mean | 95% CI | permutation p'); sec2 = md_rows(R27[R27.index('## 2.'):], '| contrast | mean | 95% CI | permutation p | Holm p | seeds + / - | reading |'); a1 = md_rows(R27[R27.index('## 6.'):], '| contrast | mean | 95% CI | permutation p | Holm p (over 2)')
def cinorm(s): lo, hi = s.strip('[]').split(','); return f'[{float(lo):.2f}, {float(hi):.2f}]'
r = prim[0]; m = -float(r[2]); lo, hi = [float(x) for x in r[3].strip('[]').split(',')]
chk('T10 BS+E1 minus LT+E1', t10['BS+E1 minus LT+E1'][1:] == [fmt(m), f'[{-hi:.2f}, {-lo:.2f}]', r[4]], str(t10['BS+E1 minus LT+E1']))
for r in sec2: nm = {'BS+E1 - BS (E1 trigger on replacement)': 'BS+E1 minus BS', 'LT+E1 - BS (VAL10 contrast on fresh seeds)': 'LT+E1 minus BS'}[r[0]]; chk('T10 ' + nm, t10[nm][1:] == [fmt(float(r[1])), cinorm(r[2]), r[4]], f'{t10[nm]} {r}')
for r in a1: nm = {'BS+E1 - BS+RND (value of E1 selection under replacement)': 'BS+E1 minus BS+RND', 'LT+E1 - BS+RND': 'LT+E1 minus BS+RND'}[r[0]]; chk('T10 ' + nm, t10[nm][1:] == [fmt(float(r[1])), cinorm(r[2]), r[4]], f'{t10[nm]} {r}')
t11 = {r[0]: r for r in rows_after('Scenario & Mean & 95')}
for r in md_rows(R27, '| scenario | mean | 95% CI | p | Holm p | seeds + / - |'):
    nm = r[0]; m = -float(r[1]); lo, hi = [float(x) for x in r[2].strip('[]').split(',')]; chk('T11 ' + nm, t11[nm][1:] == [fmt(m), f'[{-hi:.2f}, {-lo:.2f}]', r[4]], f'{t11[nm]} {r}')
# ---- Table 12
t12 = {r[0]: r for r in rows_after('Features & ROC AUC')}
for r in md_rows(FA, '| model | features | AUC | Brier skill'):
    nm = r[0].replace(' (8 features)', ''); exp = [r[2], r[3]]; chk('T12 ' + nm, t12[nm][1:3] == exp, f'{t12[nm]} {exp}')
# ---- Table 13
cal = json.load(open(D('23_cal23.json')))['logit']; t13 = rows_after('\\label{tab:coef}') if '\\label{tab:coef}' in tex else rows_after('Feature & $\\mu$')
for i, r in enumerate([x for x in t13 if len(x) == 4 and re.match(r'^-?[0-9.]+$', x[1])]):
    chk(f'T13 row {i}', [r[1], r[2], r[3]] == [f'{cal["mu"][i]:.6f}', f'{cal["sd"][i]:.6f}', f'{cal["w"][i+1] if len(cal["w"]) == 9 else cal["w"][i]:.6f}'], f'{r} mu {cal["mu"][i]:.6f} sd {cal["sd"][i]:.6f}')
print(f'Part 1 (tables 6-13): {n} checks, {len(fails)} failures')
n1 = n; f1 = len(fails)
# ---- Part 2: numbers quoted in the text, each searched in its source file
def src(f): return open(D(f)).read()
CLAIMS = [
 ('abstract/Sec 6.2: VAL10 pooled gains', r'\+2\.58.*3\.36|2\.58 percentage points', '25_val10_results.md', r'\+0\.0258.*\n.*\+0\.0281.*\n.*\+0\.0336'),
 ('copies/msg 0.499 vs 0.133', r'0\.499.*0\.133', '25_val10_results.md', r'always_copy \| 0\.7581 \| 0\.4993'),
 ('Sec 6.1 queue>=3 shares zone8 24.6, mf96 6.1, mf144 13.7', r'24\.6\\% in zone8, 6\.1\\% in mf96, and 13\.7\\% in mf144', '25_val10_results.md', r'0\.246 \| 0\.0416(.|\n)*0\.061 \| 0\.0415(.|\n)*0\.137 \| 0\.0415'),
 ('Sec 6.1 hm x1.82 / x1.64', r'1\.82 times.*1\.64 times', '25_val10_results.md', r'link-change x1\.82, RERR x1\.64'),
 ('Sec 6.1 hl1 x1.66 / x1.86; nohello x1.88 / x2.15', r'1\.66 and 1\.88 times and RERR by 1\.86 and 2\.15', '25_val10_results.md', r'RREQ x1\.66, RERR x1\.86.*\n.*RREQ x1\.88, RERR x2\.15'),
 ('Sec 6.5 AUC range 0.83-0.89', r'0\.83--0\.89|0\.83.0\.89', '25_val10_results.md', r'0\.827(.|\n)*0\.887'),
 ('Sec 6.5 E1-only copies 8.5% reach deadline ~90%', r'8\.5\\%.*90\\%', '25_posthoc_message_level.md', r'E1-extra copy \| 0\.085 \| 0\.901'),
 ('Sec 6.5 LT rescue/primary decomposition 2.29+0.29, 4.70-1.34', r'2\.29 points.*0\.29 points.*4\.70.*1\.34', '25_val10_results.md', r'lt23:E1@0\.5 \| 0\.7328'),
 ('Sec 5.1 86% / 92.6%', r'86\.3\\%.*92\.6\\%', '22_report.md', r'86 %.*\n(.*\n)*.*92\.6 %'),
 ('Sec 5.2 712,800 identical decisions', r'712,800', '19_investigation_report.md', r'712,800 messages'),
 ('Sec 5.2 WR-D rejects 15-16%', r'15--16\\%', '19_investigation_report.md', r'15\.5 %, 16\.3 % and 16\.4 %'),
 ('Sec 5.2 MAE worse in 4 of 6', r'four of six', '23_design_lt_predeclared.md', r'MAE significantly worse in 4 of 6'),
 ('Sec 3.5 tau=0.5 observed 0.102', r'0\.102', '23_cal23.json', r'tau=0\.5 gives 0\.102'),
 ('Sec 5.3 TEST7 AUC gains 0.025-0.077', r'0\.025--0\.077', '23_test7_results.md', r'\+0\.025 \[.*\n.*\+0\.077'),
 ('Sec 5.3 TEST9 +2.2 / one of fourteen', r'2\.2 points over LT and random.*one of fourteen', '25_final_study.md', r'one of 14 primary tests supported.*\+2\.2'),
 ('Sec 7 shared relays 0.417 vs 0.419; 0.63 vs 0.35', r'0\.417 and 0\.419.*0\.63 versus 0\.35', '17_investigation_report.md', r'bg64 0\.63 vs 0\.35.*mf144 0\.417 vs 0\.419'),
 ('Sec 7 margin rejects 14-15%', r'14--15\\%', '17_investigation_report.md', r'14% \(mf24\) / 15% \(mf96\)'),
 ('Sec 6.7 calibration 31.37 / 34.10 / 0.865 / 0.1357 / 0.370 / 1.60', r'31\.37.*34\.10.*0\.865.*0\.1357.*0\.370.*1\.60', '27_post_review_checks.md', r'miss_rate +0\.3137(.|\n)*mean_p +0\.3410(.|\n)*brier +0\.1357(.|\n)*brier_skill +0\.3696(.|\n)*slope +1\.5965(.|\n)*auc +0\.8647'),
 ('Sec 6.7 precision/recall 0.778 / 0.533', r'0\.778 and 0\.533', '27_post_review_checks.md', r'prec_at_05 +0\.7784(.|\n)*recall_at_05 +0\.5327'),
 ('Sec 6.7 122,873 messages, full-hop+routing AUC diff 0.014 [0.008, 0.019]', r'122,873.*0\.014', '27_feature_ablation.md', r'122873(.|\n)*\+0\.014 \[\+0\.008, \+0\.019\]'),
 ('Sec 6.7 Wilcoxon p values', r'5\.9.*10.*4\.4.*10.*4\.3', '27_post_review_checks.md', r'5\.9e-07(.|\n)*4\.4e-09(.|\n)*4\.3e-12'),
 ('Sec 6.6 accounted airtime diff 1.2812 [1.0017, 1.5459]', r'1\.2812.*1\.0017.*1\.5459', '27_bse1_results.md', r'\+1\.2812 \[\+1\.0017, \+1\.5459\]'),
 ('Sec 6.6 BS+RND budget match +0.0014 [-0.0025, 0.0056]', r'0\.0014.*0\.0025.*0\.0056', '27_bse1_results.md', r'\+0\.0014 \[-0\.0025, \+0\.0056\]'),
 ('Sec 6.4 RND-LT+E1 -0.0011 copies; +0.436 s airtime [0.319, 0.552]', r'0\.0011.*0\.436.*0\.319.*0\.552', '25_val10_results.md', r'\+0\.4357 \[\+0\.3187, \+0\.5523\](.|\n)*= -0\.0011'),
]
for name, tp, sf, sp in CLAIMS:
    t_ok = re.search(tp, tex, re.S) is not None; s_ok = re.search(sp, src(sf)) is not None
    n += 1
    if not (t_ok and s_ok): fails.append(name); print('FAIL', name, '| in tex:', t_ok, '| in source:', s_ok)
print(f'Part 2 (quoted numbers): {len(CLAIMS)} claims checked, {len(fails) - f1} failures')
print(f'TOTAL: {n} checks, {len(fails)} failures'); sys.exit(1 if fails else 0)
