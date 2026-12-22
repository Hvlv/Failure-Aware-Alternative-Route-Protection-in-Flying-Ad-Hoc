"""Analyses for the control-plane round (items 1-6).  Everything is computed from runs/ctrl_*/tasks/*.json.gz
(per-task files with the six strategies' summaries and per-message logs).  Seed is the unit of replication
(calibration seeds 1-10); CIs are t-intervals over seeds; paired differences = strategy minus primary_only on the
same seed (identical external conditions).  Usage: python ctrl_analysis.py SUITE [OUT_TABLES_DIR]"""
import os, sys, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "experiments")); sys.path.insert(0, os.path.join(ROOT, "analysis"))
import numpy as np, pandas as pd
from scipy import stats
from ctrl_suites import load_suite
from strategy_tables import comparison, ci, STRAT

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60)


def fl(s):
    """'1.2;3.4' -> [1.2, 3.4]; NaN/empty -> []"""
    if not isinstance(s, str) or not s: return []
    return [float(x) for x in s.split(";")]


# ------------------------------------------------------------------ item 1: control overhead and information models
CTRL_COLS = ["helloTx", "helloBytes", "helloAirtime", "rreqTx", "rrepTx", "rreqBytes", "rrepBytes", "discStarted", "discOK",
             "discFail", "rrepLost", "discLatMean", "discLatP95", "ctrlAirShare", "bcLossShare", "viewAgeMean"]


def info_table(S, keys=("tag",)):
    keys = list(keys)
    comp = comparison(S, keys)
    ov = S[S.strategy == "primary_only"].groupby(keys)[[c for c in CTRL_COLS if c in S.columns]].mean().reset_index()
    return comp, ov


# ------------------------------------------------------------------ item 4: why does the risk trigger miss failures?
def trigger_miss(M, keys=("tag",), margins=(0.0, 0.5, 1.0, 2.0, 5.0, 10.0)):
    """Per-message evidence on the primary route's real outcome (primary_only run = no copies disturbing it) versus the
    risk flag.  Failure = status 'sent' and primary not timely.  Causes of the failures the trigger missed:
      collision_drop  retries exhausted with at least one collision on the packet and no out-of-range attempt
      range_drop      dropped with an out-of-range attempt: the predicted link lifetime was too long
      late            delivered but after the deadline (delay under-predicted)
      other           anything else"""
    keys = list(keys)
    p = M[(M.strategy == "primary_only") & (M.status == "sent")].copy()
    p["fail"] = ~p.primTimely.astype(bool)
    dropped = p.primDropHop >= 0
    rng = p.get("pRangeFail", pd.Series(0, index=p.index)).fillna(0) > 0
    col = p.get("pCollFail", pd.Series(0, index=p.index)).fillna(0) > 0
    cause = np.where(~p.fail, "ok",
             np.where(dropped & rng, "range_drop",
              np.where(dropped & col, "collision_drop",
               np.where(p.primDelivered.astype(bool), "late", "other"))))
    p["cause"] = cause
    p["flag"] = p.risk.astype(bool)
    rows, caus = [], []
    for k, g in p.groupby(keys):
        f, ok = g[g.fail], g[~g.fail]
        base = dict(zip(keys, k if isinstance(k, tuple) else (k,)))
        r = dict(base, sent=len(g), failed=len(f), flagged=int(g.flag.sum()), failedFlagged=int(f.flag.sum()),
                 recall=f.flag.mean() if len(f) else np.nan, precision=g[g.flag].fail.mean() if g.flag.any() else np.nan,
                 flagRateOk=ok.flag.mean() if len(ok) else np.nan)
        for m in margins:                                  # counterfactual guard margin: flag if slack < m (NOT part of the method)
            fl_ = g.slack < m
            r[f"recall@m{m:g}"] = fl_[g.fail].mean() if g.fail.any() else np.nan
            r[f"flagRate@m{m:g}"] = fl_.mean()
        rows.append(r)
        c = f.cause.value_counts()
        for name in ("range_drop", "collision_drop", "late", "other"):
            caus.append(dict(base, cause=name, n=int(c.get(name, 0)), flagged=int(f[f.cause == name].flag.sum()),
                             missed=int((~f[f.cause == name].flag).sum())))
    return pd.DataFrame(rows), pd.DataFrame(caus), p


def range_drop_lifetime_error(p):
    """For primaries dropped out of range: real time the failing link lasted after the decision vs its predicted lifetime."""
    out = []
    for _, r in p[(p.cause == "range_drop")].iterrows():
        L = fl(r.Lhop); h = int(r.primDropHop) - 1
        if not L or h < 0 or h >= len(L): continue
        real = r.primDropTime - r.tDec
        out.append(dict(tag=r.get("tag"), seed=r.get("seed"), msg=r.msg, hop=h + 1, predicted=L[h], realUntilDrop=real,
                        error=real - L[h], viewAge=r.ageMax, flagged=bool(r.flag), nHops=len(L)))
    return pd.DataFrame(out)


