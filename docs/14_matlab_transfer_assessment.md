# 14. Assessment: how the validated implementation could eventually move to MATLAB

> **STATUS 2026-12-20: CANCELLED.** The MATLAB migration was dropped by decision of the project owner. Python + ns-3.44 executed in Google Colab is the final research environment (`docs/26_reproduction_guide.md`). This document is kept only as a record of the earlier plan.


Status: ASSESSMENT ONLY. Nothing was migrated and nothing here was run in MATLAB (no MATLAB is available in this workspace). Migration starts only after the methodology is frozen and you give the go-ahead (ground rule). The earlier plan `06_matlab_migration_plan.md` still applies to the netsim; this note adds what changes now that the environment is ns-3.

## 1. Which parts transfer

| Part | Size | Transfers? | How it would be checked |
|---|---|---|---|
| Strategy decision: `fanet/strategies.py` (109 lines), `fanet/predict.py` (45), `fanet/graph.py` (88); `RouteEval`, `choose`, `backup_candidates_A`, `select_primary_A` | ~240 lines, pure NumPy (norm, cumsum, argmin, BFS) | Yes, directly. It is plain array maths with no simulator dependence | `golden/decisions_ns3.json` holds 1,040 decision snapshots (positions, velocities, queue lengths, primary, candidates, decision, chosen copy) taken from real ns-3 runs. The Python replay gives 0 mismatches today; a MATLAB port must reproduce the same 1,040 decisions exactly (rung 4 of the ladder in 06) |
| Statistics and tables (`analyze_ns3.py`, `diag_ns3.py`, cluster bootstrap) | small | Yes | Compare the report CSVs to 1e-9 |
| Figures | small | Yes (re-draw) | by eye |
| ns-3 environment (stock AODV, 802.11b DCF, Gauss-Markov, ARP, the raw source-routed forwarder in C++) | ns-3 itself plus 152 lines of our C++ | NO, not as MATLAB code. MATLAB has no AODV model and no stock 802.11 DCF with this MAC/ARP/queue behaviour; re-implementing them would create a different environment and discard the validation in `13_ns3_validation.md` | see options below |

## 2. Known porting traps (all already hit in Python)

- Breadth-first search tie-break: neighbours in ascending node index, first-discovered parent. MATLAB `shortestpath` / `graph` may choose another equal-length route; a decision port must reimplement BFS exactly or read routes from the golden file.
- Indexing: the Python code uses 0-based node ids (gateway = 14); routes in the golden file are 0-based.
- Floating-point: lifetimes come from a quadratic with a square root; compare to 1e-9 s, never exactly. Ties in `argmin` return the first index in both languages.
- Random streams: Python/NumPy and MATLAB streams differ. The ns-3 runs here do not need MATLAB randomness (ns-3 owns all randomness); only the foreground source list uses a NumPy stream seeded with [seed, 2], so export that list instead of regenerating it.

## 3. Options for the environment, with what each costs

| Option | What it means | Cost / risk |
|---|---|---|
| A. Keep ns-3 + Python as the simulation engine; MATLAB only for analysis | MATLAB reads `runs/ns3_*/results.jsonl` (or the CSVs) | Lowest risk. Nothing re-validated. Does not give a MATLAB-native simulator |
| B. MATLAB calls the Python implementation through `pyenv` | MATLAB's Python interface runs `ns3strat.run_one`. cppyy (the ns-3 binding) inside MATLAB's embedded Python is untested here and may fail | Medium risk; needs a one-day trial on a machine with MATLAB. The two-process variant (MATLAB writes a config file, Python runs, MATLAB reads results) avoids the cppyy question |
| C. MATLAB owns the decision logic, ns-3 stays external (co-simulation) | MATLAB `choose` port is called per message with the state that ns-3 exports (positions, velocities, queue lengths) and returns the copy route | The per-message loop needs low-latency exchange (file or socket); 61 messages x 6 strategies x 10 seeds x reps is feasible. Needs the golden-vector check first |
| D. Re-implement AODV + 802.11 in MATLAB | New simulator | Not recommended: months of work, loses the published stock behaviour that is the point of using ns-3 |

Recommendation: A for results, C only if a MATLAB deliverable is required. Either is gated on (1) a frozen methodology, (2) your go-ahead, (3) the golden-vector replay passing in MATLAB.

## 4. Minimal checklist when the go-ahead comes

1. Export from the Python side: `golden/decisions_ns3.json` (done), the foreground message lists for seeds 1-10, and the three suite CSVs.
2. Port `graph.py` -> `predict.py` -> `strategies.py` in that order; after each, compare against the golden file (adjacency, routes, lifetimes to 1e-9, decisions exactly).
3. Port the analysis scripts and compare the report CSVs.
4. Only then decide between options A, B and C.
5. The 30 final-evaluation seeds (1001-1030) are run once, after freezing, in whichever environment is chosen; they must not be used to decide between the options.
