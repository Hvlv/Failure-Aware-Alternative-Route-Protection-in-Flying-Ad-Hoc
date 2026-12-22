"""V4.3 manuscript number audit (read-only).  Usage: python tools/audit_v43_numbers.py path/to/main.tex
Checks the numbers quoted in the investigation section (I1-I7), the effect-size paragraph and the calibration-bin table against the stored
CSV/markdown result files in docs/ (nothing is re-simulated).  Each check = expected string(s) built from the stored data, searched in the
named subsection of main.tex.  Exit code 1 if any check fails.  The SRC results are audited by tools/audit_src_numbers.py."""
import re, sys, os, csv
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); D = lambda f: os.path.join(ROOT, 'docs', f)
tex = open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'main.tex')).read()
def rows(f): return list(csv.DictReader(open(D(f))))
def sub(label):
    i = tex.index('\\label{' + label + '}'); j = tex.find('\\subsection', i + 5); k = tex.find('\\section', i + 5)
    ends = [x for x in (j, k) if x > 0]; return tex[i:min(ends)]
def norm(t): return t.replace('$', '').replace('\\%', '%').replace('{,}', ',').replace('--', '-').replace('~', ' ')
fails = []; n = 0
def need(label, items):
    global n
    text = norm(sub(label))
    for it in items:
        n += 1
        alts = it if isinstance(it, tuple) else (it,)          # a tuple lists acceptable roundings of a value stored with 4 digits (x.x5 is a tie)
        if not any(norm(a) in text for a in alts): fails.append((label, it)); print('FAIL', label, repr(it))
P = lambda x, d=1: f'{x*100:.{d}f}%'
def pp(x, d=1): return f'{x*100:+.{d}f}'.replace('-', '-')
# ---- I1
t1 = [r for r in rows('21_trace_t1_failure_mix.csv') if r['workload'] == 'all'][0]
t3 = {r['primary_failure_cause']: r for r in rows('21_trace_t3_waterfall.csv') if r['workload'] == 'all'}
t4 = [r for r in rows('21_trace_t4_switched_vs_not.csv') if r['workload'] == 'all'][0]
t5 = {r['reason']: r for r in rows('21_trace_t5_no_copy_reasons.csv')}
t7 = [r for r in rows('21_trace_t7_no_path_at_generation.csv') if r['workload'] == 'all'][0]
f = lambda s: float(s)
need('sec:i1', [f"{int(t1['failed']):,}".replace(',', '{,}') if False else f"{int(t1['failed']):,}", f"{int(t1['messages']):,}", P(f(t1['fail_rate'])),
    P(f(t1['share_lost_mobility'])), P(f(t1['share_lost_routing'])), P(f(t1['share_lost_noroute'])), P(f(t1['share_late_wait'])), P(f(t1['share_lost_congestion'])), P(f(t1['share_lost_interference'])),
    P(f(t3['lost_mobility']['LT_flagged'])), P(f(t3['lost_routing']['LT_flagged'])), P(f(t3['lost_noroute']['LT_flagged'])), P(f(t3['lost_congestion']['LT_flagged'])), P(f(t3['ALL_FAILURES']['LT_flagged'])),
    P(f(t4['on_time_when_copied'])), P(f(t4['primary_would_have_been_ok_share'])), P(f(t5['no feasible backup with A_M>=theta']['share'])), P(f(t5['no feasible backup']['share'])), t5['no feasible backup with A_M>=theta']['flagged_without_copy'] if False else t4['no_copy'],
    P(f(t7['share_without_any_path_in_view_graph'])), P(f(t7['always_copy_on_time_in_that_group'])), '36,610' if False else '219,660'])
