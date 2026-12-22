"""docs/18: LT with a locally observable AODV-state risk trigger and a configurable mobility-advantage threshold theta_M.

Everything else is the ORIGINAL method and is imported unchanged: deadline feasibility, hop-survival, mobility diversity (largest A_M), one copy.
  lt2:th<theta>:<flags>          theta = A_M threshold in seconds (original 1.0)
  flags  none        original LT trigger only  (lt2:th1:none must equal lifetime_rule message for message)
         all         always trigger (= always_copy at that theta; used on the FIT seeds to see every candidate)
         T           the calibrated trigger set (docs/18 calibration file)    D/E/Y/O  one calibrated feature on its own
         R<key>@<workload>   control: original trigger OR a random flag whose probability was matched on FIT2 seeds, in that workload, to the extra copies of variant <key> (1 = th1:T, 2 = th0:T)
Features (ALL local to the source UAV, read at generation time; nothing about the other nodes' routing tables):
  D  the source has no usable route to the gateway (entry absent / DOWN / IN_SEARCH): a discovery is pending or needed
  E  route-error evidence: an RERR naming the gateway was received within w seconds, or the own entry left UP within w seconds
  Y  route is young: the entry (next hop / hops) changed less than tau seconds ago
  O  route is old/stale: remaining lifetime of the entry < tau seconds
"""
import json, os, re, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
CAL_PATH = os.path.join(HERE, 'models18', 'lt2_cal.json')
INF = 1e9
def is_lt2(name): return name.startswith('lt2:')
def parse(name):
    _, th, fl = name.split(':'); return float(th[2:]), fl
def load_cal():
    return json.load(open(CAL_PATH)) if os.path.exists(CAL_PATH) else {}

def parse_aodv_full(tab, key):
    """entry of destination `key` ('10.1.0.15'): (flag, expire_s, hops, gateway_ip) or None"""
    for ln in tab.splitlines():
        f = ln.split()
        if len(f) >= 6 and f[0] == key:
            try: return f[3], float(f[4].lstrip('+').rstrip('s')), int(f[5]), f[1]
            except ValueError: return None
    return None

class RouteWatch:
    """Per-node history of the node's OWN AODV entry for the gateway, built from periodic local polls (a drone can log its own table)."""
    def __init__(self, N, gw):
        self.key = '10.1.0.%d' % (gw + 1); self.gw = gw
        self.cur = [None] * N; self.t_change = [None] * N; self.t_left_up = [None] * N
    def poll(self, node, t, tab):
        e = parse_aodv_full(tab, self.key); old = self.cur[node]
        sig = None if e is None else (e[0], e[3], e[2])        # flag, gateway ip (next hop), hops
        osig = None if old is None else (old[0], old[3], old[2])
        if sig != osig:
            if self.t_change[node] is None or True: self.t_change[node] = t
            if osig is not None and osig[0] == 'UP' and (sig is None or sig[0] != 'UP'): self.t_left_up[node] = t
        self.cur[node] = e
        return e
    def features(self, node, t, rerr_log):
        e = self.cur[node]
        up = e is not None and e[0] == 'UP'
        gwr = [rerr_log[i] for i in range(0, len(rerr_log), 3) if rerr_log[i + 1] > 0 and rerr_log[i] <= t]
        anyr = [rerr_log[i] for i in range(0, len(rerr_log), 3) if rerr_log[i] <= t]
        return dict(f_state=('NONE' if e is None else e[0]), f_up=int(up), f_exp=(np.nan if e is None else e[1]), f_hops=(np.nan if e is None else e[2]),
                    f_age=(INF if self.t_change[node] is None else t - self.t_change[node]),
                    f_since_leftup=(INF if self.t_left_up[node] is None else t - self.t_left_up[node]),
                    f_since_rerr_gw=(INF if not gwr else t - max(gwr)), f_since_rerr_any=(INF if not anyr else t - max(anyr)))

def flag_value(feat, which, cal, force=False):
    """True if feature `which` raises the trigger.  Thresholds come from the calibration file (declared rule, docs/18)."""
    c = cal.get('features', {}).get(which)
    if not c or not (c.get('keep') or force): return False
    if which == 'D': return feat['f_up'] == 0
    if which == 'E': return min(feat['f_since_rerr_gw'], feat['f_since_leftup']) < c['w']
    if which == 'Y': return feat['f_up'] == 1 and feat['f_age'] < c['tau']
    if which == 'O': return feat['f_up'] == 1 and feat['f_exp'] < c['tau']
    raise ValueError(which)

def extra_trigger(fl, feat, cal, rng):
    """returns bool: does the extended trigger fire although the original lifetime trigger did not"""
    if fl == 'none': return False
    if fl == 'all': return True
    if fl == 'T': return any(flag_value(feat, k, cal) for k in ('D', 'E', 'Y', 'O'))
    if fl in ('D', 'E', 'Y', 'O'): return flag_value(feat, fl, cal, force=True)      # single-feature ablation: parameter from FIT2 even if the feature was not kept
    if fl.startswith('R'):
        key, wl = fl[1:].split('@'); p = cal['rand'][key][wl]; return bool(rng.random() < p)
    raise ValueError(fl)
