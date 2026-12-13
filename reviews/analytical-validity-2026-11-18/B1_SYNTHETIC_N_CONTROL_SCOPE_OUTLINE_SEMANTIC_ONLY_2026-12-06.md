# B1 synthetic N-control route — semantic-only scope outline

**Date:** 2026-12-06  
**Status:** SCOPE-ONLY PROPOSAL DRAFT FOR CLAUDE REVIEW — NOT ADOPTED, NOT FROZEN, AND NOT AUTHORIZED FOR EXECUTION. This outline selects one objective only: semantic-only validation of the original B1 procedure. It does not authorize generator construction, numerical evaluation, simulation, fitting, permutation, calibration, or any other execution.

## 1. Exclusive objective

**Selected objective: (a) semantic-only validation of the original B1 procedure under the original Rev 1.4 / B1 v1.7 synthetic data-generating process (DGP).**

The proposed study would evaluate the statistical procedure under the stipulated synthetic truth model and the N1–N4 controls already specified in the B1 documents. It would preserve the original distinction between:

- the diagnostic allocation model, whose per-stratum outcome has the three categories Correct, Fail, and Unresolved; and
- the held-out predictive outcome, which is the separate per-record binary correctness variable \(Y_{v,r}\in\{0,1\}\) in Rev 1.4 and the B1 analysis plan.

The diagnostic category Unresolved is part of the original synthetic diagnostic-allocation model. It is **not** the Stage 2 supervisor/oracle UNRESOLVED execution status. The two concepts must not be merged.

This proposal does **not** add timeout, memory, process, handle, disk, temporary-storage, output-transport, wall-time, or other bounded-execution failures to the synthetic DGP. It does not redefine the original binary correctness outcome as success under an operational resource profile. It therefore cannot validate Claude's separately accepted operational estimand, “success under the frozen bounded execution contract.” That is a different objective and would require a new estimand and a separately specified DGP; it is excluded from this outline.

## 2. Source basis and status limitations

The semantic-only outline is based on the following currently inspected repository records:

1. Rev 1.4 specification: `lc518-150/review-v1.2/b1-m1-joint-incidence-feasibility/B1_M1_JOINT_INCIDENCE_FEASIBILITY_SPEC_2026-11-12_v1.4.md`, master-tree blob `3728146356a74363a94fe75a87fd06c483954ee2`.
2. Rev 1.4 Amendment E acceptance record: `lc518-150/review-v1.2/b1-m1-joint-incidence-feasibility/GPT_ACCEPTANCE_RECORD_REV1_4_AMENDMENT_E_2026-11-14.md`, master-tree blob `074b40980eb96d164cd8411c8995bb1db4af0d46`. It accepts the symbolic/mathematical specification but expressly distinguishes acceptance from formal freeze and does not authorize numerical execution.
3. B1 analysis plan v1.7: `lc518-150/review-v1.2/b1-m1-joint-incidence-feasibility/B1_ANALYSIS_PLAN_2026-11-14_v1.7.md`, Git blob `8c666e501a31726c728447d155045c0b20adc178`, byte-identical to the accepted artifact.
4. Exact-hash v1.7 acceptance record: `lc518-150/review-v1.2/b1-m1-joint-incidence-feasibility/GPT_ACCEPTANCE_RECORD_B1_ANALYSIS_PLAN_V1.7_2026-11-14.md`, Git blob `ea51d72f4f85c5d832d72add561b4c93472c364a`, on `gpt/b1-m1-rev1.2-review-chain-2026-11-14`. Its decision is **ACCEPTED AND FROZEN AS A SYMBOLIC ANALYSIS PLAN. This is not an execution GO.** It pins the same v1.7 Git blob and SHA-256 `797BD9F72CF94FDC0EFF4A03B1544823D4042F8E530B27F4FB70CBD7F2BACA7C`.
5. The companion v1.7 provenance/status note in this draft PR. It records that the v1.7 file's header is a publication-time snapshot superseded by the exact-hash acceptance record. The byte-identical copy on `master` is not itself the acceptance event. PR #18 merge commit `6feda0397e4b9ba55c1b249426131e3ba0be2589` establishes the route by which that copy entered `master`; its earlier origin on the PR #18 integration branch remains unestablished.

The v1.7 symbolic plan is already accepted and frozen by the cited exact-hash record. This outline does not reopen or refreeze it. Any change to the plan or execution-level implementation extension must be separately reviewed and frozen. Neither the v1.7 symbolic freeze nor the master-tree copy is execution GO.

## 3. Target and model boundary

The target is limited to the original B1 predictive procedure under its stipulated synthetic DGP:

- Generate diagnostic outcomes according to the original three-category diagnostic allocation model, including the declared identity, affinity, parent-effect, and stratum-loading components for each selected scenario.
- Generate held-out correctness as the original per-record binary \(Y_{v,r}\) model. Keep the primary predictive unit at the canonical held-out record level; version-level counts are derived summaries only.
- Retain the original parent structure and within-parent dependence specified by Rev 1.4. Do not replace the DGP with independent rows or a different parent hierarchy.
- Retain the original B1 cell, fold, scored-set, estimability, and equal-parent scoring rules. Any unavailable fold or test run remains unavailable under the prespecified rules; it is never repaired by deleting inconvenient rows or changing the target after seeing results.

No Stage 2 runner, sandbox, Job Object, supervisor, transport, resource ceiling, retry, cause-code, or runtime adjudication mechanism is part of this semantic-only synthetic target.

## 4. N-control scenario roles

The scenario roles must remain distinct, as specified in Rev 1.4 and the v1.7 plan:

| Scenario | Synthetic role | Required interpretation |
|---|---|---|
| N1 | Zero-added-affinity / identity-flat reference | Null-calibration and primary false-positive behaviour under the declared reference DGP |
| N2 | \(\lambda\to\infty\) under the N1 parent-loading settings, with the exact per-cell regime audit | Null-calibration/confounding diagnostic; distinguish regime (D) from regime (T), and report ties separately |
| N3 | Parent-quality pathway, with \(\theta_g\) entering both placement and held-out quality under the declared nonconstant loading | Alternative-pathway rejection rate / operating characteristic; a gain can be consistent with latent parent-quality prediction, not a direct concentration mechanism |
| N4-a | N1 truth settings with crossed anchors and the prespecified positive finite \(\lambda\) values | Null-calibration / leakage-misspecification control under the original DGP; no real-data mechanism attribution |
| N4-b | Unresolved-placement pathway with the prespecified \(\beta_{u\to y}\) and within-cell \(\xi\)–\(C_D\) relation | Alternative-pathway rejection rate / operating characteristic; a gain is consistent with unresolved-placement proxying, not proof of a direct concentration mechanism |

N1, N2, and N4-a are the null-calibration scenarios under their declared settings. N3 and N4-b deliberately violate \(H_0^{\mathrm{perm}}\); their rejection rates are operating characteristics, not null-calibration rates. A positive result under N3 or N4-b must not be counted as an automatic false positive. The original interpretation limits on latent parent quality, unresolved placement, and unmodelled pathways remain binding.

N4-a is a synthetic control for the analysis procedure under a known truth model with no direct \(C_D\) pathway. Its result can characterize the procedure under that control; it cannot diagnose the cause of a real-data association or establish real-solver exchangeability.

## 5. Exact conditioning and selection-event fidelity — mandatory design condition

The synthetic assignment mechanism must reproduce the **same full conditioning and selection event** used by the tested conditional permutation procedure. Reproducing only the final scored rows or only the surviving fold-cells is insufficient.

For each generated dataset and its observed concentration assignment \(b_{\mathrm{obs}}\):

1. Run the complete outcome-independent design-only audit before any fitting or scoring. Record the exact audit output and its declared selection key \(\mathcal A(b_{\mathrm{obs}})\).
2. The key must encode every design decision that defines the tested population and folds, including exact cell eligibility, scored-parent membership, per-fold test-row membership, and the scored and excluded fold-cell decisions/reasons required by the v1.7 plan. Do not include model scores, outcomes, fit results, convergence, separation outcomes, or diagnostics that do not determine selection.
3. Define \(\Omega\) as the set of distinct within-cell reassignments of the observed \(C_D\) values, preserving each cell's observed multiset. Define the admissible conditional space by
   \[
   \Omega_{\mathrm{adm}}=
   \{b\in\Omega:\mathcal A(b)=\mathcal A(b_{\mathrm{obs}})\}.
   \]
   The equality must be the exact declared audit-key equality, not an approximate match or a reduced eligibility check.
4. Permute only the within-cell \(C_D\) labels. Keep parent identity, canonical record identity, cell membership, every held-out outcome vector, and all other attached data fixed to their original versions/records.
5. Under exact enumeration, evaluate the complete admissible space as required by the selected v1.7 branch. Under Monte Carlo, draw proposals uniformly from \(\Omega\) and accept a proposal only when its full design-only audit key equals the observed key. The accepted draws are then uniform over \(\Omega_{\mathrm{adm}}\); proposals are not drawn directly from \(\Omega_{\mathrm{adm}}\). The v1.7 Monte Carlo comparison set uses the observed assignment plus \(R_{\mathrm{perm}}=9{,}999\) accepted assignments per dataset; rejected proposals are design checks, not model fits.
6. Apply the identical frozen LOPO fitting, scoring, separation/convergence, and availability rules to the observed assignment and each assignment in the applicable evaluation set. A failure in the applicable evaluation set makes that test run unavailable under v1.7; do not drop the failed assignment, replace it, or compute a p-value from a selected subset.