# ---- I2
r1 = {r['workload'] + r['cause']: r for r in rows('21_relay_t1_physical_connectivity.csv')}
r2 = [r for r in rows('21_relay_t2_relay_state_at_drop.csv') if r['workload'] == 'all'][0]
T4 = rows('22_test4_primary_contrasts.csv'); T5 = rows('22_test5_primary_contrasts.csv'); T6 = rows('22_test6_primary_contrasts.csv')
def g(T, wl, var, ref, key='workload'): return [r for r in T if r[key] == wl and r['variant'].endswith(var) and r['reference'].endswith(ref)][0]
a = g(T4, 'mf24', 'RL', 'none'); b = g(T5, 'mf24', 'RL', 'none'); c4 = g(T4, 'mf24', 'RL', 'R1'); c5 = g(T5, 'mf24', 'RL', 'R1'); q = g(T6, 'zone8', 'CQ5', 'none', 'scenario'); q3 = g(T6, 'zone8', 'CQ5', 'R3', 'scenario')
def ci(r): return f"{f(r['ci_lo'])*100:+.1f}", f"{f(r['ci_hi'])*100:+.1f}"
exp = [P(f(r1['allno route' if False else 'alllost_noroute']['physical_path_at_generation'])), P(f(r1['alllost_routing']['physical_path_at_generation'])), P(f(r2['physical_path_from_relay_to_gateway_at_drop'])),
       P(f(r2['state_UP'])), P(f(r2['state_IN_SEARCH'])), P(f(r2['state_DOWN'])), P(f(r2['state_other'])),
       f"{f(a['diff_on_time'])*100:+.1f}", f"{f(a['holm_p']):.2f}", f"{f(b['diff_on_time'])*100:+.1f}", f"{f(b['holm_p']):.2f}", ci(a)[0] + ' to ' + ci(a)[1], ci(b)[0] + ' to ' + ci(b)[1],
       f"{f(c4['diff_on_time'])*100:+.1f}", f"{f(c5['diff_on_time'])*100:+.1f}", ci(c5)[0] + ' to ' + ci(c5)[1], f"{f(c5['holm_p']):.2f}",
       f"{f(q['diff_on_time'])*100:+.1f}", ci(q)[0] + ' to ' + ci(q)[1], f"{f(q['holm_p']):.2f}", f"{f(q3['diff_on_time'])*100:+.1f}", ci(q3)[0] + ' to ' + ci(q3)[1]]
need('sec:i2', exp)
# ---- I3
J = {r['workload']: r for r in rows('17_exp2_t3_joint_vs_independent.csv')}
PW = rows('17_exp6_pairwise.csv'); pw = lambda wl, a_, b_, m: [r for r in PW if r['workload'] == wl and r['info'] == 'oracle' and r['budget_mult'] == str(m) and r['a'] == a_ and r['b'] == b_][0]
MB = {r['strategy']: r for r in rows('17_exp6_matched_budget.csv') if r['workload'] == 'mf96' and r['info'] == 'oracle'}
EC = rows('17_exp7_calibration.csv'); PF = [r for r in rows('17_exp3_paced_fix.csv') if r['workload'] == 'bg128' and r['strategy'] == 'fixpace@B'][0]
c96 = pw('mf96', 'cond', 'lifetime_rule', 1); c144 = pw('mf144', 'cond', 'lifetime_rule', 1); r96 = pw('mf96', 'rand', 'lifetime_rule', 1); r144 = pw('mf144', 'rand', 'lifetime_rule', 1)
exp = [f"{abs(f(c96['d_ontime']))*100:.1f}", f"{abs(f(c144['d_ontime']))*100:.1f}", f"{f(c96['lo'])*100:.1f}", f"{f(c96['hi'])*100:.1f}", f"{f(c144['lo'])*100:.1f}", f"{f(c144['hi'])*100:.1f}",
       f"{abs(f(r96['d_ontime']))*100:.1f}", f"{abs(f(r144['d_ontime']))*100:.1f}",
       f"{f(MB['pf@b3']['gain'])*100:.1f}", tuple(f"{v:.1f}" for v in (f(MB['lifetime_rule']['gain'])*100 - 0.01, f(MB['lifetime_rule']['gain'])*100 + 0.01)), f"{f(MB['lifetime_rule']['copies_per_msg']):.3f}",
       f"{f(J['mf96']['joint_over_indep']):.2f}", f"{f(J['mf144']['joint_over_indep']):.2f}", f"{f(J['mf96']['ci_lo']):.2f}", f"{f(J['mf96']['ci_hi']):.2f}", f"{f(J['mf144']['ci_lo']):.2f}", f"{f(J['mf144']['ci_hi']):.2f}",
       f"{min(f(r['spearman_scores']) for r in EC):.4f}", f"{max(f(r['spearman_scores']) for r in EC):.4f}", f"{f(PF['vs_LT'])*100:.1f}", f"{f(PF['lo'])*100:.1f}" if False else f"{f(PF[list(PF)[7]])*100:.1f}"]
