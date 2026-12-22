# MATLAB port of the decision layer (docs/25)

**Status.** Ported and tested in **GNU Octave 8.4**; MATLAB itself was not available in the build environment. The code
uses plain functions/structs (no `arguments` blocks, no toolboxes, no `shortestpath`/`graph`), so it should run unchanged
in MATLAB, but that has not been verified there.

**Reference.** ns-3.44 (15 UAVs, AODV, 802.11b) remains the validated network simulator; its logs and the
Python/ns-3 results in `docs/20`-`docs/25` are the reference. This port reproduces only the **decision layer**
(what is sent, on which route) and does not simulate the network. No algorithmic change and no new parameter:
`fanet_config.m` holds the validated values.

| File | Port of |
|---|---|
| `fanet_config.m` | `fanet/config.py` values used in all validated runs (theta_M = 1.0 s, range 300 m, link cap 30 s, hop mean 2.81 ms, deadline 2 s, E1 tau 0.5) |
| `link_lifetime.m`, `route_feasibility.m` | `fanet/predict.py` (link lifetime, per-hop survival) |
| `route_eval.m` | `RouteEval` (backlog delay model, `Lcap`, feasibility = per-hop survival and arrival <= remaining deadline) |
| `adjacency_matrix.m`, `shortest_path_bfs.m`, `backup_candidates.m` | `fanet/graph.py` (BFS, neighbours in ascending index, first parent kept; backup pool) |
| `choose_strategy.m` | `fanet/strategies.py::choose` (primary_only, lifetime_rule = LT, always_copy, no_shared_relays, spatial_sep, better_single) |
| `e1_predict.m`, `e1_model.json` | E1 miss-probability model (docs/23); `e1_model.json` is the `logit`/`tau_E1` part of `docs/23_cal23.json` (hash recorded inside) |
| `lt_e1_decision.m` | LT+E1 and the matched random trigger (`lt23:` branch of the ns-3 driver) |
| `run_golden_tests.m` | equivalence test against decisions logged inside ns-3 runs |

**Conventions.** Node ids are 1-based in MATLAB (0-based in the JSON files; converted only in the test). `lt_e1_decision`
for the random trigger takes the uniform draw `u` as an argument, because NumPy's generator cannot be reproduced in
MATLAB; the test feeds the draw logged by the Python/ns-3 side.

**Run.** `cd matlab; octave-cli --no-gui -q --eval "run_golden_tests()"` (or `run_golden_tests` in MATLAB). About 30 s.

**Golden data.** `golden/decisions_ns3.json` (1,040 decisions, seeds 1-3, six strategies, inputs and outputs of `choose`
inside ns-3 runs) and `golden/decisions_lt23_ns3.json` (2,705 decisions, development seeds 5171-5172, scenarios mf24
base/zone8/hm, six strategies + LT+E1 + random; inputs are the *reported* view the decision saw: positions, velocities,
queues, ages, CBR estimates; outputs are copy route, risk, eligibility, extra trigger, miss probability). They were exported by
`ns3env/exp23/golden25.py` using `ns3env/exp23/strat23g.py`, a copy of the frozen `strat23.py` that only logs more
fields; `docs/25_golden_identity.json` shows that the copy reproduces the stored frozen-run results (copies, timely
share) for the runs that can be compared. Golden seeds are development seeds and carry no statistical weight.

**What equivalence means here.** Same inputs give the same decision: the test checks, for every logged decision, the
candidate pool and the BFS primary (where the primary came from the graph), the risk flag, the chosen copy route, the
replace flag, the E1 probability (max difference 2.2e-16) and the eligibility/extra-trigger flags. Mutation checks
(theta_M = 2 s, service scale 1.5, range 280 m) make the test fail, so it is sensitive. It does not show that a MATLAB
network simulation would reproduce ns-3 delivery statistics; that is not claimed and would require a separate validation.
