"""T0 regression: Python port vs the MATLAB-verified Modules 2-6b.

RNG streams differ from MATLAB, so equality is statistical, never bitwise.
Reference values (from the user's MATLAB runs) are listed in REF and compared
with the Python result for seeds 1-10 (calibration seeds only).
Outputs: summary.json, diag_rule_comparison.csv, config.json in OUT.
"""
import sys, os, json, csv, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from scipy.sparse.csgraph import connected_components
from fanet.config import Config
from fanet.mobility import generate_mobility, generate_messages
from fanet.graph import adjacency, select_primary, backup_candidates
from fanet.predict import route_lifetime, link_lifetime, route_feasibility, observe_state

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "runs", "T0_regression")
os.makedirs(OUT, exist_ok=True)
cfg0 = Config(); R = cfg0.communicationRange
a0, a1 = (int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "1:11").split(":"))
SEEDS = list(range(a0, a1))
DELTAS = [0.05, 0.10, 0.20, 0.35]
AGES = [0.0, 0.5, 1.0, 2.0]
D = cfg0.messageDeadline
H = 10.0

# ---------------- Module 2/3: mobility and connectivity (all seeds)
mob, conn = [], []
for s in SEEDS:
    cfg = cfg0.replace(seed=s)
    tr, sp, vel = generate_mobility(cfg)
    inb = bool((tr >= -1e-9).all() and (tr[..., 0] <= cfg.areaX + 1e-9).all() and
               (tr[..., 1] <= cfg.areaY + 1e-9).all() and (tr[..., 2] <= cfg.areaZ + 1e-9).all())
    nrm = np.linalg.norm(vel, axis=2)
    mob.append(dict(seed=s, inBounds=inb, speedMin=float(sp.min()), speedMax=float(sp.max()),
                    velNormMatchesSpeed=float(np.abs(nrm - sp).max())))
    full, giant = 0, 0.0
    for k in range(0, tr.shape[0]):
        A = adjacency(tr[k], R)
        nc, lab = connected_components(A, directed=False)
        full += (nc == 1); giant += np.bincount(lab).max() / cfg.numUAVs
    conn.append(dict(seed=s, fullyConnectedPct=100 * full / tr.shape[0], giantComponent=giant / tr.shape[0]))

# ---------------- Module 4/5/6 + diagnostics
nMsgs, nWithRoute, nBackupMsgs, candCounts = [], [], 0, []
predL, actL, AM = [], [], []
cOldS = np.zeros((len(SEEDS), len(DELTAS), len(AGES), 4)); cNewS = np.zeros_like(cOldS)
nMsgDS = np.zeros((len(SEEDS), len(DELTAS))); nSkip = 0
per_seed_bias = {}
for si, s in enumerate(SEEDS):
    cfg = cfg0.replace(seed=s)
    tr, sp, vel = generate_mobility(cfg)
    msgs = generate_messages(cfg)
    nS = tr.shape[0]
    nMsgs.append(len(msgs)); cnt = 0; sp_pred, sp_act = [], []
    for m in msgs:
        k = int(round(m["genTime"] / cfg.dt))
        rt = select_primary(tr[k], cfg, m["src"], m["dst"])
        if not rt["exists"]:
            continue
        cnt += 1
        route = rt["route"]; nH = rt["hopCount"]
        LP, _ = route_lifetime(route, tr[k], vel[k], R)
        # D: predicted vs actual primary lifetime over a 10 s horizon
        if m["genTime"] + H <= cfg.simTime:
            act = H
            for st in range(1, int(round(H / cfg.dt)) + 1):
                ps = tr[k + st]
                if any(np.linalg.norm(ps[route[e]] - ps[route[e + 1]]) > R for e in range(nH)):
                    act = st * cfg.dt; break
            predL.append(min(LP, H)); actL.append(act); sp_pred.append(min(LP, H)); sp_act.append(act)
        # E: backups
        out = backup_candidates(tr[k], cfg, route, m["src"], m["dst"])
        candCounts.append(out["count"]); nBackupMsgs += (out["count"] >= 1)
        for c in out["candidates"]:
            AM.append(route_lifetime(c, tr[k], vel[k], R)[0] - LP)
        # old vs new rule diagnostic
        for di, dl in enumerate(DELTAS):
            kEnd = k + int(math.ceil(nH * dl / cfg.dt - 1e-9))
            if kEnd > nS - 1:
                nSkip += (di == 0); continue
            actualFail = nH * dl > D
            for h in range(nH):
                if actualFail: break
                ka = k + int(math.floor(h * dl / cfg.dt + 1e-9)); kb = k + int(math.ceil((h + 1) * dl / cfg.dt - 1e-9))
                for kk in range(ka, kb + 1):
                    if np.linalg.norm(tr[kk][route[h]] - tr[kk][route[h + 1]]) > R:
                        actualFail = True; break
            nMsgDS[si, di] += 1
            for ai, age in enumerate(AGES):
                pE, vE = observe_state(tr, vel, k, int(round(age / cfg.dt)), cfg.dt)
                f = route_feasibility(route, pE, vE, R, [dl] * nH)
                flagOld = (f["L"] < f["T"]) or (f["T"] > D)
                flagNew = (not f["routeOK"]) or (f["T"] > D)
                for arr, fl in ((cOldS, flagOld), (cNewS, flagNew)):
                    arr[si, di, ai] += [fl and actualFail, fl and not actualFail, (not fl) and actualFail, (not fl) and not actualFail]
    nWithRoute.append(cnt)
    per_seed_bias[s] = float(np.mean(np.array(sp_pred) - np.array(sp_act))) if sp_pred else float("nan")

