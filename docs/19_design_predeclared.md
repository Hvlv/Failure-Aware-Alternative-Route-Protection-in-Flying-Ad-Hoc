# docs/19 — Pre-declared design: ablation of the backup feasibility condition (Per-Hop Survival vs whole-route lifetime)

Written before any DIAG3 seed was run. Scope (user instruction 2026-12-14 14:11): one ablation; only the feasibility condition applied to the backup route changes. Risk trigger, deadline, candidate generation, backup ranking (largest A_M, earliest arrival tie-break, A_M >= theta_M = 1 s), information model (local), one copy, and every other parameter are identical. No other modification or research direction. The final-evaluation seeds 1001-1030 are not used.

## 1. Seeds
DIAG3 = 5071-5100 (30 seeds, new pool, disjoint from CAL, REG, DIAG, DIAG2 and FINAL; `ns3env/pools.py`, the suite refuses anything else). One-shot: no policy is tuned on it. Three MAC-noise replicates (0, 1, 2) per seed; the test unit is the seed (mean over its replicates).

## 2. Arms (all: original `choose("lifetime_rule")`; only `RouteEval.feasible` of the backup candidates differs)
| arm | strategy name | backup feasibility condition |
|---|---|---|
| **PH** (Per-Hop Survival, = LT) | `lt3:ph` | for every hop i of the backup, predicted link lifetime L_i >= e_i, where e_i = cumulative predicted time until transmission over hop i is **completed** (sum of predicted hop service times of hops 1..i; hop delay = transmission + access + sender backlog); and predicted delivery time T <= remaining deadline (2 s) |
| **WR-T** (whole-route lifetime, delivery-time reading) | `lt3:wr` | min over links L_i >= T (the route must stay connected until the message has been delivered), and T <= remaining deadline |
| **WR-D** (whole-route lifetime, deadline reading) | `lt3:wd` | min over links L_i >= remaining deadline (route expected to live for the whole deadline window), and T <= remaining deadline |

Rationale for two whole-route readings: "route lifetime" in mobility-prediction routing is the minimum of the predicted link lifetimes of the route (Su, Lee & Gerla 2001; Lee, Su & Gerla 2001; Taleb et al. 2007) [at the time of writing cited from records; Su et al. and Taleb et al. were read in full on 2026-12-14, see docs/19_investigation_report.md], and a route is accepted when this lifetime covers the time it is needed. For a single message "needed" is either its delivery time (WR-T) or the deadline window (WR-D). WR-T is the least conservative conventional reading (most favourable to the baseline); WR-D is the more conservative one. Both are declared before any run.
The risk trigger is the per-hop test on the PRIMARY route in all three arms and is not changed.

Relation between the arms (stated before the run): PH admits every route that WR-T admits (L_i >= T >= e_i), and WR-T admits every route that WR-D admits when T <= remaining deadline. Because LT requires A_M >= theta_M = 1 s, every chosen backup has min link lifetime >= 1 s, while predicted delivery times are 6-225 ms (descriptive check on consumed FIT2 seeds, 3216 LT copies: 0 had L < T; 15-21 % had L < 2 s on mf24/96/144). So **WR-T is expected to make (almost) the same decisions as PH, and only WR-D is expected to differ**. This is reported as such, whichever way the numbers fall.

Identity checks (done before the run, seed 5031, `single` and `mf24`): `lt3:ph` equals `lifetime_rule` message for message; `lt3:wr` and `lt3:wd` identical on those two seeds (few or no copies differ).

## 3. Workloads and information
mf24, mf96, mf144 (as docs/18), **local information** only (reports, own exact state, own AODV next hop; report airtime counted). `single` is not run (61-message runs; not needed for the question).

## 4. Metrics (all computed from the observed outcomes of the same run, no counterfactual assumptions)
* on-time delivery (any copy, 2 s) and primary-path on-time;
* copies per message, copy hops per message, PHY transmissions per message (incl. retries, ACK, control, reports), airtime per message;
* **unnecessary copy** = a copy was sent and the primary of that message arrived within the deadline;
* **backup failure** = a copy was sent and that copy did not arrive within the deadline (counted per message and as a share of copies);
* **rescue** = the copy arrived within the deadline and the primary of the same message did not; rescue rate = rescues / copies. Reported as observed; it is not an estimate of what would have happened without the copy;
* **decision difference** (descriptive) = share of messages for which two arms chose a different backup (including one copying and the other not). It includes divergence after earlier differences, so it is an upper bound on independent decision differences.

## 5. Tests
* Contrasts on on-time: **WR-T − PH** and **WR-D − PH**, per workload (6 tests), unit = seed, 30 paired differences; two-sided paired sign-flip permutation test (20,000), paired bootstrap 95 % CI (10,000), t-test and Wilcoxon as robustness; **Holm over the 6 tests**. Same paired tests (unadjusted, descriptive) on copies, unnecessary copies, backup failures, rescue rate and airtime.
* A non-significant result is **not** read as equivalence; effect sizes and CIs are reported. Resolution: with 30 seeds and 3 replicates the standard error of a paired on-time difference was about 0.004-0.009 in docs/18, so differences below about 0.01-0.025 cannot be separated from zero.
* Reading rules fixed in advance: (i) PH better than a whole-route reading with Holm p < 0.05 and a CI excluding zero → "Per-Hop Survival contributes"; (ii) otherwise the CI is reported and the claim is limited to "Per-Hop Survival is not shown to differ from whole-route lifetime in this setting; the contribution rests on Selective Second-Copy and on the mobility-diversity gate"; (iii) a whole-route reading better than PH is reported as such.

## 6. Literature
Whole-route lifetime as minimum link expiration time: Su, Lee & Gerla 2001, Lee, Su & Gerla 2001, Taleb et al. 2007 (cited in the report; at writing not read in full; Su et al. and Taleb et al. read in full on 2026-12-14).
