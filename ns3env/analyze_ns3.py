"""Analysis of a suite: per-strategy means, paired differences vs primary_only and vs always_copy, seed-cluster bootstrap CIs."""
import sys, json, os, numpy as np, csv
HERE = os.path.dirname(os.path.abspath(__file__))
STR = ["primary_only", "lifetime_rule", "always_copy", "no_shared_relays", "spatial_sep", "better_single", "diag_samepath"]
def load(name):
    out = []
    for ln in open(os.path.join(HERE, "..", "runs", f"ns3_{name}", "results.jsonl")): out.append(json.loads(ln)["summary"])
    return out
def boot(vals_by_seed, B=4000, rng=np.random.default_rng(12345)):
    seeds = sorted(vals_by_seed); m = np.array([np.mean(vals_by_seed[s]) for s in seeds])
    idx = rng.integers(0, len(m), (B, len(m))); bs = m[idx].mean(1)
    return float(m.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))
def table(S, metric, group_keys):
    res = {}
    by = {}
    for s in S: by[(tuple(s[k] for k in group_keys), s["strategy"], s["seed"], s["rep"])] = s
    groups = sorted(set(k[0] for k in by))
    for gk in groups:
        for st in STR:
            v = {}
            for (g, stt, seed, rep), s in by.items():
                if g == gk and stt == st: v.setdefault(seed, []).append(s[metric])
            if v: res[(gk, st)] = boot(v)
    return res, groups, by
def paired(by, gk, a, b, metric):
    d = {}
    for (g, st, seed, rep), s in by.items():
        if g == gk and st == a:
            o = by.get((g, b, seed, rep))
            if o is not None: d.setdefault(seed, []).append(s[metric] - o[metric])
    return boot(d) if d else None
def report(name, group_keys=("r", "spread"), metrics=("timely_2s", "timely_1s", "timely_3s")):
    S = load(name); lines = [f"# Suite `{name}`: {len(S)} runs; seeds {sorted(set(s['seed'] for s in S))}; reps {sorted(set(s['rep'] for s in S))}", ""]
    rows = []
    for metric in metrics:
        res, groups, by = table(S, metric, group_keys)
        for gk in groups:
            lines.append(f"## {metric}   ({dict(zip(group_keys, gk))})")
            lines.append("| strategy | mean [95% CI over seeds] | diff vs primary_only | diff vs always_copy | copies/run | risk share |")
            lines.append("|---|---|---|---|---|---|")
            for st in STR:
                if (gk, st) not in res: continue
                m, lo, hi = res[(gk, st)]
                dp = paired(by, gk, st, "primary_only", metric) if st != "primary_only" else None
                da = paired(by, gk, st, "always_copy", metric) if st != "always_copy" else None
                cp = np.mean([s["copies"] + s["replaced"] for (g, stt, sd, rp), s in by.items() if g == gk and stt == st])
                rk = np.mean([s["risk_share"] for (g, stt, sd, rp), s in by.items() if g == gk and stt == st])
                f = lambda x: "—" if x is None else f"{x[0]:+.3f} [{x[1]:+.3f}, {x[2]:+.3f}]"
                lines.append(f"| {st} | {m:.3f} [{lo:.3f}, {hi:.3f}] | {f(dp)} | {f(da)} | {cp:.1f} | {rk:.3f} |")
                rows.append(dict(metric=metric, group=str(dict(zip(group_keys, gk))), strategy=st, mean=m, lo=lo, hi=hi,
                                 d_vs_primary=None if dp is None else dp[0], d_vs_primary_lo=None if dp is None else dp[1], d_vs_primary_hi=None if dp is None else dp[2],
                                 d_vs_always=None if da is None else da[0], copies_per_run=cp, risk_share=rk))
            lines.append("")
    outdir = os.path.join(HERE, "..", "runs", f"ns3_{name}")
    open(os.path.join(outdir, "report.md"), "w").write("\n".join(lines))
    with open(os.path.join(outdir, "report.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    return "\n".join(lines)
if __name__ == "__main__":
    print(report(sys.argv[1]))