_TRACE = {}


def _trace(seed):
    """Mobility trace of a calibration seed (same generator call as fanet.runner.prepare, deadline 2 s, window 120 s)."""
    if seed not in _TRACE:
        from fanet.config import Config
        from fanet.mobility import generate_mobility
        c = Config(seed=int(seed), messageDeadline=2.0).replace(simTime=120.0, maxEvalDeadline=2.0)
        tr, _, _ = generate_mobility(c, 120.0 + 2 * 2.0 + c.traceSlack)
        _TRACE[seed] = (tr, c.dt, c.communicationRange)
    return _TRACE[seed]


def link_break_time(seed, u, v, t0):
    """First trace sample time >= t0 at which nodes u and v are farther apart than the range (inf if never)."""
    tr, dt, R = _trace(seed)
    k0 = int(np.ceil(t0 / dt - 1e-9))
    d = np.linalg.norm(tr[k0:, u] - tr[k0:, v], axis=1)
    bad = np.nonzero(d > R)[0]
    return (k0 + bad[0]) * dt if len(bad) else float("inf")


def range_drop_split(p):
    """Splits the range drops into  mobility_error (the failing link really broke earlier than its predicted lifetime
    allowed, so the lifetime prediction was wrong) and delay_underestimate (the link broke when predicted or later but
    the packet reached it after the break: the predicted delay was too short).  Uses the true trace."""
    out = []
    for _, r in p[p.cause == "range_drop"].iterrows():
        route = [int(x) for x in str(r.P).split("-")]; h = int(r.primDropHop) - 1
        L = fl(r.Lhop)
        if h < 0 or h >= len(route) - 1 or h >= len(L): continue
        tb = link_break_time(r.seed, route[h], route[h + 1], r.tDec)
        pred_break = r.tDec + L[h]
        hop_ends = fl(r.pHopEnd)
        dh = fl(r.dhat)
        out.append(dict(tag=r.tag, seed=r.seed, msg=r.msg, hop=h + 1, nHops=len(route) - 1, flagged=bool(r.flag),
                        predictedBreak=pred_break - r.tDec, realBreak=tb - r.tDec, breakError=tb - pred_break,
                        dropAfterDecision=r.primDropTime - r.tDec, viewAge=r.ageMax,
                        collAttempts=r.get("pCollFail", np.nan), rangeAttempts=r.get("pRangeFail", np.nan),
                        predictedArrivalAtHop=sum(dh[:h]) if len(dh) > h else np.nan,
                        realArrivalAtHop=(hop_ends[h - 1] - r.tDec) if h >= 1 and len(hop_ends) >= h and hop_ends[h - 1] == hop_ends[h - 1] else 0.0,
                        kind="mobility_error" if tb < pred_break - 1e-9 else "delay_underestimate"))
    return pd.DataFrame(out)


def late_delay_error(p):
    """For primaries delivered late: predicted vs real delay and, per hop, predicted vs real sender queue."""
    out = []
    for _, r in p[(p.cause == "late") | ((p.cause == "ok") & p.primDelivered.astype(bool))].iterrows():
        dh = fl(r.dhat); qh = fl(r.qHat); qt = fl(r.qTrue)
        real = r.primArr - r.tDec
        out.append(dict(tag=r.get("tag"), seed=r.get("seed"), msg=r.msg, late=r.cause == "late", predicted=r.TP, real=real,
                        err=real - r.TP, qHatSum=sum(qh), qTrueSum=sum(qt), flagged=bool(r.flag), nHops=len(dh)))
    return pd.DataFrame(out)


# ------------------------------------------------------------------ item 2: queue information
def queue_error(M, keys=("tag",)):
    """Per hop: predicted queue length at the sender (qHat) vs true queue length at decision time (qTrue)."""
    rows = []
    m = M[(M.strategy == "lifetime_rule") & (M.status == "sent")]
    for k, g in m.groupby(list(keys)):
        a, b = [], []
        for qh, qt in zip(g.qHat, g.qTrue):
            x, y = fl(qh), fl(qt)
            if len(x) == len(y): a += x; b += y
        a, b = np.array(a), np.array(b)
        if len(a) == 0: continue
        base = dict(zip(keys, k if isinstance(k, tuple) else (k,)))
        rows.append(dict(base, hops=len(a), trueMean=b.mean(), hatMean=a.mean(), bias=(a - b).mean(), mae=np.abs(a - b).mean(),
                         underShare=(a < b).mean(), overShare=(a > b).mean(), exactShare=(a == b).mean(),
                         corr=np.corrcoef(a, b)[0, 1] if a.std() > 0 and b.std() > 0 else np.nan))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ item 5: why LT == BR; does lifetime-based selection matter?
