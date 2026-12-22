# Archived, unused: MATLAB decision-layer port (2026-12-19)

**Not part of the final research environment.** On 2026-12-20 the project decided to keep Python and ns-3 (executed in Google Colab) as the final environment; MATLAB migration was cancelled. These files are kept only as a record of work that was done before that decision. Nothing in the validated study (docs/18–25) depends on them, and no result uses them.

Contents: `matlab/` (port of link lifetime, per-hop survival, route evaluation, six strategies, E1 and the LT+E1 wrapper; tested in GNU Octave 8.4 on 3,745 logged decisions; MATLAB itself was never available), `decisions_lt23_ns3.json` (golden decision vectors exported from ns-3 development seeds 5171–5172), `strat23g.py` and `golden25.py` (exporter; `strat23g.py` is a logging copy of the frozen `strat23.py`), `25_golden_identity.json`.
