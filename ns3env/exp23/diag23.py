"""docs/23 diagnosis: per-message ground truth (pre-MAC wait / queue wait / service per hop) from the instrumented raw logs vs the ORIGINAL predictor (P, TP, qHat in the result rows).
Library + CLI.  Message-level table -> list of dict.  Only reads files; ground truth is used only as LABELS."""
import gzip, json, glob, os, sys, collections, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); RUN = os.path.join(H, '..', '..', 'runs')
D = 2.0; HOP0 = 2.81e-3
def load_results(name):
    out = []
    for f in sorted(glob.glob(os.path.join(RUN, f'ns3_23_{name}', 'w*.jsonl'))):
        for ln in open(f):
            o = json.loads(ln); o['name'] = name; out.append(o)
    return out
def read_mp(path):
    mp = collections.defaultdict(list); ns = collections.defaultdict(list); other = collections.defaultdict(list); allrec = []
    for ln in gzip.open(path, 'rt'):
        f = ln.rstrip('\n').split(',')
        if f[0] == 'MP':
            node, cls, msg, copy = int(f[1]), int(f[2]), int(f[3]), int(f[4])
            rec = dict(node=node, cls=cls, msg=msg, copy=copy, tenq=float(f[5]), thol=float(f[6]), tft=float(f[7]), tdone=float(f[8]), kind=int(f[9]), ntx=int(f[10]), rxn=int(f[11]))
            allrec.append(rec)
            if cls == 1 and copy == 0: mp[msg].append(rec)
            else: other[cls].append(rec)
        elif f[0] == 'NS': ns[int(f[2])].append((float(f[1]), int(f[3]), float(f[4]), float(f[5])))
    other['all'] = allrec
    return mp, {k: np.array(v) for k, v in ns.items()}, other
def message_table(res):
    """res = one jsonl record (summary+rows).  returns list of per-message dicts."""
    s = res['summary']; path = os.path.join(RUN, f"ns3_23_{res.get('name', 'fit5')}", 'raw', f"{s['tag']}_s{s['seed']}_primary_only.mp.gz")
    return message_table_path(res, path)
def message_table_path(res, path):
    mp, ns, other = read_mp(path); out = []
    for r in res['rows']:
        m = r['msg']; recs = sorted(mp.get(m, []), key=lambda x: x['tdone'])
        acked = [x for x in recs if x['kind'] == 0]
        d = dict(seed=r['seed'], msg=m, gen=r['gen'], src=r['src'], P=r['P'], TP=r['TP'], qHat=r['qHat'], LP=r['LP'],
                 delivered=r['primary_arrival'] is not None, delay=(r['primary_arrival'] - r['gen']) if r['primary_arrival'] is not None else np.nan)
        d['timely'] = bool(d['delivered'] and d['delay'] <= D)
        d['npred_hops'] = len(r['P'].split('-')) - 1 if r['P'] else 0
        d['nhops'] = len(acked); d['nrec'] = len(recs)
        seq = [x['node'] for x in acked] + ([acked[-1]['rxn']] if acked else [])
        d['path'] = '-'.join(map(str, seq))
        d['loop'] = len(set(seq)) < len(seq)
        pre = qw = sv = 0.0; pre_src = np.nan; ntx = 0
        prev_done = r['gen']
        for k, x in enumerate(recs if recs else []):
            if x['kind'] not in (0, 1, 3, 4): continue
        for k, x in enumerate(acked):
            p = max(0.0, x['tenq'] - prev_done)
            if k == 0: pre_src = x['tenq'] - r['gen']
            pre += p; qw += max(0.0, x['thol'] - x['tenq']); sv += x['tdone'] - x['thol']; ntx += x['ntx']; prev_done = x['tdone']
        d.update(pre=pre, pre_src=pre_src, qwait=qw, service=sv, ntx=ntx)
        d['match_first'] = bool(acked and r['P'] and r['P'].split('-')[:2] == [str(acked[0]['node']), str(acked[0]['rxn'])])
        d['match_path'] = (d['path'] == r['P'])
        fin = [x for x in recs if x['kind'] in (1, 3, 4)]
        d['drop_kind'] = fin[-1]['kind'] if (fin and not d['delivered']) else 0
        for k in ('Psrc', 'f_D', 'f_RL', 'f_RLo', 'f_O', 'f_nrelay', 'f_nrep', 'eA', 'eB', 'eC', 'qbar', 'cbr', 'ageP', 'qTrue', 'nvis', 'age_mean'):
            if k in r: d[k] = r[k]
        d['recs'] = recs
        out.append(d)
    return out, ns, other
if __name__ == '__main__':
    pass
