"""Figures from the suites (reads runs/ns3_*/results.jsonl).  Plain matplotlib; colour-blind-safe palette; strategies also differ by marker."""
import os, sys, json, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analyze_ns3 as A
OUT = os.path.join(HERE, "..", "figures"); os.makedirs(OUT, exist_ok=True)
STY = {"primary_only": ("#6B6B6B", "o"), "lifetime_rule": ("#0072B2", "s"), "always_copy": ("#D55E00", "^"),
       "no_shared_relays": ("#009E73", "D"), "spatial_sep": ("#CC79A7", "v"), "better_single": ("#E69F00", "P")}
NAME = {"primary_only": "primary only", "lifetime_rule": "lifetime rule (LT)", "always_copy": "always copy", "no_shared_relays": "no shared relays", "spatial_sep": "spatial separation", "better_single": "better single"}
plt.rcParams.update({"font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9, "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8,
                     "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 300, "savefig.bbox": "tight"})
def load(name):
    p = os.path.join(HERE, "..", "runs", f"ns3_{name}", "results.jsonl"); return A.load(name) if os.path.exists(p) else []
def stat(S, metric, **flt):
    res = {}
    for st in A.STR:
        v = {}
        for s in S:
            if s["strategy"] == st and all(s[k] == val for k, val in flt.items()): v.setdefault(s["seed"], []).append(s[metric])
        if v: res[st] = A.boot(v)
    return res
SUF = os.environ.get("FANET_SUFFIX", "")
normal = load("normal" + SUF); cb = load("congested_burst" + SUF); cu = load("congested_uniform" + SUF)
rs = sorted(set(x["r"] for x in cb)) if cb else []
levels = [("0", normal, dict(r=0))] + [(str(r), cb, dict(r=r, spread="burst")) for r in rs] + ([("256\n(uniform)", cu, dict(r=256))] if cu else [])
levels = [l for l in levels if l[1]]
for metric, fname, ttl in (("timely_2s", f"ns3_fig1_timely_2s{SUF}.png", "Messages delivered within the 2 s deadline"),):
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw=dict(width_ratios=[1, 1.5], wspace=0.5))
    a = ax[0]; res = stat(normal, metric, r=0); order = [s for s in A.STR if s in NAME]
    for i, st in enumerate(order):
        if st not in res: continue
        m, lo, hi = res[st]; c, mk = STY[st]
        a.errorbar(m, i, xerr=[[m - lo], [hi - m]], fmt=mk, color=c, ms=5, capsize=2, lw=1)
        cp = np.mean([s["copies"] + s["replaced"] for s in normal if s["strategy"] == st])
        a.text(0.995, i, f"{cp:.0f}" if cp >= 10 else f"{cp:.1f}", transform=a.get_yaxis_transform(), va="center", ha="right", fontsize=8, color="#444444")
    a.set_yticks(range(len(order))); a.set_yticklabels([NAME[s] for s in order]); a.invert_yaxis()
    a.set_xlabel("on time within 2 s (95% CI)"); a.set_xlim(0.6, 0.9)
    a.text(0.995, -0.9, "copies\nper run", transform=a.get_yaxis_transform(), va="center", ha="right", fontsize=7, color="#444444")
    a.set_title("Normal load", loc="left")
    b = ax[1]
    burst = [l for l in levels if not l[0].endswith("(uniform)")]; unif = [l for l in levels if l[0].endswith("(uniform)")]
    xb = np.arange(len(burst)); xu = len(burst) + 0.6
    for st in order:
        c, mk = STY[st]; lw = 1.8 if st in ("lifetime_rule", "always_copy") else 1.0
        ys = []; lo = []; hi = []
        for lab, S, flt in burst:
            r_ = stat(S, metric, **flt).get(st); ys.append(r_[0]); lo.append(r_[1]); hi.append(r_[2])
        b.plot(xb, ys, marker=mk, color=c, lw=lw, ms=4, label=NAME[st]); b.fill_between(xb, lo, hi, color=c, alpha=0.08 if st not in ("lifetime_rule", "always_copy") else 0.15, lw=0)
        for lab, S, flt in unif:
            r_ = stat(S, metric, **flt).get(st)
            if r_: b.errorbar(xu, r_[0], yerr=[[r_[0] - r_[1]], [r_[2] - r_[0]]], fmt=mk, color=c, ms=4, capsize=2, lw=1)
    b.axvline(len(burst) - 0.5 + 0.05, color="#999999", lw=0.8, ls=":")
    b.set_xticks(list(xb) + ([xu] if unif else [])); b.set_xticklabels([l[0] for l in burst] + (["256"] if unif else []))
    b.text(np.mean(xb), 1.0, "all r copies at the generation instant", ha="center", va="bottom", fontsize=7.5, color="#444444")
    if unif: b.text(xu, 1.0, "spread over 2 s", ha="center", va="bottom", fontsize=7.5, color="#444444")
    b.set_xlabel("background copies per foreground message (r)"); b.set_ylabel("on time within 2 s"); b.set_ylim(0, 1.0)
    b.set_title("Replication-based background load", loc="left", pad=14)
    b.legend(frameon=False, loc="lower left", ncol=2, fontsize=7.5)
    for x, l in zip("ab", ax): l.text(-0.12 if x == "b" else -0.55, 1.05, x, transform=l.transAxes, fontweight="bold", fontsize=11)
    fig.savefig(os.path.join(OUT, fname)); plt.close(fig); print("wrote", fname)