def lt_vs_br(M, keys=("tag",)):
    """Decision-by-decision comparison of lifetime_rule (LT, adds a copy) and better_single (BR, replaces the primary) and
    of the backup chosen by LT, ND (no_shared_relays) and SS (spatial_sep), on the same messages."""
    keys = list(keys); rows = []; sel = []
    for k, g in M[M.status == "sent"].groupby(keys):
        base = dict(zip(keys, k if isinstance(k, tuple) else (k,)))
        piv = {st: g[g.strategy == st].set_index(["seed", "msg"]) for st in STRAT}
        lt, br, po = piv["lifetime_rule"], piv["better_single"], piv["primary_only"]
        idx = lt.index.intersection(br.index).intersection(po.index)
        lt, br, po = lt.loc[idx], br.loc[idx], po.loc[idx]
        ltc, brc = lt["copy"].astype(bool), br["replaced"].astype(bool)
        same_primary = (lt.P == br.P) | (lt.P.isna() & br.P.isna())
        both = ltc & brc
        row = dict(base, n=len(idx), LTcopies=int(ltc.sum()), BRreplaced=int(brc.sum()), bothAct=int(both.sum()),
                   onlyLT=int((ltc & ~brc).sum()), onlyBR=int((~ltc & brc).sum()),
                   sameBackupWhenBothAct=int((lt.B[both] == br.B[both]).sum()),
                   LTrisk=int(lt.risk.astype(bool).sum()), LTrescued=int(lt.rescued.astype(bool).sum()) if "rescued" in lt else np.nan,
                   LTtimely=int(lt.timely.astype(bool).sum()), BRtimely=int(br.timely.astype(bool).sum()), POtimely=int(po.timely.astype(bool).sum()),
                   LTonlyBackup=int((lt.backTimely.astype(bool) & ~lt.primTimely.astype(bool)).sum()),
                   LTonlyPrimary=int((~lt.backTimely.astype(bool) & lt.primTimely.astype(bool) & ltc).sum()),
                   LTboth=int((lt.backTimely.astype(bool) & lt.primTimely.astype(bool) & ltc).sum()),
                   LTneither=int((~lt.backTimely.astype(bool) & ~lt.primTimely.astype(bool) & ltc).sum()),
                   discordantTimely=int((lt.timely.astype(bool) != br.timely.astype(bool)).sum()),
                   samePrimary=int(same_primary.sum()))
        rows.append(row)
        # selection: when LT, ND and SS all added a copy, did they pick the same route, and how did the backups fare?
        nd, ss = piv["no_shared_relays"], piv["spatial_sep"]
        i2 = lt.index.intersection(nd.index).intersection(ss.index)
        a, b, c = lt.loc[i2], nd.loc[i2], ss.loc[i2]
        allc = a["copy"].astype(bool) & b["copy"].astype(bool) & c["copy"].astype(bool)
        if allc.any():
            sel.append(dict(base, nAll=int(allc.sum()), LTeqND=int((a.B[allc] == b.B[allc]).sum()), LTeqSS=int((a.B[allc] == c.B[allc]).sum()),
                            NDeqSS=int((b.B[allc] == c.B[allc]).sum()), allSame=int(((a.B == b.B) & (b.B == c.B))[allc].sum()),
                            LTbackTimely=int(a.backTimely.astype(bool)[allc].sum()), NDbackTimely=int(b.backTimely.astype(bool)[allc].sum()),
                            SSbackTimely=int(c.backTimely.astype(bool)[allc].sum()),
                            LTtimely=int(a.timely.astype(bool)[allc].sum()), NDtimely=int(b.timely.astype(bool)[allc].sum()),
                            SStimely=int(c.timely.astype(bool)[allc].sum())))
    return pd.DataFrame(rows), pd.DataFrame(sel)


# ------------------------------------------------------------------ item 6: no-route recovery
def noroute_pairs():
    """(info, r, tag of the 'fail' run in suite info_channel, tag of the 'wait' run in suite noroute)"""
    out = []
    for im in ("hello", "hello_ch", "rreq_ch"):
        for r in (0, 64):
            out.append((im, r, f"{im}|r0" if r == 0 else f"{im}|r64|at_gen", f"{im}|r{r}|wait"))
    return out


