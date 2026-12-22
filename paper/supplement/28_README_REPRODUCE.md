# Reproducibility package, manuscript V4.2 (20 December 2026)

Paper: *Failure-Aware Alternative-Route Protection in Flying Ad Hoc Networks: A Comparative Evaluation of Packet Duplication and Route Replacement*.
Everything here reproduces or documents experiments that were already finished. No algorithm, E1 coefficient, threshold (tau = 0.5), scenario or analysis rule was changed for this package.

## 1. What is in the package
| file | size | content |
|---|---|---|
| `FANET_NS3_package.zip` | about 11 MB | code (`fanet/`, `ns3env/`, `tools/`, `tests/`), all designs and result tables (`docs/`), freeze manifests, E1 coefficients (`docs/23_cal23.json`), seed pools (`ns3env/exp23/pools*.py`), notebooks |
| `data/FANET_VAL10_summary_data.tar.gz` | 67 MB | per-message results of the 2,408 VAL10 runs (seeds 5301-5343) |
| `data/FANET_VAL10_raw_logs_part1.tar`, `..._part2.tar` | 284 + 340 MB | raw simulator traces of VAL10 (only needed for the scenario-verification table and the failure-cause section) |
| `data/FANET_BSE_summary_data.tar.gz` | 43 MB | per-message results of the 1,204 BSE runs (seeds 5401-5443: LT+E1, BS+E1, BS, and BS+RND) |
| `data/FANET_BSE_raw_logs.tar` | 307 MB | raw traces of the BSE runs (optional; no table needs them) |
| `data/FANET_posthoc_support_data.tar.gz` | 90 MB | FIT5b and TEST7 primary-only runs, needed by the offline feature comparison (docs/27_feature_ablation.md) |
| `SHA256SUMS.txt` | | checksums of every file above |
The raw data are kept apart from the Overleaf project (which holds only the manuscript, figures and small supplement files).

## 2. Where each experiment is defined
| study | seeds | design (written before the runs) | code | results |
|---|---|---|---|---|
| VAL10 (paper Section 6.1-6.5) | 5301-5343 | `docs/25_design_predeclared.md`, `docs/25_power.json` | `suite25.py`, `strat23.py`, `pred23.py`, `fanet_ns3.hpp`, `analysis25.py` | `docs/25_val10_results.md`, `25_val10_cells.csv`, `25_val10_mechanism.csv` |
| BSE (Section 6.6) | 5401-5443 | `docs/27_bse1_design_predeclared.md` | `suite26.py --stage 1`, `strat26.py`, `pools26.py`, `analysis26.py` | `docs/27_bse1_results.md`, `27_bse1_cells.csv` |
| BS+RND, amendment A1 (exploratory, written after the primary BSE result, before any BS+RND run) | 5401-5443 | the section "Amendment A1" in the same design file | `suite26.py --stage 2` | section 6 of `docs/27_bse1_results.md` |
| post-hoc checks (Section 6.5-6.7) | stored VAL10 runs; FIT5b, TEST7 | none (descriptive) | `analysis26_posthoc.py`, `analysis27_feat.py`, `tools/post_review_checks.py` | `docs/27_bse1_posthoc_message_level.md`, `27_feature_ablation.md`, `27_post_review_checks.md` |
Seed pools are declared in `pools*.py`, which also assert that pools are disjoint; a run with a seed outside its pool is refused.
Frozen E1 model: `docs/23_cal23.json` (coefficients, standardisation, tau). Table 13 of the paper is a rounded copy.

## 3. Verification scripts (read-only)
* `python tools/verify_freeze.py`: sha256 of the 43 files frozen before VAL10 (docs/20, 24, 25 manifests), including the decision code and the E1 coefficients.
* `python tools/verify_freeze27.py`: sha256 of the BSE files (`docs/27_freeze_manifest.json`) and the 43 frozen files. Chronology and its limit: the BSE design, strat26/suite26/pools26/analysis26 and the frozen base files were hashed before the 903 primary BSE runs. Amendment A1 then changed strat26.py, suite26.py and analysis26.py and appended a section to the design file. The manifest keeps the earlier hashes ("pre_A1"). The check confirms that the design file without the appended A1 section equals its pre-A1 hash. The pre-A1 versions of the three code files were not archived, so that they did not change the pre-A1 strategies is shown by re-running stored jobs (below), not by hash.
* `ns3env/exp23/repro25_check.py`: re-runs 10 stored VAL10 jobs, compares message by message. `ns3env/exp23/repro26_check.py`: same for 12 stored BSE jobs (every scenario) (BS+E1, BS+RND, LT+E1, BS).
* `ns3env/exp23/compare_subset25.py`: seed-by-seed comparison of a re-run scenario with `docs/25_val10_cells.csv`.

