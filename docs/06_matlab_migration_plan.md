# MATLAB migration plan (to start only after the Python design is validated and frozen)

> **STATUS 2026-12-20: CANCELLED.** The MATLAB migration was dropped by decision of the project owner. Python + ns-3.44 executed in Google Colab is the final research environment (`docs/26_reproduction_guide.md`). This document is kept only as a record of the earlier plan.


MATLAB reproduces the validated Python methodology from exported inputs. Seeds alone are never enough because the random streams differ.

## What is exported per scenario and seed (`export/<scenario>/<seed>/`, MAT and CSV)
- `trace` (steps x UAVs x 3), `vel`, the foreground message list, the background job list with routes and start times.
- The MAC backoff table (`U[msg, copy type, hop, attempt]`). It replaces the old sine hash, which MATLAB and Python could not be guaranteed to compute identically.
- The information-exchange events (Hello send times, losses, receptions) once S2 exists.
- Python's intermediate outputs: primary route and candidate pool per message, predicted lifetimes, per-hop feasibility, strategy decision, selected backup, every transmission attempt (sender, receiver, start, end, outcome and reason), per-message outcome, final metrics.

## Rules MATLAB must follow
- Route search: breadth-first, neighbours in ascending index, first-discovered parent (MATLAB's `shortestpath` may break ties differently, so either use this rule or read the exported routes).
- Collision model, slot time, window rules and the deferral draw exactly as in `netsim.py` (documented in its header).

## Verification ladder (each rung must pass before the next)
1. Imported arrays equal the exported ones exactly.
2. Graph and routes per message equal the exported routes.
3. Predicted lifetimes and per-hop feasibility equal to 1e-9 s.
4. Strategy decisions and selected backups identical.
5. Attempt log identical: starts and ends to 1e-9 s, outcomes and reasons exactly.
6. Per-message outcomes and all final metrics identical.
A difference at any rung is investigated and its cause written down; the migration is complete only when all six rungs pass on the regression seeds. The open age-2 s difference between the old MATLAB diagnostic and the Python port is settled at rung 3.
