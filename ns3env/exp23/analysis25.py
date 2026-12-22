"""docs/25 VAL10 analysis (pre-declared in docs/25_design_predeclared.md); identical machinery to analysis24 plus pooled confirmatory family and overhead tables.  env A25_RUN / A25_OUT select data and output prefix.
Unit = seed; paired sign-flip permutation (20,000), paired bootstrap 95% CI (10,000), Holm within family.
Outputs: docs/24_results.md and docs/24_*.csv.  Nothing here changes any strategy or threshold."""
import os, sys, json, glob, collections, csv, gzip
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, '..'))
import causes as C
RUN = os.environ.get('A25_RUN', os.path.join(H, '..', '..', 'runs', 'ns3_25_val10')); DOCS = os.path.join(H, '..', '..', 'docs'); OUTP = os.environ.get('A25_OUT', '25_val10')
E1 = 'lt23:E1@0.5'; LT = 'lifetime_rule'; PO = 'primary_only'; AC = 'always_copy'; NSR = 'no_shared_relays'; SS = 'spatial_sep'; BS = 'better_single'
SCEN = [('mf24', 'base'), ('mf24', 'zone8'), ('mf24', 'hm'), ('mf24', 'hl1'), ('mf24', 'nohello'), ('mf96', 'base'), ('mf144', 'base')]
rng = np.random.default_rng(24)
def perm_p(d, n=20000):
    d = np.asarray(d, float); obs = abs(d.mean()); sg = rng.choice([-1, 1], size=(n, len(d))); return float(((np.abs((sg * d).mean(1)) >= obs - 1e-15).sum() + 1) / (n + 1))
def boot_ci(d, n=10000):
    d = np.asarray(d, float); b = rng.choice(d, size=(n, len(d))).mean(1); return float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))
def holm(ps):
    idx = np.argsort(ps); m = len(ps); out = [None] * m; run = 0.0
    for r, i in enumerate(idx): run = max(run, (m - r) * ps[i]); out[i] = min(1.0, run)
    return out
def wilson(k, n, z=1.96):
    if n == 0: return (float('nan'),) * 3
    p = k / n; den = 1 + z * z / n; c = (p + z * z / (2 * n)) / den; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den; return p, c - h, c + h
def sname(st): return 'RND' if st.startswith('lt23:RND@') else st
# ------------------------------------------------------------------ load
_NEED = ('gen', 'msg', 'copy', 'extra_trig', 'elig', 'primary_arrival', 'extra_arrival', 'timely_2s', 'qTrue', 'pmiss')
D = {}; ROWS = {}
for f in sorted(glob.glob(os.path.join(RUN, 'w*.jsonl'))):
    for ln in open(f):
        o = json.loads(ln); s = o['summary']; rows = o['rows']; st = sname(s['strategy']); key = (s['workload'], s['scenario'], st, s['seed'])
        n = len(rows); tim = float(np.mean([bool(r['timely_2s']) for r in rows]))
        air_tot = sum(s.get(k, 0.0) for k in ('air_primary', 'air_aodv', 'air_arp', 'air_copy', 'air_report', 'air_macctl', 'air_other'))
        D[key] = dict(tim=tim, cop=sum(1 for r in rows if r['copy']) / n, n=n, air_copy=s.get('air_copy', 0.0), air_tot=air_tot, rreq=s['aodv_rreq'], rerr=s['aodv_rerr'],
                      tx_copy=s.get('tx_copy', 0), extra=sum(1 for r in rows if r.get('extra_trig')) / n, strategy_full=s['strategy'])
        ROWS[key] = [{k: r.get(k) for k in _NEED} for r in rows]       # keep only the fields used below (memory)
def vec(w, sc, st, k): return {kk[3]: v[k] for kk, v in D.items() if kk[:3] == (w, sc, st)}
def paired(a, b):
    ss = sorted(set(a) & set(b)); return np.array([a[s] - b[s] for s in ss])