# analytic vs brute force link lifetime (500 pairs)
rng = np.random.default_rng(100); errs = []
cfg = cfg0.replace(seed=1); tr, sp, vel = generate_mobility(cfg); tg = np.arange(0, 60.0001, 0.001)
while len(errs) < 500:
    k = int(rng.integers(tr.shape[0])); i, j = rng.integers(cfg.numUAVs, size=2)
    if i == j: continue
    r = tr[k, i] - tr[k, j]; u = vel[k, i] - vel[k, j]
    if np.linalg.norm(r) > R: continue
    La = link_lifetime(r, u, R)
    if La > 59: continue
    d = np.linalg.norm(r[None] + tg[:, None] * u[None], axis=1)
    errs.append(abs(La - tg[np.argmax(d > R)]))

cOld, cNew, nMsgD = cOldS.sum(0), cNewS.sum(0), nMsgDS.sum(0)
np.savez(os.path.join(OUT, "per_seed_counts.npz"), seeds=SEEDS, cOld=cOldS, cNew=cNewS, n=nMsgDS, deltas=DELTAS, ages=AGES)
pa, aa = np.array(predL), np.array(actL)
summary = dict(
    seeds=SEEDS, messagesPerSeed=nMsgs[0], primariesPerSeed=nWithRoute,
    backupCandidatesPerMessage=dict(mean=float(np.mean(candCounts)), min=int(np.min(candCounts)),
                                    shareWithAtLeastOne=float(np.mean(np.array(candCounts) >= 1))),
    connectivity=conn, mobilityChecks=mob,
    analyticVsBruteForceMaxErr_s=float(max(errs)),
    predictorVsActual=dict(n=int(len(pa)), corr=float(np.corrcoef(pa, aa)[0, 1]),
                           medianAbsErr=float(np.median(np.abs(pa - aa))), meanSignedErr=float(np.mean(pa - aa)),
                           within1s=float(np.mean(np.abs(pa - aa) <= 1)), perSeedMeanSigned=per_seed_bias),
    AM=dict(median=float(np.median(AM)), shareGt0=float(np.mean(np.array(AM) > 0)),
            shareGeTheta=float(np.mean(np.array(AM) >= cfg0.mobilityThreshold))),
    skippedNearTraceEnd=int(nSkip), primariesPerDelay=int(nMsgD[0]))
rows = []
for di, dl in enumerate(DELTAS):
    for ai, age in enumerate(AGES):
        o, n_ = cOld[di, ai], cNew[di, ai]; N = nMsgD[di]
        rows.append(dict(delta_ms=1000 * dl, age_s=age,
                         flagged_old_pct=100 * (o[0] + o[1]) / N, flagged_new_pct=100 * (n_[0] + n_[1]) / N,
                         unnecessary_old_per100=100 * o[1] / N, unnecessary_new_per100=100 * n_[1] / N,
                         wasted_old_pct=100 * o[1] / max(o[0] + o[1], 1), wasted_new_pct=100 * n_[1] / max(n_[0] + n_[1], 1),
                         actualFail_pct=100 * (o[0] + o[2]) / N,
                         missed_old_pct=100 * o[2] / max(o[0] + o[2], 1), missed_new_pct=100 * n_[2] / max(n_[0] + n_[2], 1),
                         nActualFail=int(o[0] + o[2]), n=int(N)))
with open(os.path.join(OUT, "diag_rule_comparison.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
json.dump(summary, open(os.path.join(OUT, "summary.json"), "w"), indent=1)
open(os.path.join(OUT, "config.json"), "w").write(cfg0.to_json())
print(json.dumps({k: v for k, v in summary.items() if k not in ("connectivity", "mobilityChecks")}, indent=1)[:3000])
print("connectivity mean fullyConnected %:", np.mean([c["fullyConnectedPct"] for c in conn]), " giant:", np.mean([c["giantComponent"] for c in conn]))
print("mobility: all in bounds:", all(m["inBounds"] for m in mob), " speed range:", min(m["speedMin"] for m in mob), max(m["speedMax"] for m in mob),
      " max |vel|-speed:", max(m["velNormMatchesSpeed"] for m in mob))
print("\ndelta age | flag old new | unnec/100 old new | wasted% old new | actualFail% | missed% old new | nFail")
for r in rows:
    print(f"{r['delta_ms']:5.0f} {r['age_s']:4.1f} | {r['flagged_old_pct']:5.1f} {r['flagged_new_pct']:5.1f} | {r['unnecessary_old_per100']:5.1f} {r['unnecessary_new_per100']:5.1f} | "
          f"{r['wasted_old_pct']:4.0f} {r['wasted_new_pct']:4.0f} | {r['actualFail_pct']:5.1f} | {r['missed_old_pct']:4.0f} {r['missed_new_pct']:4.0f} | {r['nActualFail']}")
