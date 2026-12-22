"""Reproducibility check: recompute a few finished tasks from scratch and compare with the stored raw data.
Passes only if every numeric summary field (except wall-clock `runSeconds`) and every per-message row is identical.
Usage: python experiments/check_reproduce.py   (about 1-2 min; run it in Colab to confirm that Colab reproduces the local numbers)"""
import os, sys, gzip, json, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "experiments"))
import ctrl_suites as cs

CHECKS = [("info_channel", "hello_ch|r0", 1), ("info_channel", "rreq_ch|r0", 2), ("info_channel", "oracle|r0", 3)]


def same(a, b):
    if isinstance(a, float) or isinstance(b, float):
        try:
            return (a is None and b is None) or (a == b) or (math.isnan(a) and math.isnan(b)) or abs(a - b) <= 1e-12 * max(1, abs(a))
        except TypeError:
            return a == b
    return a == b


bad = 0
for suite, tag, seed in CHECKS:
    var = next(v for v in cs.variants(suite) if v["tag"] == tag)
    ss, mm = cs.task((suite, seed, var))
    ss = json.loads(json.dumps(ss, default=lambda o: None if o != o else (o.item() if hasattr(o, "item") else str(o))))
    mm = json.loads(json.dumps(mm, default=lambda o: None if o != o else (o.item() if hasattr(o, "item") else str(o))))
    ref = json.load(gzip.open(cs.tag_file(os.path.join(ROOT, "runs", "ctrl_" + suite), tag, seed), "rt"))
    diffs = 0
    for a, b in zip(ss, ref["summary"]):
        for k in set(a) | set(b):
            if k != "runSeconds" and not same(a.get(k), b.get(k)):
                diffs += 1
    for a, b in zip(mm, ref["messages"]):
        for k in set(a) | set(b):
            if not same(a.get(k), b.get(k)):
                diffs += 1
    ok = diffs == 0 and len(ss) == len(ref["summary"]) and len(mm) == len(ref["messages"])
    bad += not ok
    print(f"{tag} seed {seed}: {len(ss)} summary rows, {len(mm)} message rows, {diffs} differences -> {'IDENTICAL' if ok else 'DIFFERENT'}", flush=True)
print("REPRODUCTION", "PASSED" if bad == 0 else f"FAILED ({bad} task(s) differ)")
sys.exit(1 if bad else 0)