L = []
def add(*x): L.extend(x)
add('# docs/25 VAL10 final validation of LT+E1 (fixed N, seven scenarios, fresh seeds)', '',
    'Design pre-declared in `docs/25_design_predeclared.md` (frozen before any run; hashes in `docs/25_freeze_manifest.json`). Seeds 5301-5343 (fresh, N fixed by power analysis). LT+E1 = frozen LT + frozen E1 (tau 0.5), unchanged. RND = random extra copy with probability set per seed and scenario from the realised LT+E1 extra-copy rate of that seed.', '')
nseeds = {(w, sc): sorted(set(len(vec(w, sc, st, 'tim')) for st in (PO, LT, E1, AC, NSR, SS, BS, 'RND'))) for (w, sc) in SCEN}
add('Seeds per cell (min/max over strategies): ' + '; '.join(f'{w} {sc}: {v}' for (w, sc), v in zip(SCEN, nseeds.values())), '')
# ------------------------------------------------------------------ 1. means
add('## 1. Means over seeds', '', '| scenario | strategy | timely share (2 s) | copies per message | extra-trigger copies per message | copy airtime (s/run) | total airtime (s/run) |', '|---|---|---|---|---|---|---|')
for (w, sc) in SCEN:
    for st in (PO, LT, E1, 'RND', AC, NSR, SS, BS):
        v = vec(w, sc, st, 'tim')
        if v: add(f"| {w} {sc} | {st} | {np.mean(list(v.values())):.4f} | {np.mean(list(vec(w,sc,st,'cop').values())):.4f} | {np.mean(list(vec(w,sc,st,'extra').values())):.4f} | {np.mean(list(vec(w,sc,st,'air_copy').values())):.2f} | {np.mean(list(vec(w,sc,st,'air_tot').values())):.1f} |")
# realised budget match E1 vs RND
add('', '### Realised copy budget: LT+E1 versus RND (per scenario, mean over seeds)', '', '| scenario | LT+E1 copies/msg | RND copies/msg | difference (RND - E1) | seeds with |difference| > 0.01 |', '|---|---|---|---|---|')
for (w, sc) in SCEN:
    a = vec(w, sc, E1, 'cop'); b = vec(w, sc, 'RND', 'cop'); d = paired(b, a)
    if len(d): add(f"| {w} {sc} | {np.mean(list(a.values())):.4f} | {np.mean(list(b.values())):.4f} | {d.mean():+.4f} | {int((np.abs(d) > 0.01).sum())}/{len(d)} |")
# ------------------------------------------------------------------ 2/3/4 statistics
res_all = {}
def fam(title, pairs, tag):
    res = []
    for (w, sc) in SCEN:
        for (a, b, nm) in pairs:
            d = paired(vec(w, sc, a, 'tim'), vec(w, sc, b, 'tim'))
            if len(d) < 5: continue
            dc = paired(vec(w, sc, a, 'cop'), vec(w, sc, b, 'cop')); res.append(dict(w=w, sc=sc, nm=nm, n=len(d), d=float(d.mean()), ci=boot_ci(d), p=perm_p(d), dc=float(dc.mean()), ds=d))
    if not res: return
    hs = holm([r['p'] for r in res]); [r.__setitem__('ph', h) for r, h in zip(res, hs)]
    add('', f'## {title}', '', '| scenario | contrast (A - B) | seeds | d timely share | 95% CI | p (perm) | p Holm | d copies/msg | verdict |', '|---|---|---|---|---|---|---|---|---|')
    for r in res:
        v = 'SUPPORTED (better)' if (r['ph'] < 0.05 and r['ci'][0] > 0) else ('SIGNIFICANTLY WORSE' if (r['ph'] < 0.05 and r['ci'][1] < 0) else 'not supported / inconclusive')
        add(f"| {r['w']} {r['sc']} | {r['nm']} | {r['n']} | {r['d']:+.4f} | [{r['ci'][0]:+.4f}, {r['ci'][1]:+.4f}] | {r['p']:.4f} | {r['ph']:.4f} | {r['dc']:+.4f} | {v} |")
    res_all[tag] = res
def pooled_vec(a, b, key='tim'):
    per = []
    for (w, sc) in SCEN:
        d = vec(w, sc, a, key); e = vec(w, sc, b, key); per.append({s: d[s] - e[s] for s in set(d) & set(e)})
    if not all(per): return None
    common = sorted(set.intersection(*[set(x) for x in per])); return np.array([np.mean([x[s] for x in per]) for s in common])
