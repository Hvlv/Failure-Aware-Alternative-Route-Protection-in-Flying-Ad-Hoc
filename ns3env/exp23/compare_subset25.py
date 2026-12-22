"""Compare a (possibly partial) re-run of VAL10 with the stored per-seed cells (docs/25_val10_cells.csv).
For every (workload, scenario, seed) present in the re-run: gain_rnd = timely(LT+E1) - timely(random), gain_lt, gain_po; compared with the stored values (tolerance 1e-12).
Usage: python compare_subset25.py [run_dir]   (default runs/ns3_25_val10)"""
import sys, os, json, glob, csv, collections
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
run = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'runs', 'ns3_25_val10')
T = collections.defaultdict(dict)
for f in glob.glob(os.path.join(run, 'w*.jsonl')):
    for ln in open(f):
        o = json.loads(ln); s = o['summary']; st = 'RND' if s['strategy'].startswith('lt23:RND@') else s['strategy']
        rows = o['rows']; T[(s['workload'], s['scenario'], s['seed'])][st] = sum(bool(r['timely_2s']) for r in rows) / len(rows)
ref = {(r['w'], r['sc'], int(r['seed'])): r for r in csv.DictReader(open(os.path.join(ROOT, 'docs', '25_val10_cells.csv')))}
n = bad = missing = 0
for k, d in sorted(T.items()):
    if not all(x in d for x in ('lt23:E1@0.5', 'RND', 'lifetime_rule', 'primary_only')): missing += 1; continue
    g = dict(gain_rnd=d['lt23:E1@0.5'] - d['RND'], gain_lt=d['lt23:E1@0.5'] - d['lifetime_rule'], gain_po=d['lt23:E1@0.5'] - d['primary_only'])
    r = ref[k]; n += 1
    if any(abs(g[c] - float(r[c])) > 1e-12 for c in g): bad += 1; print('DIFF', k, g, {c: r[c] for c in g})
print(f'{n} seed-scenario cells compared with docs/25_val10_cells.csv: {n - bad} identical, {bad} different; {missing} cells incomplete (strategies missing, not compared)')
sys.exit(1 if bad or n == 0 else 0)
