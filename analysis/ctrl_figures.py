"""Figures for the control-plane round.  Plain matplotlib (no helper imports).  Reads runs/ctrl_*/tasks via ctrl_suites.load_suite.
All numbers plotted are computed from those files; seed is the unit of replication, error bars are 95 % t-intervals over seeds."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "experiments")); sys.path.insert(0, os.path.join(ROOT, "analysis"))
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ctrl_suites import load_suite
from ctrl_analysis import comparison, ci, trigger_miss, range_drop_split, lt_vs_br, noroute_recovery

plt.rcParams.update({"font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9, "xtick.labelsize": 7, "ytick.labelsize": 7,
                     "legend.fontsize": 7, "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 300,
                     "savefig.bbox": "tight", "legend.frameon": False, "axes.titleweight": "regular", "axes.titlelocation": "left"})
FIG = os.path.join(ROOT, "figures"); os.makedirs(FIG, exist_ok=True)
C = dict(oracle="#6B6B6B", hello="#0072B2", hello_ch="#009E73", rreq_ch="#D55E00", accent="#CC79A7", grey="#BBBBBB")


def run(s):
    d = os.path.join(ROOT, "runs", "ctrl_" + s)
    return load_suite(d) if os.path.isdir(os.path.join(d, "tasks")) else (None, None)


def per_seed(S, tag, st, col="TDR"):
    return S[(S.tag == tag) & (S.strategy == st)].sort_values("seed")[col].values


def mean_ci(x):
    return float(np.mean(x)), ci(x)


# ---------------------------------------------------------------- figure 1: information models, replica timing, discovery
def fig_info():
    S, M = run("info_channel")
    if S is None: return
    ims = ["oracle", "hello", "hello_ch", "rreq_ch"]
    lab = {"oracle": "oracle", "hello": "Hello\nanalytic", "hello_ch": "Hello\nchannel", "rreq_ch": "RREQ\nchannel"}
    loads = [("r0", "no replicas (LIT-REF)", "#BBBBBB"), ("r64|after_discovery", "64 replicas after discovery", "#56B4E9"), ("r64|at_gen", "64 independent replicas at generation", "#E69F00")]
    fig, ax = plt.subplots(1, 3, figsize=(7.2, 3.1), gridspec_kw=dict(width_ratios=[1.5, 1, 1]))
    w = 0.26
    for j, (k, name, col) in enumerate(loads):
        m, e = [], []
        for im in ims:
            tag = f"{im}|r0" if k == "r0" else f"{im}|{k}"
            a, b = mean_ci(per_seed(S, tag, "primary_only")); m.append(a); e.append(b)
        ax[0].bar(np.arange(4) + (j - 1) * w, m, w, yerr=e, color=col, label=name, capsize=1.5, error_kw=dict(lw=0.7))
    ax[0].set_xticks(range(4)); ax[0].set_xticklabels([lab[i] for i in ims]); ax[0].set_ylabel("primary-only delivery ratio (TDR)")
    ax[0].set_title("a  Delivery with realistic information"); ax[0].set_ylim(0, 1.0); h0, l0 = ax[0].get_legend_handles_labels()
    # b: RREQ discovery success by timing
    d = S[(S.strategy == "primary_only") & S.tag.str.startswith("rreq_ch")].copy()
    d["succ"] = d.discOK / d.discStarted
    names = [("rreq_ch|r0", "none"), ("rreq_ch|r64|after_discovery", "after\ndisc."), ("rreq_ch|r64|at_gen", "at\ngen.")]
    vals = [mean_ci(d[d.tag == t].succ.values) for t, _ in names]
    ax[1].bar(range(3), [v[0] for v in vals], yerr=[v[1] for v in vals], color=["#BBBBBB", "#56B4E9", "#E69F00"], capsize=1.5, error_kw=dict(lw=0.7))
    ax[1].set_xticks(range(3)); ax[1].set_xticklabels([n for _, n in names]); ax[1].set_ylim(0, 1.05)
    ax[1].set_ylabel("route discoveries that succeed"); ax[1].set_title("b  RREQ discovery"); ax[1].set_xlabel("64 replicas injected")
    # c: overhead of Hello on the channel
    h = S[(S.strategy == "primary_only") & S.tag.str.startswith("hello_ch")]
    t = ["hello_ch|r0", "hello_ch|r64|at_gen"]
    air = [mean_ci(h[h.tag == x].ctrlAirShare.values * 100) for x in t]
    loss = [mean_ci(h[h.tag == x].bcLossShare.values * 100) for x in t]
    x = np.arange(2)
    ax[2].bar(x - 0.18, [a for a, _ in air], 0.36, yerr=[b for _, b in air], color=C["hello_ch"], label="air time per node (%)", capsize=1.5, error_kw=dict(lw=0.7))
    ax[2].bar(x + 0.18, [a for a, _ in loss], 0.36, yerr=[b for _, b in loss], color="#999999", label="Hello receptions lost (%)", capsize=1.5, error_kw=dict(lw=0.7))
    ax[2].set_xticks(x); ax[2].set_xticklabels(["no replicas", "64 replicas"]); ax[2].set_title("c  Hello overhead"); ax[2].set_ylim(0, 13); ax[2].legend(fontsize=7, loc="upper left", handlelength=1.2)
    fig.tight_layout(rect=(0, 0.07, 1, 1)); fig.legend(h0, l0, loc="lower left", ncol=3, fontsize=7, columnspacing=1.2, handlelength=1.2, bbox_to_anchor=(0.02, 0.0)); fig.savefig(os.path.join(FIG, "ctrl_info_models.png")); plt.close(fig)


# ---------------------------------------------------------------- figure 2: why the trigger misses failures
def fig_trigger():
    S, M = run("info_channel")
    if S is None: return
    tags = ["oracle|r64|at_gen", "hello_ch|r64|at_gen", "oracle|r64|after_discovery", "hello_ch|r64|after_discovery", "hello_ch|r0"]
    short = {"oracle|r64|at_gen": "oracle\nat gen.", "hello_ch|r64|at_gen": "Hello\nat gen.", "oracle|r64|after_discovery": "oracle\nafter disc.",
             "hello_ch|r64|after_discovery": "Hello\nafter disc.", "hello_ch|r0": "Hello\nr=0"}
    Mp = M[M.tag.isin(tags)]
    tm, caus, p = trigger_miss(Mp)
    rs = range_drop_split(p)
    rows = []
    for t in tags:
        pf = p[(p.tag == t) & p.fail]
        r_ = rs[rs.tag == t]
        n_col = int((pf.cause == "collision_drop").sum())
        n_mob = int((r_.kind == "mobility_error").sum()); n_del = int((r_.kind == "delay_underestimate").sum())
        fl_ = pf[pf.flag]
        rows.append(dict(tag=t, collision=n_col, mobility=n_mob, delay=n_del, flagged=len(fl_), failed=len(pf)))
    D = pd.DataFrame(rows)
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw=dict(width_ratios=[1.3, 1]))
    x = np.arange(len(tags)); bot = np.zeros(len(tags))
    for col, name, c in [("collision", "collision drop (retries exhausted)", "#E69F00"), ("delay", "link expired while packet waited (delay under-predicted)", "#56B4E9"),
                         ("mobility", "link broke earlier than predicted (stale/changed motion)", "#CC79A7")]:
        ax[0].bar(x, D[col], bottom=bot, color=c, label=name, width=0.6); bot += D[col].values
    ax[0].scatter(x, D.flagged, marker="_", s=420, color="k", zorder=5, lw=1.6, label="flagged by the risk trigger (before failing)")
    ax[0].set_xticks(x); ax[0].set_xticklabels([short[t] for t in tags], fontsize=7); ax[0].set_ylabel("failed primaries (10 seeds)"); ax[0].set_ylim(0, 80)
    ax[0].set_title("a  Why primaries failed (r=64 unless stated)"); ax[0].legend(fontsize=7, loc="upper right", handlelength=1.2, markerscale=0.6)
    # b: counterfactual guard margin (NOT part of the method)
    marg = [0, 0.5, 1, 2, 5, 10]
    for t, c, ls in [("oracle|r64|at_gen", "#6B6B6B", "-"), ("hello_ch|r64|at_gen", "#009E73", "-"), ("hello_ch|r0", "#D55E00", "--")]:
        g = tm[tm.tag == t].iloc[0]
        ax[1].plot([g[f"flagRate@m{m:g}"] * 100 for m in marg], [g[f"recall@m{m:g}"] * 100 for m in marg], marker="o", ms=3, color=c, ls=ls, label=short[t].replace("\n", " ") + ("" if t.endswith("r0") else " (r=64)"))
    ax[1].set_xlabel("messages flagged (%)"); ax[1].set_ylabel("failures flagged (%)"); ax[1].set_title("b  Counterfactual guard margin")
    ax[1].legend(fontsize=7); ax[1].set_xlim(0, 85); ax[1].set_ylim(0, 105)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "ctrl_trigger_misses.png")); plt.close(fig)
    D.to_csv(os.path.join(ROOT, "tables", "ctrl_fig_trigger_counts.csv"), index=False)


# ---------------------------------------------------------------- figure 3: queue information
def fig_queue():
    S1, _ = run("queue_info"); S2, _ = run("queue_flows")
    if S1 is None or S2 is None: return
    S1 = S1[S1.rParam == 64]
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.6), sharey=True)
    for a, S, order, title in [(ax[0], S1, ["ideal", "local", "table", "delayed0.1", "delayed0.5", "delayed1", "none", "unloaded"], "a  Burst of 64 copies at the source"),
                               (ax[1], S2, ["ideal", "local", "table", "delayed0.5", "none"], "b  Independent flows (256 per slot)")]:
        pre = "q=" if S is S1 else "flows256|q="
        m, e = [], []
        for q in order:
            tag = (f"q={q}|r64" if S is S1 else f"flows256|q={q}")
            d = per_seed(S, tag, "lifetime_rule") - per_seed(S, tag, "primary_only")
            m.append(d.mean() * 100); e.append(ci(d) * 100)
        a.bar(range(len(order)), m, yerr=e, color=["#009E73" if q in ("ideal", "local", "table") else "#BBBBBB" for q in order], capsize=1.5, error_kw=dict(lw=0.7))
        a.set_xticks(range(len(order))); a.set_xticklabels(order, rotation=40, ha="right"); a.set_title(title)
        a.axhline(0, color="k", lw=0.6)
    ax[0].set_ylabel("TDR gain of LT over primary-only (pp)")
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "ctrl_queue_information.png")); plt.close(fig)


# ---------------------------------------------------------------- figure 4: no-route recovery
def fig_noroute():
    S0, M0 = run("info_channel"); S1, M1 = run("noroute")
    if S1 is None: return
    S0 = S0.copy(); S1 = S1.copy()
    for t in S0.tag.unique():
        base = t if t.endswith("|r0") or "|at_gen" in t else None
    pairs = []
    for im in ("hello", "hello_ch", "rreq_ch"):
        for r, tfail in ((0, f"{im}|r0"), (64, f"{im}|r64|at_gen")):
            pairs.append((im, r, tfail, f"{im}|r{r}|wait"))
    fig, ax = plt.subplots(1, 3, figsize=(7.2, 3.0), gridspec_kw=dict(width_ratios=[1.2, 1, 1.2]))
    lab = []
    for i, (im, r, tf, tw) in enumerate(pairs):
        a = per_seed(S0, tf, "primary_only"); b = per_seed(S1, tw, "primary_only")
        ax[0].bar(i - 0.2, a.mean(), 0.4, color="#BBBBBB", yerr=ci(a), capsize=1.2, error_kw=dict(lw=0.6))
        ax[0].bar(i + 0.2, b.mean(), 0.4, color=C[im], yerr=ci(b), capsize=1.2, error_kw=dict(lw=0.6))
        lab.append({"hello": "Hello\nan.", "hello_ch": "Hello\nch.", "rreq_ch": "RREQ\nch."}[im] + f"\nr={r}")
    ax[0].set_xticks(range(6)); ax[0].set_xticklabels(lab, fontsize=7); ax[0].set_ylabel("primary-only TDR"); ax[0].set_ylim(0.3, 1.0)
    ax[0].set_title("a  fail (grey) vs wait (colour)")
    # b/c: recovered messages and their delay, from per-message logs (primary_only)
    rr, dd, cc = [], [], []
    for im, r, tf, tw in pairs:
        a = M0[(M0.tag == tf) & (M0.strategy == "primary_only")].set_index(["seed", "msg"])
        b = M1[(M1.tag == tw) & (M1.strategy == "primary_only")].set_index(["seed", "msg"])
        idx = a.index.intersection(b.index); a, b = a.loc[idx], b.loc[idx]
        nr = a.status == "noRoute"; rec_ = nr & b.timely.astype(bool)
        rr.append((int(nr.sum()), int(rec_.sum())))
        dd.append(((b.tDec - b.gen)[rec_]).values * 1e3)
        s_ = S1[(S1.tag == tw) & (S1.strategy == "primary_only")]; s0 = S0[(S0.tag == tf) & (S0.strategy == "primary_only")]
        cc.append(((s_.helloTx + s_.rreqTx + s_.rrepTx.fillna(0)).mean() - (s0.helloTx + s0.rreqTx + s0.rrepTx.fillna(0)).mean()) / 61.0)
    ax[1].bar(range(6), [x[0] for x in rr], 0.4, color="#BBBBBB", label="no route under 'fail'")
    ax[1].bar(range(6), [x[1] for x in rr], 0.4, color="#009E73", label="recovered under 'wait'")
    ax[1].set_xticks(range(6)); ax[1].set_xticklabels(lab, fontsize=7); ax[1].set_ylabel("messages (10 seeds)"); ax[1].legend(fontsize=7); ax[1].set_title("b  Recovery")
    bp = ax[2].boxplot([d if len(d) else [np.nan] for d in dd], showfliers=True, widths=0.5, flierprops=dict(ms=2))
    ax[2].set_xticklabels(lab, fontsize=7); ax[2].set_ylabel("extra waiting before first send (ms)"); ax[2].set_yscale("log"); ax[2].set_title("c  Added delay of recovered messages")
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "ctrl_noroute_recovery.png")); plt.close(fig)


# ---------------------------------------------------------------- figure 5: LT vs BR and selection quality (forced trigger)
def fig_select():
    S, M = run("select")
    if S is None: return
    tags = ["oracle|r0|forced", "oracle|r64|at_gen|forced", "hello_ch|r0|forced", "hello_ch|r64|at_gen|forced"]
    names = {"lifetime_rule": "LT (max A_M)", "no_shared_relays": "ND (earliest, node-disjoint)", "spatial_sep": "SS (max separation)", "better_single": "BR (replace)"}
    cols = {"lifetime_rule": "#009E73", "no_shared_relays": "#0072B2", "spatial_sep": "#CC79A7", "better_single": "#E69F00"}
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.7))
    w = 0.2
    for j, st in enumerate(names):
        g, e = [], []
        for t in tags:
            d = per_seed(S, t, st) - per_seed(S, t, "primary_only"); g.append(d.mean() * 100); e.append(ci(d) * 100)
        ax[0].bar(np.arange(4) + (j - 1.5) * w, g, w, yerr=e, color=cols[st], label=names[st], capsize=1.2, error_kw=dict(lw=0.6))
    ax[0].set_xticks(range(4)); ax[0].set_xticklabels(["oracle\nno replicas", "oracle\n64 repl.", "Hello\nno replicas", "Hello\n64 repl."], fontsize=7)
    ax[0].set_ylabel("gain over primary-only (percentage points)"); ax[0].set_title("a  Gain with the trigger forced on"); ax[0].set_ylim(-5, 15); ax[0].legend(fontsize=7, ncol=2, loc="upper left", handlelength=1.2, columnspacing=1.0)
    # b: backup timely share when primary failed (rescue rate)
    for j, st in enumerate(names):
        v = []
        for t in tags:
            m = M[(M.tag == t) & (M.strategy == st) & (M.status == "sent")]
            f = m[~m.primTimely.astype(bool) & m["copy"].astype(bool)]
            v.append(f.backTimely.astype(bool).mean() * 100 if len(f) else np.nan)
        ax[1].bar(np.arange(4) + (j - 1.5) * w, v, w, color=cols[st])
    ax[1].set_xticks(range(4)); ax[1].set_xticklabels(["oracle\nno replicas", "oracle\n64 repl.", "Hello\nno replicas", "Hello\n64 repl."], fontsize=7)
    ax[1].set_ylabel("rescue rate (%)"); ax[1].set_title("b  Rescue rate of each selection rule"); ax[1].set_ylim(0, 100)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "ctrl_selection_quality.png")); plt.close(fig)


if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "tables"), exist_ok=True)
    for f in (fig_info, fig_trigger, fig_queue, fig_noroute, fig_select):
        try: f(); print("ok", f.__name__)
        except Exception as ex:
            import traceback; print("FAILED", f.__name__, repr(ex)); traceback.print_exc()