def pooled_family(title, pairs):
    res = []
    for (a, b, nm) in pairs:
        d = pooled_vec(a, b)
        if d is None or len(d) < 5: continue
        res.append(dict(nm=nm, n=len(d), d=float(d.mean()), ci=boot_ci(d), p=perm_p(d), sd=float(d.std(ddof=1)), npos=None))
    if not res: return
    hs = holm([r['p'] for r in res]); [r.__setitem__('ph', h) for r, h in zip(res, hs)]
    add('', f'## {title}', '', '| contrast (mean over the 7 scenarios of the per-seed difference) | seeds | d timely share | 95% CI | SD of per-seed d | p (perm) | p Holm | verdict |', '|---|---|---|---|---|---|---|---|')
    for r in res:
        v = 'SUPPORTED (better)' if (r['ph'] < 0.05 and r['ci'][0] > 0) else ('SIGNIFICANTLY WORSE' if (r['ph'] < 0.05 and r['ci'][1] < 0) else 'not supported / inconclusive')
        add(f"| {r['nm']} | {r['n']} | {r['d']:+.4f} | [{r['ci'][0]:+.4f}, {r['ci'][1]:+.4f}] | {r['sd']:.4f} | {r['p']:.4f} | {r['ph']:.4f} | {v} |")
pooled_family('1. CONFIRMATORY family (Holm over 3): pooled over all seven scenarios, including hl1', [(E1, 'RND', 'LT+E1 - matched random'), (E1, BS, 'LT+E1 - better_single'), (E1, LT, 'LT+E1 - LT')])
pooled_family('1b. SECONDARY pooled family (Holm over 4)', [(E1, PO, 'LT+E1 - primary_only'), (E1, AC, 'LT+E1 - always_copy'), (E1, NSR, 'LT+E1 - no_shared_relays'), (E1, SS, 'LT+E1 - spatial_sep')])
add('', '### Sign consistency across the seven scenarios (per-scenario mean difference > 0)', '', '| contrast | scenarios with d > 0 (of 7) | scenarios (d in points) |', '|---|---|---|')
for (a, b, nm) in [(E1, 'RND', 'LT+E1 - random'), (E1, BS, 'LT+E1 - BS'), (E1, LT, 'LT+E1 - LT')]:
    ds_ = []
    for (w, sc) in SCEN:
        d = paired(vec(w, sc, a, 'tim'), vec(w, sc, b, 'tim')); ds_.append(d.mean() if len(d) else float('nan'))
    add(f"| {nm} | {sum(1 for x in ds_ if x > 0)} | " + '; '.join(f"{w}-{sc} {x*100:+.1f}" for (w, sc), x in zip(SCEN, ds_)) + ' |')
# ---- overhead
add('', '## 1c. Replication overhead (pooled over the seven scenarios; per-seed mean over scenarios)', '', '| strategy | timely share | copies per message | copy airtime (s/run) | total airtime (s/run) |', '|---|---|---|---|---|')
for st in (PO, LT, E1, 'RND', AC, NSR, SS, BS):
    def pm(k):
        per = [np.mean(list(vec(w, sc, st, k).values())) for (w, sc) in SCEN if vec(w, sc, st, k)]; return np.mean(per) if per else float('nan')
    add(f"| {st} | {pm('tim'):.4f} | {pm('cop'):.4f} | {pm('air_copy'):.2f} | {pm('air_tot'):.1f} |")
add('', '| contrast | d copies/msg [95% CI] | d copy airtime s/run [95% CI] | d total airtime s/run [95% CI] | timely gain per +0.01 copies/msg |', '|---|---|---|---|---|')
for (a, b, nm) in [(E1, 'RND', 'LT+E1 - random'), (E1, LT, 'LT+E1 - LT'), (E1, BS, 'LT+E1 - BS'), (E1, AC, 'LT+E1 - AC')]:
    c = pooled_vec(a, b, 'cop'); ac_ = pooled_vec(a, b, 'air_copy'); at = pooled_vec(a, b, 'air_tot'); t = pooled_vec(a, b)
    if c is None: continue
    f = lambda x: f"{x.mean():+.4f} [{boot_ci(x)[0]:+.4f}, {boot_ci(x)[1]:+.4f}]"
    gpc = 'n/a (budget matched by design)' if b == 'RND' else f"{t.mean() / c.mean() * 0.01 * 100:+.2f} points"
    add(f"| {nm} | {f(c)} | {f(ac_)} | {f(at)} | {gpc} |")
