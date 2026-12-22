# docs/24 — pre-declared design: does LT+E1 provide a reliable benefit, and under which conditions? (TEST9; written BEFORE any TEST9 run)

Scope fixed by the researcher: no new algorithm, no threshold change. LT+E1 = frozen LT machinery (Per-Hop Survival, Deadline Feasibility, Mobility Diversity θ_M = 1.0 s, largest A_M, ONE extra copy) + the extra trigger E1 P(miss) ≥ τ = 0.5 with the E1 logistic model and τ exactly as frozen in `docs/23_cal23.json` / `docs/23_freeze_manifest_lt.json` (hashes re-verified before the run; `strat23.py` and `pred23.py` are not edited). Previously frozen results (docs/20–23) are untouched. Python/ns-3 only; no MATLAB migration.

## 1. Seeds
TEST9 = 5231–5250 (20 fresh seeds, never used; `pools24.py` asserts disjointness from FIT5/TEST7/TEST8, all older pools and the final seeds). Same 20 seeds in every scenario and strategy (paired). TEST8 seeds (5211–5230) are not reused for new inference; TEST8 mf24 base/zone8 results are only cited as the earlier result.

## 2. Scenarios (7, 30-s workloads, info mode with 2-s reports, 15 UAVs, stock AODV)
`mf24 base`, `mf24 zone8` (replication of TEST8 on fresh seeds), `mf24 hm` (speeds 30–60 m/s), `mf24 hl1` (AODV AllowedHelloLoss 1, ActiveRouteTimeout 1 s), `mf24 nohello` (AODV hello off), `mf96 base`, `mf144 base`. (A combined mobility+AODV stress was not added: not requested, and no new scenario design is introduced.)
**Scenario verification (pre-declared criteria, measured on the primary_only runs of the same seeds, relative to `mf24 base`):**
* mf96 / mf144: share of messages whose route has a TRUE queue ≥ 3 at generation ≥ 2 × base, AND primary timely share below base.
* zone8: share of messages with true max queue ≥ 3 on the route ≥ 10 %.
* hm: unit-disc (R = 300 m) link-state change rate per node pair and second ≥ 1.25 × base (from POS logs), AND AODV RERR per run ≥ 1.25 × base.
* hl1 / nohello: AODV RREQ per run ≥ 1.5 × base AND RERR per run ≥ 1.5 × base.
A scenario that fails its criteria is still reported, labelled "intended behaviour not verified", and its results are not used to argue about that condition. (Note: the criteria were written knowing TEST7's verification table; they are not tuned to LT+E1 outcomes.)

## 3. Strategies (8 per scenario)
The six original strategies of docs/20 — PO `primary_only`, LT `lifetime_rule`, AC `always_copy`, NSR `no_shared_relays`, SS `spatial_sep`, BS `better_single` — plus LT+E1 (`lt23:E1@0.5`) plus RND, a random-copy control with a **genuinely matched budget**: same LT machinery, extra copy sent (when eligible = feasible backup with A_M ≥ θ_M and primary not flagged by LT) with probability p_s, where p_s = (extra copies LT+E1 realised in THAT seed and scenario) / (messages eligible in that run). RND runs after the E1 runs (stage 2). Realised copies per message and copy airtime of RND vs LT+E1 are reported; a residual budget difference is reported, not hidden.

## 4. Endpoints and statistics
Unit = seed; paired sign-flip permutation (20,000); paired bootstrap 95 % CI (10,000); Holm within family; "supported" = Holm p < 0.05 AND CI excludes 0 AND better direction.
* **Primary family (14 tests, Holm):** timely share (delivered ≤ 2 s, first arrival of either path) of LT+E1 − LT, and of LT+E1 − RND, in each of the 7 scenarios.
* **Secondary family (35 tests, Holm):** LT+E1 − each of PO, AC, NSR, SS, BS in each scenario.
* **Tertiary (one test each, reported separately):** the mean over the 7 scenarios of the per-seed differences (LT+E1 − LT, LT+E1 − RND), as the answer to "is the benefit reliable across conditions".
* **Cost:** copies per message and copy airtime (s per run), total channel airtime; rescues per extra copy.
* **Conditions under which it works:** descriptive, message-level (below) plus Spearman correlation across scenarios×seeds between the E1 benefit (LT+E1 − RND) and (a) primary miss rate, (b) E1 precision, (c) share of misses without a feasible backup.

## 5. Message-level mechanism analysis (all from per-message rows and trace logs; no assumptions)
For LT+E1 runs: messages with a route estimate; eligible = a feasible backup exists and LT did not flag the primary.
* Primary outcome per message (same run, primary path unaffected except through load): primary miss = primary not delivered within 2 s.
* Trigger quality: precision = P(primary miss | extra copy by E1); recall = share of primary misses (among eligible) that E1 triggered; same for LT's own trigger and for RND.
* Unnecessary copies: copies sent while the primary was timely; useless copies: both paths missed; rescues: primary missed and message timely via the copy. Rescue rate per extra copy.
* Failure causes: `ns3env/causes.py` classification of the primary path (ok, late_wait, late_net, lost_noroute, lost_mobility, lost_interference, lost_congestion, lost_routing, lost_other) and of the copy path, for (i) all primary misses, (ii) misses that were/were not triggered, (iii) misses that were/were not rescued; plus share of primary misses with NO feasible backup (upper bound on any copy-based remedy).
* Detection metrics reported per scenario with Wilson 95 % CIs pooled over seeds.

## 6. Novelty
Literature search (web, checked DOIs, papers not read in full marked) for failure/loss prediction combined with selective replication in DTN/MANET/FANET. Reported as what was found and not found; no novelty claim is made beyond what the search supports.
