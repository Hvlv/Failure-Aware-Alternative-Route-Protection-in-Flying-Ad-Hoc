# docs/28 Source-routing control (V4.3, review finding P1): pre-declared design (written and hashed BEFORE any run of the SRC pool)

Date written: 2026-12-20 (21:45 Riyadh), after VAL10 (docs/25) and BSE (docs/27). Nothing about E1 (`docs/23_cal23.json`), tau = 0.5, LT, the candidate generation, the feasibility gates or any frozen result is changed. This is an additional, independent control experiment. It does not re-open the VAL10 or BSE families.

## Question
In BSE, replacement (BS+E1) beat duplication (LT+E1) by 1.17 points. In both arms the backup is source-routed (outside AODV); in LT+E1 the primary goes through stock AODV, in BS+E1 the primary is dropped for triggered messages. Replacement therefore also removes the AODV-forwarded primary from the channel, and BSE cannot say how much of its result comes from the forwarding mechanism (source route versus AODV) and how much from the strategy (duplicate versus replace). This control separates the two.

## Arms (six; same trigger, same candidates, same frozen E1, same gates in every arm that has a trigger)
| code | strategy name | untriggered messages | triggered messages |
|---|---|---|---|
| PO | `primary_only` | primary via stock AODV | (no trigger) |
| SRPO | `lt23:SRPO@0.5` | primary **source-routed** along the primary-route estimate P | (no trigger; no copy) |
| DUP-A | `lt23:E1@0.5` (= LT+E1, unchanged code) | primary via AODV | primary via AODV **plus** source-routed backup |
| REP-A | `lt23:BSE1@0.5` (= BS+E1, unchanged code) | primary via AODV | backup source-routed **instead of** the primary |
| DUP-S | `lt23:SRE1@0.5` | primary source-routed along P | primary source-routed along P **plus** source-routed backup |
| REP-S | `lt23:SRBSE1@0.5` | primary source-routed along P | backup source-routed **instead of** the primary |

P is the primary-route estimate that the decision logic already evaluates (the source's own AODV next hop, completed over the reported-state graph; `local_primary` in `strat23.py`). If no P exists the message falls back to stock AODV in every arm (the share is reported). In DUP-S and REP-S the trigger (LT risk flag OR frozen E1 miss probability >= 0.5), candidate generation, feasibility gates (survival, deadline, A_M >= 1 s) and the max-A_M backup selection are the same code as in DUP-A and REP-A; the only differences are (i) how an untriggered or kept primary is forwarded and (ii) in REP-S/REP-A the replacement flag. DUP-A and REP-A are the stored strategies; they are re-run on the fresh seeds so that all six arms are paired on identical seeds. Their code paths are checked to be identical to the stored BSE runs (`ns3env/exp23/test28.py`).

Implementation: `ns3env/exp23/strat28.py` (reads the frozen `strat23.py` and patches it in memory; no frozen file is modified), `suite28.py`, `pools28.py`, `analysis28.py`.

## Data
Seeds 5501-5520 (20 fresh seeds, asserted disjoint from every earlier pool). Seven BSE/VAL10 scenarios; one run per cell; 6 arms x 7 scenarios x 20 seeds = 840 runs. Output `runs/ns3_28_srctrl`.
This is a control experiment sized to the one-hour budget set for it (measured: mean 4.4 s per run, two cores, 840 runs about 31 minutes), NOT a powered replication: with 20 seeds the 95% interval of a pooled contrast is roughly +/- 1.0 point (from the BSE per-seed standard deviation of about 2.4 points), so effects below about 1 point cannot be resolved.
Stopping rule (fixed now): jobs run seed by seed; the analysis uses only seeds with all 42 cells complete. If the time limit stops the run before seed 5520, N is smaller and is reported as such; seeds are never added or dropped otherwise, failed runs are re-run, not replaced.

## Analysis (fixed; `ns3env/exp23/analysis28.py`; same machinery as docs/25 and docs/27)
Unit = seed; per-seed value = mean over the 7 scenarios of the cell difference in timely delivery (2 s), equal scenario weights; paired sign-flip permutation (20,000), paired bootstrap 95% CI (10,000), Holm within family.
* **Primary (matched forwarding):** DUP-S - REP-S (duplication minus replacement, both with every primary source-routed). Supported (duplication better) only if p < 0.05 and CI > 0; supported (replacement better) only if p < 0.05 and CI < 0; otherwise inconclusive; non-significance is not read as equivalence.
* **Secondary (Holm over 3):** SRPO - PO (effect of source routing alone on a primary-only flow); DUP-S - SRPO (value of duplication under matched forwarding); REP-S - SRPO (value of replacement under matched forwarding).
* **Exploratory:** DUP-A - REP-A (fresh-seed repeat of the BSE contrast; BSE found -1.17); the forwarding interaction (DUP-A - REP-A) - (DUP-S - REP-S); DUP-A - PO and REP-A - PO (benefit over stock AODV); per-scenario DUP-S - REP-S (Holm over 7); costs (copies/msg, replacements/msg, accounted airtime per run, source-routed primary share, AODV fallback share).

## Reading rule (fixed now)
* If DUP-S - REP-S is supported for replacement: the replacement advantage is not an artefact of bypassing AODV for the kept primary; it holds under matched forwarding.
* If it is inconclusive or favours duplication while DUP-A - REP-A favours replacement: the BSE replacement advantage is at least partly a forwarding-mechanism effect, and the paper says so.
* If SRPO - PO is not zero, source routing itself changes delivery and every earlier duplication-versus-AODV comparison carries that component.
Whichever way it falls, it is reported exactly as obtained and carried into the paper.

## Limits stated in advance
Simulation only (ns-3.44, 802.11b, 15 UAVs); N = 20 (control-sized); source routes are not repaired en route (no RERR handling), the same as in all earlier source-routed arms; one workload family.