bud = pooled_vec('RND', E1, 'cop')
if bud is not None: add('', f"Budget-match criterion (pre-declared): pooled realised copies per message of random minus LT+E1 = {bud.mean():+.4f}; criterion |difference| <= 0.015 -> {'MET' if abs(bud.mean()) <= 0.015 else 'NOT MET'}.")
# ---- per scenario (descriptive)
fam('2. PER-SCENARIO contrasts, all seven scenarios (exploratory; Holm over 21; powered only for large effects)', [(E1, 'RND', 'LT+E1 - matched random'), (E1, BS, 'LT+E1 - better_single'), (E1, LT, 'LT+E1 - LT')], 'perscen')
fam('3. PER-SCENARIO reference contrasts (exploratory; Holm over 28)', [(E1, PO, 'LT+E1 - PO'), (E1, AC, 'LT+E1 - AC'), (E1, NSR, 'LT+E1 - NSR'), (E1, SS, 'LT+E1 - SS')], 'perscen2')
# ------------------------------------------------------------------ 5. scenario verification
def link_change_rate(path, step=0.5):
    ev, P = C.parse(path); ids = sorted(P); t0 = max(P[i][0, 0] for i in ids); t1 = min(P[i][-1, 0] for i in ids)
    ts = np.arange(max(t0, 5.0), t1, step)
    X = {i: np.stack([np.interp(ts, P[i][:, 0], P[i][:, j]) for j in (1, 2, 3)], 1) for i in ids}
    ch = 0; npair = 0
    for a in range(len(ids)):
        for b in range(a + 1, len(ids)):
            up = np.linalg.norm(X[ids[a]] - X[ids[b]], axis=1) <= C.R_DEC; ch += int((up[1:] != up[:-1]).sum()); npair += 1
    return ch / (npair * (ts[-1] - ts[0])) if len(ts) > 1 else float('nan')
def qshare(rows, thr=3):
    ok = 0; n = 0
    for r in rows:
        if r['qTrue'] is None or r['qTrue'] == '': continue
        n += 1; ok += int(max(float(x) for x in str(r['qTrue']).split(';') if x != '') >= thr) if str(r['qTrue']).strip() else 0
    return ok / max(n, 1)
def verification():
    out = {}
    for (w, sc) in SCEN:
        seeds = sorted(vec(w, sc, PO, 'tim'))
        if not seeds: continue
        out[(w, sc)] = dict(n=len(seeds), tim=np.mean([D[(w, sc, PO, s)]['tim'] for s in seeds]), rreq=np.mean([D[(w, sc, PO, s)]['rreq'] for s in seeds]), rerr=np.mean([D[(w, sc, PO, s)]['rerr'] for s in seeds]),
                            q3=np.mean([qshare(ROWS[(w, sc, PO, s)]) for s in seeds]))
        lc = []
        for s in seeds[:10]:            # link-change rate from the raw position logs of the first 10 seeds (position logs are identical across strategies for a seed)
            p = os.path.join(RUN, 'raw', f'{w}_{sc}_s{s}_{PO}.log.gz')
            if os.path.exists(p): lc.append(link_change_rate(p))
        out[(w, sc)]['lcr'] = float(np.mean(lc)) if lc else float('nan')
    return out