def noroute_recovery(S0, M0, S1, M1):
    """fail (suite info_channel) vs wait (suite noroute), identical external conditions, paired by seed and message.
    recovered = no route under 'fail' and timely under 'wait'.  Delay = waiting before the first send (tDec - gen) and total delay."""
    rows = []
    for im, r, tf, tw in noroute_pairs():
        for st in STRAT:
            a = M0[(M0.tag == tf) & (M0.strategy == st)].set_index(["seed", "msg"])
            b = M1[(M1.tag == tw) & (M1.strategy == st)].set_index(["seed", "msg"])
            idx = a.index.intersection(b.index)
            if len(idx) == 0: continue
            a, b = a.loc[idx], b.loc[idx]
            nr = a.status == "noRoute"
            rec = nr & b.timely.astype(bool)
            fs = S0[(S0.tag == tf) & (S0.strategy == st)].set_index("seed"); ws = S1[(S1.tag == tw) & (S1.strategy == st)].set_index("seed")
            seeds = sorted(set(fs.index) & set(ws.index))
            d = (ws.TDR.loc[seeds] - fs.TDR.loc[seeds]).values
            ctrl = lambda x: (x.helloTx.fillna(0) + x.rreqTx.fillna(0) + x.rrepTx.fillna(0))
            ok_f, ok_w = a.timely.astype(bool), b.timely.astype(bool)
            rows.append(dict(info=im, r=r, strategy=st, msgs=len(idx), noRouteUnderFail=int(nr.sum()), recovered=int(rec.sum()),
                             recoveredShare=rec.sum() / max(1, nr.sum()), TDRfail=fs.TDR.loc[seeds].mean(), TDRwait=ws.TDR.loc[seeds].mean(),
                             dTDR=d.mean(), dTDRci=ci(d), seedsBetter=int((d > 1e-12).sum()), seedsWorse=int((d < -1e-12).sum()),
                             waitBeforeSendMedS=(b.tDec - b.gen)[rec].median() if rec.any() else np.nan,
                             waitBeforeSendP95S=(b.tDec - b.gen)[rec].quantile(0.95) if rec.any() else np.nan,
                             delayRecoveredMedS=b.delay[rec].median() if rec.any() else np.nan,
                             delayTimelyMedFailS=a.delay[ok_f].median(), delayTimelyMedWaitS=b.delay[ok_w].median(),
                             ctrlPktsPerMsgFail=(ctrl(fs).loc[seeds] / fs.nMsgs.loc[seeds]).mean(), ctrlPktsPerMsgWait=(ctrl(ws).loc[seeds] / ws.nMsgs.loc[seeds]).mean(),
                             rreqTxFail=fs.rreqTx.loc[seeds].mean(), rreqTxWait=ws.rreqTx.loc[seeds].mean(),
                             extraDataTxPerMsg=((ws.totalDataTx.loc[seeds] - fs.totalDataTx.loc[seeds]) / ws.nMsgs.loc[seeds]).mean()))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    suite = sys.argv[1]
    run = os.path.join(ROOT, "runs", "ctrl_" + suite)
    OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "tables")
    os.makedirs(OUT, exist_ok=True)
    S, M = load_suite(run)
    print(suite, "summary rows", len(S), "message rows", len(M))
    comp, ov = info_table(S)
    comp.to_csv(f"{OUT}/ctrl_{suite}_comparison.csv", index=False); ov.to_csv(f"{OUT}/ctrl_{suite}_overhead.csv", index=False)
    print(comp[["tag", "strategy", "n", "TDR", "TDR_ci", "dTDR_vs_primary", "dTDR_ci", "seedsBetter", "seedsWorse", "copies", "noRoute"]].round(4).to_string(index=False))
    print(ov.round(3).to_string(index=False))
    tm, caus, p = trigger_miss(M)
    tm.to_csv(f"{OUT}/ctrl_{suite}_trigger.csv", index=False); caus.to_csv(f"{OUT}/ctrl_{suite}_trigger_causes.csv", index=False)
    print(tm.round(3).to_string(index=False)); print(caus.to_string(index=False))
    rs = range_drop_split(p); rs.to_csv(f"{OUT}/ctrl_{suite}_range_drop_split.csv", index=False)
    if len(rs): print(rs.groupby(["tag", "kind"]).agg(n=("msg", "size"), flagged=("flagged", "sum"), breakErrMed=("breakError", "median")).to_string())
    lt, sel = lt_vs_br(M)
    lt.to_csv(f"{OUT}/ctrl_{suite}_lt_vs_br.csv", index=False); sel.to_csv(f"{OUT}/ctrl_{suite}_selection.csv", index=False)
    print(lt.to_string(index=False)); print(sel.to_string(index=False))
    qe = queue_error(M); qe.to_csv(f"{OUT}/ctrl_{suite}_queue_error.csv", index=False); print(qe.round(3).to_string(index=False))
    if suite == "noroute":
        S0, M0 = load_suite(os.path.join(ROOT, "runs", "ctrl_info_channel"))
        nr = noroute_recovery(S0, M0, S, M); nr.to_csv(f"{OUT}/ctrl_{suite}_recovery.csv", index=False); print(nr.round(4).to_string(index=False))