The observed assignment must be confirmed to belong to \(\Omega_{\mathrm{adm}}\) by construction. Each independently generated synthetic dataset defines its own observed assignment, complete audit key, and admissible space. No fixed selection key may be carried across replicates when its audit output differs.

## 6. N4-a structure carried forward from v1.7

If and only if a future execution package is separately reviewed and frozen and a further explicit execution GO is issued, the N4-a structure already specified in the accepted/frozen v1.7 symbolic plan is:

- The N1 truth configuration with crossed anchors and predeclared \(\lambda\in\{0.5,1.0,2.0\}\).
- 100 independent synthetic dataset replications for each \(\lambda\), or 300 dataset replications in total across the three family members.
- Within each replication, apply the same full conditional randomization procedure (including the exact-enumeration or 9,999-accepted-draw Monte Carlo branch) and calculate its one-sided positive randomization p-value \(p_R\). A replication is a positive exceedance only when \(p_R\le0.025\).
- The reproducibility threshold is \(K\ge6\), from the exact upper tail of \(\mathrm{Bin}(100,0.025)\) at 0.05. The v1.7 plan identifies \(K=6\) as the first threshold satisfying the bound; any future execution must compute the exact tail under the frozen plan before generation and record it.
- Treat the three \(\lambda\)-specific tests as a separate three-member family and apply the predeclared Holm procedure at familywise \(\alpha=0.05\).
- Do not replace unavailable replications. If any replication at a given \(\lambda\) is unavailable, that \(\lambda\)-specific exceedance test is unavailable. If any of the three tests is unavailable, the Holm family decision is unavailable; completed members may be reported only as incomplete-family diagnostics.

These are existing v1.7 specifications restated for scope identification, not approval to run them. Their computational tractability, implementation, and exact frozen inputs remain unverified here.

## 7. What this objective can and cannot establish

**Within scope, if later executed under a valid GO:** performance and operating characteristics of the original B1 analysis procedure under the stipulated synthetic scenarios, including its conditional randomization calibration under declared null settings and rejection behaviour under declared alternatives.

**Outside scope:**

- whether real solver implementations satisfy the v1.7 conditional exchangeability assumptions;
- whether the real LC518 solver population can support the B1 estimand;
- whether diagnostic-failure concentration predicts correctness in real solver data;
- whether resource-constrained execution failures should map to binary Y=0;
- whether the procedure predicts success under the frozen bounded execution contract;
- whether Stage 2 is feasible or correctly implemented; and
- whether the empirical research hypothesis is supported.

Synthetic exchangeability under a stipulated DGP is not evidence that independently developed real solvers are exchangeable under the same conditioning event. The DGP is a model assumption, not a sample of real solvers.

## 8. Preconditions before any future execution proposal

This scope outline authorizes no work beyond review of the proposal itself. Before any synthetic generation or numerical evaluation could be considered, all of the following would be required:

1. Claude reviews and decides the scope outline, including the exclusive semantic-only objective and the prohibition on silently adding operational resource failures.
2. The provenance note and archival label accurately identify the master-tree copy as byte-identical to the accepted/frozen v1.7 symbolic plan, while recording PR #18 merge commit `6feda0397e4b9ba55c1b249426131e3ba0be2589` as the route into `master`, preserving the earlier integration-branch origin as unresolved, and keeping both separate from acceptance status. The note must also expressly preserve the open joint-consent provenance caveat. Do not imply that symbolic acceptance, presence on master, or Claude's review of this outline resolves that separate provenance question.
3. The accepted v1.7 symbolic-plan blob and its acceptance record are pinned exactly. Any proposed modification or execution-level implementation extension is separately reviewed and frozen without silently changing the accepted symbolic plan.
4. The generator, scenario parameterization, exact selection-key construction, conditional assignment engine, estimator, fitting rules, unavailable-run policy, seeds, and computational tractability budget are specified in a separately reviewed execution-ready package.
5. A further explicit execution GO is issued after that package review and freeze. The v1.7 symbolic acceptance/freeze and the presence of its byte-identical archival copy on `master` do not substitute for this GO.

Until all conditions are met, **no generator, random-number generation, simulation, Monte Carlo draw, exact permutation enumeration, fitting, probability evaluation, or calibration is permitted**.

## 9. Scope-change control

Adding any resource-failure mechanism, timeout/memory/output/process/disk/handle event, Stage 2 retry, or operational outcome mapping changes the objective and target. It cannot be inserted as a convenience or sensitivity into this semantic-only proposal. Such a change requires a separate proposal explicitly choosing objective (b), defining a new estimand, and specifying the new event-generation, dependence, selection, and outcome-mapping mechanisms before review. It is not an amendment to be blended into this document.

**End of scope-only proposal. NOT ADOPTED. NOT FROZEN. NO EXECUTION GO. No numerical or executable work is performed or authorized.**