V = verification()
if V:
    b = V.get(('mf24', 'base'))
    add('', '## 5. Scenario verification (pre-declared criteria; primary_only runs; relative to mf24 base)', '', '| scenario | seeds | PO timely | RREQ/run | RERR/run | route true queue >= 3 share | link changes per pair-s (R=300 m) | criterion | result |', '|---|---|---|---|---|---|---|---|---|')
    for (w, sc), v in V.items():
        crit = '-'; res = '-'
        if b is not None and (w, sc) != ('mf24', 'base'):
            if sc == 'base' and w in ('mf96', 'mf144'):
                crit = 'q>=3 share >= 2x base AND PO timely < base'; ratio = v['q3'] / b['q3'] if b['q3'] > 0 else float('inf'); res = 'PASS' if (ratio >= 2 and v['tim'] < b['tim']) else 'FAIL'
                res += f" (q ratio {ratio:.2f}, d timely {v['tim']-b['tim']:+.3f})"
            elif sc == 'zone8':
                crit = 'q>=3 share >= 10%'; res = ('PASS' if v['q3'] >= 0.10 else 'FAIL') + f" ({v['q3']:.3f})"
            elif sc == 'hm':
                crit = 'link-change rate >= 1.25x base AND RERR >= 1.25x base'; r1 = v['lcr'] / b['lcr'] if b['lcr'] else float('nan'); r2 = v['rerr'] / b['rerr']; res = ('PASS' if (r1 >= 1.25 and r2 >= 1.25) else 'FAIL') + f' (link-change x{r1:.2f}, RERR x{r2:.2f})'
            elif sc in ('hl1', 'nohello'):
                crit = 'RREQ >= 1.5x base AND RERR >= 1.5x base'; r1 = v['rreq'] / b['rreq']; r2 = v['rerr'] / b['rerr']; res = ('PASS' if (r1 >= 1.5 and r2 >= 1.5) else 'FAIL') + f' (RREQ x{r1:.2f}, RERR x{r2:.2f})'
        add(f"| {w} {sc} | {v['n']} | {v['tim']:.3f} | {v['rreq']:.0f} | {v['rerr']:.0f} | {v['q3']:.3f} | {v['lcr']:.4f} | {crit} | {res} |")
# ------------------------------------------------------------------ 6. message-level mechanism
def ok_prim(r): return r['primary_arrival'] is not None and r['primary_arrival'] - r['gen'] <= 2.0 + 1e-12
def ok_extra(r): return r['extra_arrival'] is not None and r['extra_arrival'] - r['gen'] <= 2.0 + 1e-12
MECH = []
def mechanism(st):
    tabs = {}
    for (w, sc) in SCEN:
        R = [r for (ww, ss_, s_, sd), rows in ROWS.items() if (ww, ss_, s_) == (w, sc, st) for r in rows]
        if not R: continue
        n = len(R); miss = [r for r in R if not ok_prim(r)]; cp = [r for r in R if r['copy']]
        e1 = [r for r in R if r.get('extra_trig')]; ltt = [r for r in cp if not r.get('extra_trig')]
        avail = [r for r in R if (r['copy'] or r.get('elig'))]
        def stats(S):
            if not S: return None
            k = sum(1 for r in S if not ok_prim(r)); resc = sum(1 for r in S if (not ok_prim(r)) and ok_extra(r)); unn = sum(1 for r in S if ok_prim(r)); use = sum(1 for r in S if (not ok_prim(r)) and not ok_extra(r))
            return dict(n=len(S), prec=wilson(k, len(S)), resc=resc, unn=unn, useless=use)
        tabs[(w, sc)] = dict(n=n, pmiss=len(miss) / n, copies=len(cp) / n, all=stats(cp), e1=stats(e1), lt=stats(ltt),
                             rec_all=wilson(sum(1 for r in miss if r['copy']), len(miss)), rec_avail=wilson(sum(1 for r in miss if r['copy']), sum(1 for r in miss if (r['copy'] or r.get('elig')))),
                             nobackup=sum(1 for r in miss if not (r['copy'] or r.get('elig'))) / max(len(miss), 1), resc_total=sum(1 for r in miss if r['copy'] and ok_extra(r)) / max(len(miss), 1))
    return tabs