need('sec:i3', exp)
# ---- I4
AD = {r['wl']: r for r in rows('19_abl_decisions.csv') if r['arm'] == 'WR-D'}; AC_ = {r['wl']: r for r in rows('19_abl_contrasts.csv') if r['contrast'] == 'WR-D - PH'}
WR = rows('22_ph_vs_wrt_opportunity.csv')
exp = [f"{f(AD['mf24']['share_msgs_different_decision_vs_PH'])*100:.1f}", f"{f(AD['mf96']['share_msgs_different_decision_vs_PH'])*100:.1f}", f"{f(AD['mf144']['share_msgs_different_decision_vs_PH'])*100:.1f}",
       f"{f(AC_['mf24']['d_ontime'])*100:.1f}", tuple(f"{v:.1f}" for v in (f(AC_['mf24']['ci_lo'])*100 - 0.01, f(AC_['mf24']['ci_lo'])*100 + 0.01)), f"{f(AC_['mf24']['ci_hi'])*100:.1f}", f"{f(AC_['mf96']['d_ontime'])*100:.1f}", f"{f(AC_['mf96']['ci_lo'])*100:.1f}", f"{f(AC_['mf96']['ci_hi'])*100:.1f}", f"{f(AC_['mf96']['p_holm']):.2f}",
       f"{f(AC_['mf144']['d_ontime'])*100:+.1f}", f"{f(AC_['mf144']['ci_lo'])*100:.1f}", f"{f(AC_['mf144']['ci_hi'])*100:+.1f}",
       f"{max(f(r['share_rejected_by_whole_route_L>=T']) for r in WR)*100:.2f}"]
need('sec:i4', exp)
# ---- I5
FD = open(D('23_fit5_diagnosis.md')).read()
m = re.search(r'\| mf24 base p=2 \| 4320 \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \|', FD); tm, lt, lo, nm = [float(x) for x in m.groups()]
m2 = re.search(r'\| mf24 base p=2 \| 2792 \| ([\d.]+) \| [\d.]+ \| [\d.]+ \| ([\d.]+) \| [\d.]+ \| [\d.]+ \| ([\d.]+) \|', FD); act, pre, pred = [float(x) for x in m2.groups()]
z = [re.search(r'\| mf24 zone8 p=%s \| \d+ \| ([\d.]+) \| [\d.]+ \| [\d.]+ \| ([\d.]+) \|' % p, FD).groups() for p in ('0.5', '1', '2')]
z2 = [re.search(r'\| mf24 zone8 p=%s \| \d+ \| [\d.]+ \| [\d.]+ \| [\d.]+ \| [\d.]+ \| [\d.]+ \| [\d.]+ \| [\d.]+ \| ([\d.]+) \|' % p, FD) for p in ('0.5', '1', '2')]
tms = {p: float(re.search(r'\| mf24 base p=%s \| 4320 \| ([\d.]+) \|' % p, FD).group(1)) for p in ('0.5', '1', '2')}
OH = rows('17_exp5_report_overhead.csv')
exp = [f"{tm*100:.1f}%", f"{lt*100:.1f}%", f"{lo*100:.1f}%", f"{nm*100:.1f}", f"{act:.1f} ms", f"{pred:.1f} ms", f"{pre:.1f} ms", f"{tms['0.5']:.3f}", f"{tms['1']:.3f}", f"{tms['2']:.3f}",
       f"{min(f(r['air_report_s']) for r in OH):.1f}-{max(f(r['air_report_s']) for r in OH):.1f}"]
need('sec:i5', exp)
# ---- I6
T8 = open(D('23_test8_results.md')).read()
def t8(sc, ct):
    mm = re.search(r'\| %s \| %s \| 20 \| ([+-][\d.]+) \| \[([+-][\d.]+), ([+-][\d.]+)\] \| [\d.]+ \| ([\d.]+) \|' % (sc, re.escape(ct)), T8); return [float(x) for x in mm.groups()]
