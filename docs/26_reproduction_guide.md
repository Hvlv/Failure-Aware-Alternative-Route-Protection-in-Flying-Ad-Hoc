# Reproduction guide: LT+E1 validation (docs/25, VAL10) in Python + ns-3 on Google Colab

Environment decision (2026-12-20): **Python + ns-3.44, executed in Google Colab, is the final research environment.** MATLAB is not used (see `archive/unused_matlab_port/README.md`). The validated method (LT+E1: frozen LT with theta_M = 1.0 s, one copy, plus the frozen E1 trigger with tau = 0.5), its parameters, designs, seeds and results are unchanged. Nothing in this guide tunes, re-designs or adds an experiment.

## 1. What you need
* A Google account with Google Drive and a Colab runtime (the free CPU runtime with 2 vCPU is enough).
* `FANET_NS3_package.zip` (the project: code, frozen configurations, designs, results tables, notebooks; about 11 MB).
* Optional data archives (only for mode B below): `FANET_VAL10_summary_data.tar.gz` (67 MB, per-message results of all 2,408 runs) and `FANET_VAL10_raw_logs_part1.tar` and `FANET_VAL10_raw_logs_part2.tar` (about 300 MB each, raw simulator traces; split because of the upload limit; put both in `data/`).

## 2. One-time set-up (about 3 minutes)
1. In Google Drive create the folder `FANET_LT` (My Drive / FANET_LT).
2. Put `FANET_NS3_package.zip` inside it. For modes that analyse the stored results, create `FANET_LT/data/` and put the two data archives there.
3. Open `FANET_LT_E1_Reproduction.ipynb` in Colab (Drive: right-click > Open with > Google Colaboratory; or Colab: File > Upload notebook; the notebook is also inside the zip).
4. Do not edit any cell except the configuration cell (cell 0).

## 3. Choose a mode (cell 0, variable `RERUN`) and run
Runtime > Run all. Colab asks once for permission to mount Drive: allow it.

| mode | setting | result | time (2 vCPU) |
|---|---|---|---|
| A check only | `RERUN='none'`, no data archive in `data/` | installs ns-3, verifies the 43 frozen files, ns-3 self-test, re-runs 10 VAL10 jobs and requires each to be identical to the stored result | 5-10 min |
| B analyse stored results | `RERUN='none'`, archives in `data/` | A, plus all VAL10 tables and figures from the stored raw results; the tables are compared line by line with `docs/25_val10_results.md` | 15-25 min |
| C one scenario re-run | `RERUN='mf24:base'` (or another `workload:scenario`, comma separated) | A, plus 344 fresh simulation runs of that scenario (8 strategies x 43 seeds), compared seed by seed with the stored per-seed gains (`docs/25_val10_cells.csv`) | 25-40 min |
| D full re-run | `RERUN='all'` | A, plus all 2,408 runs from scratch, full analysis and figures, line-by-line comparison with the reported tables | about 3-4 h (estimate) |

Use one mode per runtime. To change mode choose Runtime > Disconnect and delete runtime, then run again (the notebook stops with a message if data of another mode is present).

Times are estimates from the 2-core test machine (mode C took about 9 minutes there for the simulation itself; Colab CPUs may be slower).

## 4. What every run saves to Drive
`MyDrive/FANET_LT/` is the permanent record; the Colab disk is temporary.
* `frozen/`: the frozen configurations used (`20/24/25_freeze_manifest.json`, `23_cal23.json` with the E1 coefficients, `25_design_predeclared.md`, `25_power.json`, `FINAL_LOCK.json`, `25_repro_reference.json`).
* `logs/`: `environment_<time>.txt` (Python version, platform, every installed package version), `selftest_*.log`, `repro_check_*.log`, `suite25_stage{1,2}_*.log`, `analysis25_*.log`.
* `results/rerun_val10/` (modes C and D): the per-run results (`w*.jsonl`) and raw traces (`raw/`), copied every 5 minutes and at the end. Only complete lines are copied, so a disconnect loses at most a few minutes. After a disconnect, run the notebook again: finished jobs are restored from Drive and skipped.
* `outputs/<time>/`: the tables (`25_val10_repro_results.md`, `_cells.csv`, `_mechanism.csv`), the four figures and the logs of that run.

## 5. How to read the outcome
* Cell 3: `43/43 frozen files verified`. If a file differs, the notebook stops.
* Cell 4: `ALL PASS`.
* Cell 5: `10/10 jobs identical`. If this fails the runtime does not reproduce the stored simulation (for example a different ns-3 build) and later numbers must not be interpreted as a replication; keep the log and report it.
* Cell 9 (modes B, D): `COMPARISON ... IDENTICAL`. In mode B without the two `FANET_VAL10_raw_logs_part*.tar` files, two parts cannot be computed (the link-change/RERR column of the scenario verification and the failure-cause section) and are the only expected differences.
* Cell 9 (mode C): `N seed-scenario cells compared ... N identical, 0 different`.

## 6. Rules that keep the experiment unchanged
* The notebook runs only the frozen scripts (`suite25.py`, `analysis25.py`, `strat23.py`, `pred23.py`, `fanet_ns3.hpp`, `pools25.py`) with their built-in seeds 5301-5343, 7 scenarios, 8 strategies, 43 seeds. There is no parameter in the configuration cell for seeds, thresholds, N or strategy settings.
* `pools25.check` refuses every seed outside the VAL10 pool 5301-5343 (and the pool is asserted disjoint from all earlier pools), so this notebook cannot run, overwrite or re-use any earlier stage's seeds.
* `tools/verify_freeze.py` re-hashes the 43 frozen files (docs/20, 24 and 25 manifests). Run it at any time: `python tools/verify_freeze.py`.

## 7. Troubleshooting
* `ns3` fails to install: check the pip output in cell 2; the wheel `ns3` (3.44) needs a 64-bit Linux runtime; the notebook was tested with Python 3.12 and 3.13 (see `docs/26_colab_verification.md`). The notebook records the versions it used in `logs/environment_*.txt`.
* `AssertionError ... "test"`: ns-3's loader ignores library paths that contain the letters "test". Do not create the Python environment under a folder whose name contains "test".
* Messages "Failed to materialize symbols" or "cling" come from the Python-C++ bridge and are harmless; the notebook hides them.
* Runtime disconnected during mode C/D: run the notebook again from the top (no other change).
* Slower runtime or a different CPU count: only the time should change (every job is an independent, seeded run; this was checked with 2 workers only).

## 8. Earlier stages (docs/01-24)
Their designs, code, seeds, result tables and the reasons for every negative or inconclusive outcome are listed in `docs/26_investigation_index.md`. The original pipeline for the stages up to docs/20 is `FANET_NS3_Colab.ipynb` (unchanged); the stage commands for docs/17-19 and docs/24 are given in the index. The raw data of the earlier stages (16 GB) are not part of this package; their derived tables are in `docs/*.csv` and can be regenerated from the stage commands.