def render_mech(st, label):
    T = mechanism(st)
    if not T: return
    add('', f'### 6.{label}', '', '| scenario | msgs | primary miss rate | copies/msg | trigger | copies | precision P(primary miss given copy) [95% CI] | unnecessary (primary timely) | rescues (primary missed, copy timely) | useless (both missed) | rescues per copy |', '|---|---|---|---|---|---|---|---|---|---|---|')
    for (w, sc), t in T.items():
        for nm, s in (('all copies', t['all']), ('LT trigger', t['lt']), ('E1 extra', t['e1'])):
            if s is None: continue
            p = s['prec']; add(f"| {w} {sc} | {t['n']} | {t['pmiss']:.3f} | {t['copies']:.3f} | {nm} | {s['n']} | {p[0]:.3f} [{p[1]:.3f}, {p[2]:.3f}] | {s['unn']} ({s['unn']/s['n']:.2f}) | {s['resc']} | {s['useless']} | {s['resc']/s['n']:.3f} |")
    add('', '| scenario | recall: share of ALL primary misses that got a copy [95% CI] | recall among misses that had a feasible backup | primary misses with NO feasible backup | primary misses rescued by the copy (share of all misses) |', '|---|---|---|---|---|')
    for (w, sc), t in T.items():
        a, b = t['rec_all'], t['rec_avail']
        if st == LT: add(f"| {w} {sc} | {a[0]:.3f} [{a[1]:.3f}, {a[2]:.3f}] | - (not logged for LT rows) | - | {t['resc_total']:.3f} |")
        else: add(f"| {w} {sc} | {a[0]:.3f} [{a[1]:.3f}, {a[2]:.3f}] | {b[0]:.3f} [{b[1]:.3f}, {b[2]:.3f}] | {t['nobackup']:.3f} | {t['resc_total']:.3f} |")
        MECH.append(dict(strategy=st, scenario=f'{w}_{sc}', pmiss=t['pmiss'], copies=t['copies'], precision=t['all']['prec'][0] if t['all'] else '', recall_all=a[0], recall_avail=b[0], nobackup=t['nobackup'], rescued_share=t['resc_total']))
add('', '## 6. Message-level detection and cost (all messages of all seeds pooled; from per-message logs)', '',
    'Primary miss = the primary path alone did not deliver within 2 s (taken from the same run). "Feasible backup" = a backup that passes Deadline Feasibility, Per-Hop Survival and A_M >= theta_M (row field `copy` or `elig`). Rescue = primary missed and the extra copy arrived within 2 s.')
render_mech(E1, 'a LT+E1'); render_mech(LT, 'b LT'); render_mech('RND', 'c matched random'); render_mech(AC, 'd always_copy (reference: every message with a feasible backup is copied; its feasibility test does not include the A_M threshold, so its no-backup share is not identical to the E1/RND rows)')

# ------------------------------------------------------------------ 6e. externality of copies on the primary path, and rescues attributable to the extra trigger (diagnostic; not pre-declared as a test)
def seedvec(w, sc, st, fn):
    out = {}
    for (ww, ss_, s_, sd), rows in ROWS.items():
        if (ww, ss_, s_) == (w, sc, st) and rows: out[sd] = fn(rows)
    return out
prim_ok = lambda rows: float(np.mean([ok_prim(r) for r in rows]))
resc_all = lambda rows: float(np.mean([(not ok_prim(r)) and bool(r['copy']) and ok_extra(r) for r in rows]))
resc_x = lambda rows: float(np.mean([bool(r.get('extra_trig')) and (not ok_prim(r)) and ok_extra(r) for r in rows]))
add('', '## 6e. Primary-path timely share and rescues (post-hoc diagnostic, NOT part of the pre-declared families)', '',
    'Primary-path timely share = share of messages whose primary path alone delivered within 2 s, in that strategy\'s own run. The difference to primary_only measures the side effect of copies on the primary paths (extra load) plus run-to-run divergence. Rescue share = messages whose primary missed but whose copy was timely, per message sent. Extra-trigger rescue share counts only rescues by copies sent because of E1 (or the random trigger).', '',
    '| scenario | strategy | primary-path timely | d vs primary_only [95% CI] | rescues per message (all copies) | rescues per message (extra trigger only) |', '|---|---|---|---|---|---|')
for (w, sc) in SCEN:
    base = seedvec(w, sc, PO, prim_ok)
    for st in (PO, LT, E1, 'RND', AC):
        v = seedvec(w, sc, st, prim_ok)
        if not v: continue
        d = paired(v, base); ci = boot_ci(d) if len(d) >= 5 and st != PO else (0, 0)
        ra = np.mean(list(seedvec(w, sc, st, resc_all).values())); rx = np.mean(list(seedvec(w, sc, st, resc_x).values()))
        add(f"| {w} {sc} | {st} | {np.mean(list(v.values())):.4f} | {d.mean():+.4f} [{ci[0]:+.4f}, {ci[1]:+.4f}] | {ra:.4f} | {rx:.4f} |")