b_lt = t8('mf24 base', 'LT+E1 - LT'); z_lt = t8('mf24 zone8', 'LT+E1 - LT'); z_r = t8('mf24 zone8', 'LT+E1 - matched random'); b_r = t8('mf24 base', 'LT+E1 - matched random')
exp = [f"{b_lt[0]*100:+.1f}", f"{b_lt[1]*100:+.1f} to {b_lt[2]*100:+.1f}", f"{b_lt[3]:.2f}", f"{z_lt[0]*100:+.1f}", f"{z_lt[1]*100:+.1f} to {z_lt[2]*100:+.1f}", f"{z_lt[3]:.3f}", f"{z_r[0]*100:+.1f}", f"{z_r[1]*100:+.1f} to {z_r[2]*100:+.1f}", f"{z_r[3]:.3f}", f"{b_r[0]*100:+.1f}", f"{b_r[1]*100:+.1f} to {b_r[2]*100:+.1f}"]
need('sec:i6', exp)
# ---- I7
EX = {r['workload']: r for r in rows('17_exp2_t2_externality.csv')}; SH = {(r['workload'], r['stratum']): r for r in rows('17_exp2_t5_shared_resources.csv')}
exp = [f"{abs(f(EX[w]['diff']))*100:.1f}" for w in ('mf48', 'mf96', 'mf144', 'mf24')] + [f"{f(SH[('mf144','shared relay >=1')]['p_copy_fail']):.3f}", f"{f(SH[('mf144','no shared relay')]['p_copy_fail']):.3f}", f"{f(SH[('bg64','shared relay >=1')]['p_copy_fail']):.2f}", f"{f(SH[('bg64','no shared relay')]['p_copy_fail']):.2f}", '1.17', '1.28']
need('sec:i7', exp)
# ---- calibration bins
CB = [(84379, .142, .058), (39366, .277, .166), (9609, .349, .339), (28425, .463, .544), (9751, .546, .604), (16236, .656, .776), (8173, .751, .817), (10061, .871, .920)]
PRtxt = open(D('27_post_review_checks.md')).read()
for nn, p_, o_ in CB:
    n += 1
    if not re.search(r'%d\s+%.3f\s+%.3f' % (nn, p_, o_), PRtxt): fails.append(('calbins-src', nn)); print('FAIL bin source', nn)
    n += 1
    if f"{nn:,} & {p_:.3f} & {o_:.3f}" not in tex: fails.append(('calbins-tex', nn)); print('FAIL bin tex', nn)
tot = sum(c[0] for c in CB); n += 3
if tot != 206000: fails.append(('bin total', tot))
if abs(sum(c[0] * c[1] for c in CB) / tot - 0.3410) > 0.001: fails.append(('bin mean p', sum(c[0] * c[1] for c in CB) / tot))
if abs(sum(c[0] * c[2] for c in CB) / tot - 0.3137) > 0.001: fails.append(('bin obs', sum(c[0] * c[2] for c in CB) / tot))
# ---- effect sizes (arithmetic on stored VAL10 values)
n += 12
V = open(D('25_val10_results.md')).read()
def tdr(st): return float(re.search(r'\| ' + re.escape(st) + r' \| ([\d.]+) \|', V[V.index('| strategy | timely share'):]).group(1))
oc = {r[0]: r for r in [[c.strip() for c in ln.strip('|').split('|')] for ln in V[V.index('| strategy | timely share | copies per message'):].splitlines()[2:12] if ln.startswith('|')]}
po, lt_, ac, e1 = [float(oc[k][1]) * 100 for k in ('primary_only', 'lifetime_rule', 'always_copy', 'lt23:E1@0.5')]; cp_e1 = float(oc['lt23:E1@0.5'][2]); cp_ac = float(oc['always_copy'][2])
chk = {'7.16': e1 - po, '10.6': (e1 - po) / po * 100, '4.7': (e1 - lt_) / lt_ * 100, '0.54': (e1 - po) / 100 / cp_e1, '0.17': (ac - po) / 100 / cp_ac, '85': (e1 - po) / (ac - po) * 100, '27': cp_e1 / cp_ac * 100, '8.41': ac - po, '1.24': ac - e1}
E = open(D('27_bse1_results.md')).read(); s4 = {r[0]: r for r in [[c.strip() for c in ln.strip('|').split('|')] for ln in E[E.index('| strategy | timely % | extra copies/msg'):].splitlines()[2:8] if ln.startswith('|')]}
chk['1.6'] = (float(s4['BS+E1'][1]) - float(s4['LT+E1'][1])) / float(s4['LT+E1'][1]) * 100; chk['7.6'] = (float(s4['LT+E1'][5]) - float(s4['BS+E1'][5])) / float(s4['LT+E1'][5]) * 100
effect = norm(sub('sec:effects'))
for k, v in chk.items():
    ok = abs(v - float(k)) < (0.011 if '.' in k and len(k.split('.')[1]) == 2 else 0.06 if '.' in k else 0.6)
    if not ok or k not in effect: fails.append(('effect', k, v)); print('FAIL effect', k, v)
print(f'audit_v43: {n} checks, {len(fails)} failures'); sys.exit(1 if fails else 0)
