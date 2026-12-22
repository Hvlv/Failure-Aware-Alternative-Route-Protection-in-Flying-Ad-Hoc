"""Tables for the six-strategy comparison.  All numbers computed from runs/strategy_*/summary.csv and messages.csv.
Seed is the unit of replication (10 calibration seeds); 95% CIs are t-intervals over seeds; paired differences are
strategy minus primary_only on the same seed (same external conditions)."""
import numpy as np, pandas as pd
from scipy import stats

STRAT = ["primary_only", "lifetime_rule", "always_copy", "no_shared_relays", "spatial_sep", "better_single"]


def ci(x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    return float(stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 1 else float("nan")


def comparison(summary, keys):
    """One row per (keys..., strategy): TDR mean, CI, paired diff vs primary_only with CI, resource cost, backup outcomes."""
    out = []
    for k, g in summary.groupby(keys):
        p = g[g.strategy == "primary_only"].set_index("seed")
        for st in STRAT:
            s = g[g.strategy == st].set_index("seed")
            if s.empty: continue
            diff = (s.TDR - p.TDR).reindex(p.index).values
            row = dict(zip(keys, k if isinstance(k, tuple) else (k,)))
            row.update(strategy=st, n=len(s), TDR=s.TDR.mean(), TDR_ci=ci(s.TDR), dTDR_vs_primary=diff.mean(), dTDR_ci=ci(diff),
                       seedsBetter=int((diff > 1e-12).sum()), seedsWorse=int((diff < -1e-12).sum()),
                       late=s.lateShare.mean(), noRoute=s.noRouteShare.mean(), delayP95=s.delayP95.median(),
                       copies=s.copies.mean(), riskFlags=s.riskFlags.mean(), unnecessary=s.unnecessary.mean(), rescued=s.rescued.mean(),
                       bothFail=s.bothFail.mean(), bothTimely=s.bothTimely.mean(),
                       extraDataPerMsg=(s.extraData / s.nMsgs).mean(), fgDataPerMsg=(s.fgData / s.nMsgs).mean(),
                       ctrlPerMsg=((s.fgAck + s.helloTx + s.rreqTx) / s.nMsgs).mean(), waitQperMsg=(s.waitQ / s.nMsgs).mean(),
                       util=s.utilMean.mean(), queue=s.queueMeanPerNode.mean(), collisionCount=s.collisionCount.mean())
            out.append(row)
    return pd.DataFrame(out)


def prediction_quality(messages, keys):
    """Risk flag (same trigger in all strategies) judged against the primary_only run's real outcome (paired)."""
    m = messages[(messages.strategy == "primary_only") & (messages.status == "sent")].copy()
    m["fail"] = ~m.primTimely.astype(bool)
    out = []
    for k, g in m.groupby(keys):
        f, ok = g[g.fail], g[~g.fail]
        row = dict(zip(keys, k if isinstance(k, tuple) else (k,)))
        row.update(sent=len(g), primaryFailed=len(f), flaggedAtRisk=int(g.risk.sum()),
                   failedAndFlagged=int(f.risk.sum()), okButFlagged=int(ok.risk.sum()),
                   recallOfFailures=(f.risk.mean() if len(f) else np.nan), flagRateAmongOk=(ok.risk.mean() if len(ok) else np.nan),
                   medianSlackFailed=f.slack.median() if len(f) else np.nan, medianSlackOk=ok.slack.median() if len(ok) else np.nan)
        out.append(row)
    return pd.DataFrame(out)