add('', '| scenario | extra-trigger rescues per message: LT+E1 | random | difference (E1 - random) [95% CI, paired over seeds] | p (perm) |', '|---|---|---|---|---|')
for (w, sc) in SCEN:
    a = seedvec(w, sc, E1, resc_x); b = seedvec(w, sc, 'RND', resc_x); d = paired(a, b)
    if len(d) >= 5: ci = boot_ci(d); add(f"| {w} {sc} | {np.mean(list(a.values())):.4f} | {np.mean(list(b.values())):.4f} | {d.mean():+.4f} [{ci[0]:+.4f}, {ci[1]:+.4f}] | {perm_p(d):.4f} |")

# ------------------------------------------------------------------ 6f. E1 as a classifier on the messages where it can act, and power of the per-scenario tests
from scipy.stats import rankdata
def auc(score, y):
    score = np.asarray(score, float); y = np.asarray(y, bool)
    if y.all() or (~y).all(): return float('nan')
    r = rankdata(score); n1 = y.sum(); n0 = (~y).sum(); return float((r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))
add('', '## 6f. E1 as a classifier on the eligible messages (feasible backup, not flagged by LT), LT+E1 runs, pooled', '',
    'Positive = the primary path missed the 2-s deadline in the same run. Trigger = E1 P(miss) >= 0.5 (unchanged).', '',
    '| scenario | eligible msgs | primary-miss rate among eligible | AUC of E1 P(miss) | triggers | precision [95% CI] | recall among eligible misses [95% CI] | false-positive rate |', '|---|---|---|---|---|---|---|---|')
for (w, sc) in SCEN:
    R = [r for (ww, ss_, s_, sd), rows in ROWS.items() if (ww, ss_, s_) == (w, sc, E1) for r in rows if r.get('elig')]
    if not R: continue
    y = np.array([not ok_prim(r) for r in R]); pm = np.array([r['pmiss'] for r in R], float); t = np.array([bool(r.get('extra_trig')) for r in R])
    pr = wilson(int((t & y).sum()), int(t.sum())); rc = wilson(int((t & y).sum()), int(y.sum())); fpr = (t & ~y).sum() / max((~y).sum(), 1)
    add(f"| {w} {sc} | {len(R)} | {y.mean():.3f} | {auc(pm, y):.3f} | {int(t.sum())} | {pr[0]:.3f} [{pr[1]:.3f}, {pr[2]:.3f}] | {rc[0]:.3f} [{rc[1]:.3f}, {rc[2]:.3f}] | {fpr:.3f} |")
add('', '### Power note: spread of the per-seed contrasts (standard deviation over 20 seeds) and the effect that 20 seeds can resolve', '', '| scenario | SD of per-seed d (LT+E1 - LT) | SD of per-seed d (LT+E1 - random) | half-width of a 95% CI (approx., 1.96 SD/sqrt(n)) for LT+E1 - random |', '|---|---|---|---|')
for (w, sc) in SCEN:
    a = paired(vec(w, sc, E1, 'tim'), vec(w, sc, LT, 'tim')); b = paired(vec(w, sc, E1, 'tim'), vec(w, sc, 'RND', 'tim'))
    if len(a) > 4 and len(b) > 4: add(f"| {w} {sc} | {a.std(ddof=1):.4f} | {b.std(ddof=1):.4f} | {1.96*b.std(ddof=1)/np.sqrt(len(b)):.4f} |")
# ------------------------------------------------------------------ 7. failure causes
def causes_part():
    out = {}
    for (w, sc) in SCEN:
        for st in (PO, E1):
            tally = collections.Counter(); trig = collections.Counter(); resc = collections.Counter(); nb = collections.Counter(); N = 0
            for (ww, ss_, s_, sd), rows in ROWS.items():
                if (ww, ss_, s_) != (w, sc, st): continue
                fn = D[(ww, ss_, s_, sd)]['strategy_full']; p = os.path.join(RUN, 'raw', f'{w}_{sc}_s{sd}_{fn}.log.gz')
                if not os.path.exists(p): continue
                ev, P = C.parse(p)
                for r in rows:
                    N += 1; pc, _ = C.classify(ev.get(r['msg'], []), 'primary', r['gen'], P); tally[pc] += 1
                    if pc != 'ok':
                        if r['copy']: trig[pc] += 1
                        if r['copy'] and ok_extra(r): resc[pc] += 1
                        if not (r['copy'] or r.get('elig')): nb[pc] += 1
            if N: out[(w, sc, st)] = (N, tally, trig, resc, nb)
    return out
