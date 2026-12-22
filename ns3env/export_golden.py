"""Golden decision vectors for the MATLAB port: inputs and outputs of every strategy decision in a few normal-load runs (calibration seeds)."""
import json, sys, os, ns3strat as S
out = []
for seed in (1, 2, 3):
    for st in S.STRATEGIES:
        snaps = []; S.run_one(seed, st, snaps=snaps); out += snaps
cfg = S.ns3_cfg()
manifest = dict(note="Decision inputs/outputs of fanet.strategies.choose inside ns-3 runs.  Seeds 1-3, rep 0, no background load.",
                cfg={k: getattr(cfg, k) for k in ("numUAVs", "communicationRange", "txTime", "macAccessMax", "delayModel", "serviceScale", "mobilityThreshold", "messageDeadline", "linkCap")},
                hop_mean_s=cfg.hop_mean(), tie_break="BFS, neighbours in ascending node index, first-discovered parent kept (fanet/graph.py)", n=len(out))
os.makedirs("../golden", exist_ok=True)
json.dump(dict(manifest=manifest, decisions=out), open("../golden/decisions_ns3.json", "w"))
print(manifest["n"], "decisions exported")
