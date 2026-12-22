# Item 8 – Reconciliation with "our previous Module 8 implementation"

**Request (2026-12-12 21:54 and 2026-12-13 10:10):** verify that the work continues from the latest Module 8
implementation, because the previous implementation "already included collisions and hidden terminals", and reconcile
it before replacing any existing functionality.

## What was searched (evidence)

| Where | What was looked for | Result |
|---|---|---|
| All 61 files uploaded in this project (txt, docx, pptx, pdf, m) | a file named or described as Module 8; any netSim with collisions / hidden terminals / carrier sensing | none |
| The MATLAB bundle (`netSim.m`, Module 7a; `CLAUDE.md`) | module list and netSim header | `CLAUDE.md` lists Module 8 as **todo**. `netSim.m` header states: *no collisions, no hidden terminals*; FIFO per node, stop-and-wait, access delay uniform in [0, macAccessMax]. |
| Supervisor feedback attachment `0072ff10-attachment.txt` | any reference to a delivered Module 8 | only the text already known (asks for congestion/collisions to be *investigated*) |
| Earlier session summaries | a delivered collision model | the collision model (slot 13 µs, cwMin 15, vulnerable window, hidden terminals through interferenceRange = R) was written **in this Python project** as new [IMPL] code, not imported from a Module 8 |

## Conclusion

* **No Module 8 exists in any file available to me.** The newest MATLAB module is 7a (collision-free). The only
  implementation that contains collisions and hidden terminals is `fanet/netsim.py` of this Python project.
* Nothing was replaced. The collision-free T0 simulator is still the default (`collisions=False`) and its regression
  is unchanged (see `tests/regression_T0.py`: `runs/T0_regression/summary.json` identical after every change in this round).
* If a Module 8 exists on her machine (or in another chat) it was not uploaded. **Action for Hala:** if it exists,
  upload it; `tests/test_netsim.py` (26 checks) and the new `tests/test_control.py` (9 checks) define what any
  replacement/extension has to reproduce: hidden-terminal collision at the middle node, carrier-sense deferral,
  backoff doubling, broadcast reception only within range at start and end, no reception when collided.
* Changed in this round (all behind switches whose default reproduces the old behaviour bit for bit):
  broadcast jobs, control-packet airtime, `ctrlPriority`, `ifs`, per-job `hopAtt` exposure, queue-history recording.
  Verified by: legacy reproduction (seed 3, r = 64, lifetime_rule: TDR, copies, total transmissions identical to the saved row),
  deferral-equivalence in collision-free mode, 26/26 netsim checks, 13/13 strategy checks, 9/9 control checks, T0 regression identical.