CA = causes_part()
if CA:
    add('', '## 7. Failure causes of the primary path (classifier of docs/17: `ns3env/causes.py`; from the raw trace logs)', '',
        'For LT+E1 runs: of the messages whose primary path failed with a given cause, how many received a copy (`copied`), how many were rescued, and how many had no feasible backup at all. Primary_only rows give the cause mix without any copies.', '',
        '| scenario | run | cause | share of all messages | (LT+E1 only) copied / cause | rescued / cause | no feasible backup / cause |', '|---|---|---|---|---|---|---|')
    for (w, sc, st), (N, tally, trig, resc, nb) in CA.items():
        for c in C.CAUSES:
            if c == 'ok' or tally[c] == 0: continue
            if st == E1: add(f"| {w} {sc} | LT+E1 | {c} | {tally[c]/N:.4f} | {trig[c]/tally[c]:.2f} | {resc[c]/tally[c]:.2f} | {nb[c]/tally[c]:.2f} |")
            else: add(f"| {w} {sc} | primary_only | {c} | {tally[c]/N:.4f} | - | - | - |")
# ------------------------------------------------------------------ 8. heterogeneity
try:
    from scipy.stats import spearmanr
    pts = []
    for (w, sc) in SCEN:
        for sd in sorted(vec(w, sc, E1, 'tim')):
            ke, kr, kl, kp = (w, sc, E1, sd), (w, sc, 'RND', sd), (w, sc, LT, sd), (w, sc, PO, sd)
            if ke in D and kr in D and kp in D:
                rows = ROWS[ke]; miss = [r for r in rows if not ok_prim(r)]; xt = [r for r in rows if r.get('extra_trig')]
                pts.append(dict(w=w, sc=sc, seed=sd, gain_rnd=D[ke]['tim'] - D[kr]['tim'], gain_lt=D[ke]['tim'] - D[kl]['tim'] if kl in D else np.nan, gain_po=D[ke]['tim'] - D[kp]['tim'], pmiss=len(miss) / len(rows),
                                prec=(sum(1 for r in xt if not ok_prim(r)) / len(xt)) if xt else np.nan, nobackup=(sum(1 for r in miss if not (r['copy'] or r.get('elig'))) / len(miss)) if miss else np.nan, copies=D[ke]['cop']))
    if len(pts) > 10:
        add('', '## 8. What explains where LT+E1 helps? Spearman correlation over scenario x seed cells', '', '| benefit | explanatory variable | n | Spearman rho | p |', '|---|---|---|---|---|')
        for ben in ('gain_rnd', 'gain_lt', 'gain_po'):
            for var in ('pmiss', 'prec', 'nobackup', 'copies'):
                x = np.array([p[var] for p in pts], float); y = np.array([p[ben] for p in pts], float); m = ~(np.isnan(x) | np.isnan(y))
                if m.sum() > 10: r, p = spearmanr(x[m], y[m]); add(f'| {ben} | {var} | {int(m.sum())} | {r:+.3f} | {p:.4g} |')
        with open(os.path.join(DOCS, OUTP + '_cells.csv'), 'w', newline='') as fh:
            wr = csv.DictWriter(fh, fieldnames=list(pts[0])); wr.writeheader(); wr.writerows(pts)
except Exception as e:
    add('', f'(section 8 not computed: {e})')
if MECH:
    with open(os.path.join(DOCS, OUTP + '_mechanism.csv'), 'w', newline='') as fh:
        wr = csv.DictWriter(fh, fieldnames=list(MECH[0])); wr.writeheader(); wr.writerows(MECH)
open(os.path.join(DOCS, OUTP + '_results.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
