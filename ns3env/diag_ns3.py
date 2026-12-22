"""Diagnostics from raw ns-3 suite rows (no new simulation): route state at generation, trigger recall, copy outcomes.
Writes docs/15_diagnostics_ns3.csv and prints markdown tables."""
import json, os, csv, collections, math
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SUF = os.environ.get('FANET_SUFFIX', '')
def load(name):
    p = os.path.join(ROOT, 'runs', f'ns3_{name}{SUF}', 'results.jsonl'); out = []
    for ln in open(p):
        d = json.loads(ln); out += [dict(r, rep=d['summary']['rep']) for r in d['rows']]
    return out
def ok(r, key, D=2.0):
    a = r.get(key); return a is not None and a - r['gen'] <= D
out = []; md = []
def emit(suite, level, what, n, val, note=''):
    out.append(dict(suite=suite, level=level, metric=what, n=n, value=round(val, 4) if val == val else '', note=note))
data = {'normal': load('normal'), 'congested_burst': load('congested_burst'), 'congested_uniform': load('congested_uniform')}
suites = [('normal', 'r=0', None)]
for nm in ('congested_burst', 'congested_uniform'):
    for rr in sorted(set(r['r'] for r in data[nm])): suites.append((nm, f'r={rr}', None))
print('| suite | level | primary_only: n | AODV-route share | on time (AODV route) | on time (no AODV route yet) | on time (no route at all) | flagged share | on time if flagged | recall of failures |')
print('|---|---|---|---|---|---|---|---|---|---|')
for suite, level, _ in suites:
    rr = int(level.split('=')[1]); rows = [r for r in data[suite] if r['strategy'] == 'primary_only' and r['r'] == rr]
    n = len(rows); res = {}
    for st in ('aodv', 'graph', 'none'):
        s = [r for r in rows if r['Psrc'] == st]; res[st] = (len(s) / n, sum(ok(r, 'first_arrival') for r in s) / len(s) if s else float('nan'))
    fl = [r for r in rows if r['risk']]; fails = [r for r in rows if not ok(r, 'first_arrival')]
    rec = sum(r['risk'] for r in fails) / len(fails)
    f_ok = sum(ok(r, 'first_arrival') for r in fl) / len(fl) if fl else float('nan')
    print(f"| {suite} | {level} | {n} | {res['aodv'][0]:.3f} | {res['aodv'][1]:.3f} | {res['graph'][1]:.3f} ({res['graph'][0]:.3f} of msgs) | {res['none'][1]:.3f} ({res['none'][0]:.3f}) | {len(fl)/n:.3f} | {f_ok:.3f} | {rec:.3f} |")
    for k, v in (('share_aodv_route', res['aodv'][0]), ('ontime_aodv_route', res['aodv'][1]), ('share_graph_only', res['graph'][0]), ('ontime_graph_only', res['graph'][1]), ('share_no_route', res['none'][0]), ('ontime_no_route', res['none'][1]), ('flagged_share', len(fl) / n), ('ontime_if_flagged', f_ok), ('recall_of_failures', rec)):
        emit(suite, level, 'primary_only ' + k, n, v)
print()
print('| suite | level | strategy | msgs with a copy | primary on time (those msgs) | copy on time | rescued (primary late, copy on time) | wasted (both on time) | both late |')
print('|---|---|---|---|---|---|---|---|---|')
for suite, level, _ in suites:
    rr = int(level.split('=')[1])
    for st in ('lifetime_rule', 'no_shared_relays', 'spatial_sep', 'better_single', 'always_copy'):
        rows = [r for r in data[suite] if r['strategy'] == st and r['r'] == rr and r['copy']]
        n = len(rows)
        if not n: continue
        po = [ok(r, 'primary_arrival') for r in rows]; eo = [ok(r, 'extra_arrival') for r in rows]
        resc = sum((not a) and b for a, b in zip(po, eo)); waste = sum(a and b for a, b in zip(po, eo)); late = sum((not a) and (not b) for a, b in zip(po, eo))
        print(f"| {suite} | {level} | {st} | {n} | {sum(po)/n:.3f} | {sum(eo)/n:.3f} | {resc/n:.3f} | {waste/n:.3f} | {late/n:.3f} |")
        for k, v in (('primary_ontime', sum(po) / n), ('copy_ontime', sum(eo) / n), ('rescued', resc / n), ('wasted', waste / n), ('both_late', late / n)):
            emit(suite, level, f'{st} copied msgs: {k}', n, v)
with open(os.path.join(ROOT, 'docs', f'15_diagnostics_ns3{SUF}.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
