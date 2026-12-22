# FANET paper, version 4.4 — 20 December 2026

Version 4.4 (same day, after the V4.3 review): RQ2 now names the forwarding mechanism of the primary packet; contribution sentence added to the Introduction; PAP and JPE (Zhang et al.) added to Related Work (abstracts only, not read in full); Appendix A has a descriptive reading of the E1 coefficients (no refitting, correlations in `supplement/29_e1_feature_correlation.md`); Section 5 has a timely/late/lost split and three new figures (`Pics/`); table 9 states equal scenario weights; the two limitation paragraphs on external validity are merged; the front and back matter follow the MDPI template of the networks manuscript (author contributions, funding, acknowledgments, data availability and conflicts are placeholders for the authors). No experiment, coefficient or threshold changed. The MDPI class could not be compiled in the verification environment (article fallback only). Not done: SR-RND control, 3D deployment figure, E1 feature-to-decision diagram, title change.

---

# Earlier: version 4.3

Version 4.3 adds the source-routing control (SRC, Section 6.7, `supplement/SRC_package/`), a unified research question, the investigation section (Section 5), an extended related-work section and the practical-effect-size and calibration-count material. No VAL10 or BSE result, E1 coefficient or threshold was changed. See `CHANGES_V4_3.md` in the code package.

## Open in Overleaf
- In the MDPI project that has `Definitions/`, upload `main.tex`, `sn-bibliography.bib` (all 30 references; it replaces the old file of that name) and the whole `Pics/` folder (five figure PDFs). Keep the original `Definitions/` directory. `supplement/` is optional for compiling.
- Alternatively upload this ZIP as a new Overleaf project. Without the MDPI class, the document compiles using the standard article class; add the original official MDPI Definitions directory to switch to the previous layout. The provided preview uses the article fallback because the MDPI class was unavailable in the verification environment.
- Select pdfLaTeX and main.tex. Figures are vector PDF; the framework diagram is editable TikZ. The bibliography is separate from the unrelated XGuardian bibliography.
- Confirm author names, full affiliations, author order, contributions, corresponding author email, funding, conflicts and data-availability statements before submission. No fabricated ORCID, email or declarations are included.

## Evidence checks performed for this manuscript
1. Materialized the delivered final ns-3 package and both raw archives plus the summary archive; ran the locked VAL10 analysis on them without changing any experiment.
2. The regenerated results.md, cells.csv and mechanism.csv were byte-for-byte identical to their deposited counterparts. The corresponding verified copies are in supplement/.
3. Checked 2,408 unique runs, 43 distinct seeds (5301–5343), 344 runs per scenario and 301 per strategy, containing 3,715,200 message records across all strategies and runs. These are message records, not independent trial units.
4. Checked all three freeze manifests: 43/43 file hashes matched.
5. Compared method text with fanet_ns3.py, strat23.py, pred23.py, strategies.py, graph.py, predict.py, suite23.py, suite25.py and analysis25.py.
6. Corrected a discrepancy in the previous final-study prose: the gateway has a fixed destination ID, not a fixed position. The code installs Gauss–Markov mobility on all 15 nodes. The raw POS records of node 14 in seed 5325 (0 s: 482.144,370.347,15.279; 0.5 s: 482.135,364.029,15.2388; 1.0 s: 481.679,358.434,15.3439) confirm this.
7. Clarified that the original LT trigger tests per-hop survival of the primary; deadline feasibility gates the backup. Distinguished AODV primary from explicit source-route copy/replacement. The accounted PHY airtime excludes the separately labelled background-data class. Budget matching concerns copy count, not airtime.
8. The final result is pooled across seven scenarios; no claim of universal or independently established component superiority. The three VAL10 primary contrasts, seven scenario means, secondary results, cost and negative investigations are all included.
9. The latest notebook verification is from the clean Colab-like environment, not Google Colab itself. No new simulations were run during this paper-update step, only archived-data analysis. 
10. Compiled this exact source using pdfLaTeX and BibTeX (standard-article fallback), verified cross-references/citations and rendered all pages of the 30-page V4.3 PDF.