## 4. How to reproduce
### 4.1 Google Colab (recommended)
1. In Google Drive create `MyDrive/FANET_LT/` and put `FANET_NS3_package.zip` in it, and the files of `data/` in `MyDrive/FANET_LT/data/`.
2. Open `FANET_LT_E1_Reproduction_v4_2.ipynb` in Colab (it is also inside the zip) and choose Runtime > Run all. Allow the Drive mount once.
3. Modes (cell 0, `RERUN`): `'none'` without data = check only (about 10 min); `'none'` with data = also regenerate all VAL10 and BSE tables and compare with the published files (about 25-40 min); `'mf24:base'` = additionally re-simulate that scenario's 344 VAL10 runs; `'all'` = all 2,408 VAL10 runs (several hours).
4. Expected messages: `43/43 frozen files verified`; `ALL CHECKS PASSED` (BSE); `ALL PASS` (self-test); `10/10 jobs identical`; `12/12 jobs identical to the stored BSE results`; `COMPARISON ... IDENTICAL`; `BSE TABLES REGENERATED FROM STORED DATA: ALL IDENTICAL`.
5. If the Colab runtime does not reproduce the stored jobs exactly (a different ns-3 or compiler build), do not interpret re-run numbers as a replication; keep the log.

### 4.2 Local Linux (Python 3.12 or 3.13)
```
unzip FANET_NS3_package.zip && cd FANET_PY
python -m venv .venv_fanet && . .venv_fanet/bin/activate        # path must not contain the letters "test"
pip install ns3 numpy scipy pandas matplotlib scikit-learn
python tools/verify_freeze.py && python tools/verify_freeze27.py
python ns3env/selftest.py
(cd ns3env/exp23 && python repro25_check.py && python repro26_check.py)
# stored results: extract the data archives into FANET_PY/runs/ (tar -xf ... -C runs), then
A25_RUN=runs/ns3_25_val10 A25_OUT=25_val10_repro python ns3env/exp23/analysis25.py
python ns3env/exp23/analysis26.py && python ns3env/exp23/analysis26_posthoc.py && python ns3env/exp23/analysis27_feat.py && python tools/post_review_checks.py
```
Note: the analysis scripts of docs/27 write into `docs/`; copy the published files first if you want to diff them. To re-simulate BSE (not required, not part of the notebook): `python ns3env/exp23/suite26.py --stage 1 --workers 2`, then `--stage 2` (stage 2 needs the stage-1 BS+E1 runs).

## 5. What was verified (and what was not)
See `VERIFICATION_v4_2.md` in the same folder.

## 6. V4.2.1 (20 December 2026, after the self-review)
* The notebook now installs pinned package versions (`requirements-tested.txt`: ns3 3.44.post0, cppyy 3.5.0, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, matplotlib 3.11.2, scikit-learn 1.10.0) and prints a warning if it must fall back to other versions. Local install: `python -m pip install -r requirements-tested.txt`.
* `repro26_check.py` now re-runs 12 stored BSE jobs (every scenario). Expected: `12/12 jobs identical to the stored BSE results`.
* `python -m pytest -q tests/test_exp23_units.py` (10 tests, no ns-3 needed). The older script tests in `tests/` are run directly (`python tests/test_strategies.py`, etc.).
* Verified in a fresh Python 3.12 environment with the pinned versions: 43/43 frozen files, BSE checks, 10/10 VAL10 jobs, 12/12 BSE jobs, byte-identical regeneration of the reported tables. Not verified: real Google Colab.
* No license file is included yet; the authors have to choose one.