## Literature
The existing paper's 15 references are retained, with tightly scoped claims rather than unverified checkmarks. New references relevant to the actual design include Su et al., Taleb et al., RFC 3561, Li et al., Segura et al., and El-Basioni. Bibliographic records were drawn from prior supplied citations and checked for key added sources; not every referenced article was independently reread in full for this revision. The manuscript does not claim exhaustive search or first-ever novelty. Islam et al. (2010) is included for static-mesh context based on the supplied updated literature extraction. Its printed equations were not adopted. The final VAL10 results file in package 12 matches the reanalysis exactly.


## v3 edits (20 December 2026, after review)
- Section 6.3: AC is also below LT+E1 in mf96 (70.22 vs 72.93), not only in mf144; wording corrected.
- Conclusion: states that the contribution is a lower-cost operating point (not maximum delivery) and that equal copy count is not equal airtime (+0.436 s source-routed airtime vs RND).
- Abstract and Section 7.1: added that copies use explicit source routes outside AODV, so part of their benefit may come from bypassing route discovery.
- Not changed: author list, the first sentence of Section 5 (MATLAB prototype), the reproducibility paragraph (update after the real Colab run).

## V4.1 (20 December 2026)
- Removed the duplicated keyword; replaced the outdated "byte layout should be checked" sentence by the verified 28-byte layout; added BS+E1 and BS+RND to Table 5; supplement/BSE_package now holds the BSE code, predeclared design (with amendment A1), cell-level results, freeze manifest; supplement audit and BSE result files refreshed (they now include the BS+RND control). Author metadata deliberately unchanged.

## V4 revision
Reframed title, abstract, research questions, contributions, framework, discussion and conclusion around alternative-route protection. Preserved VAL10 and added separate BSE primary/secondary and exploratory results, offline feature analysis, calibration diagram, statistical sensitivity, and scoped limitations. Five supplied audit reports are included in supplement/. Original V3 supplement files and bibliography are unchanged. Compiled with pdfLaTeX and BibTeX in article fallback. Raw simulation data, BSE predeclared design and freeze manifests were not supplied for this revision; integrity and code-audit findings are reported from the supplied audit, not independently reproduced. Author metadata remains unchanged and should be confirmed. The original MDPI Definitions directory is not supplied.

## V4.2 (20 December 2026)
- Authors: "Hala Hattan Filimban" and "Walla Al-Eidarous" (second author's university profile: "Walla Mustafa Hussain AlEidarous"; corresponding author and e-mails deliberately NOT set).
- Table 11, mf24 nohello: Holm p corrected 0.2802 -> 1.0000 (found by the number audit, 76/76 checks now pass).
- BSE, FIT5, TEST7 seeds and SR defined at first use; Reproducibility section rewritten from verified facts only (clean-environment run; real Google Colab not tested).
- Supplement: VERIFICATION_v4_2.md (what was and was not checked), 28_README_REPRODUCE.md, BSE_package with reproducibility checkers (repro26_check.py, verify_freeze27.py, audit_paper_numbers.py) and reference digests. Raw data and the ns-3 package are a separate download (about 1.1 GB), not in this ZIP.
- No new experiments; E1, threshold, methodology and results unchanged from V4.1.

## V4.2.1 (20 December 2026, after a self-review)
- Paper: seed-pool appendix table (Table 14); BSE, FIT5 and TEST7 seeds defined; Monte-Carlo p-value floor (1/20,001) stated in Section 4.4; relative effect sizes in Section 6.6; explicit future-work control for the AODV bypass; Reproducibility section updated (pinned package versions; 12 of 12 re-run BSE jobs covering all seven scenarios). Numbers, tables and conclusions unchanged (audit 76/76).
- Supplement: VERIFICATION_v4_2_1.md replaces VERIFICATION_v4_2.md; BSE_package has the extended repro26_check.py (12 jobs), refreshed manifest/reference, requirements-tested.txt and the pytest file. The full self-review report is delivered separately (not part of the paper).
- V4.1 and V4.2 files are unchanged.
