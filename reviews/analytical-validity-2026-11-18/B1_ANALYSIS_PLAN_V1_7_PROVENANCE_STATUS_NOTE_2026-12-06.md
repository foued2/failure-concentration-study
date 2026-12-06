# B1 analysis plan v1.7 — provenance and status reconciliation note

**Date:** 2026-12-06  
**Status:** DOCUMENTARY DRAFT FOR CLAUDE REVIEW — NOT ADOPTED. This note proposes a non-operative archival-status clarification. It does not amend B1 v1.7, accept or freeze the plan, authorize synthetic evaluation, or authorize any numerical or executable work.

## 1. Decision required

The repository must not present the current master-tree copy of B1 analysis plan v1.7 as an accepted, frozen, or operative analysis plan. The exact file currently present on `master` should be explicitly marked as an **ARCHIVAL / UNREVIEWED / NON-OPERATIVE COPY** unless a separately reviewed provenance correction establishes a different status.

This note records the observable inconsistency and proposes a narrow documentation correction. It does not determine how the file entered `master`, and it does not infer that any person intentionally merged, copied, or promoted it.

## 2. Exact repository observation

The current `master` tree contains:

- **Path:** `lc518-150/review-v1.2/b1-m1-joint-incidence-feasibility/B1_ANALYSIS_PLAN_2026-11-14_v1.7.md`
- **Observed Git blob:** `8c666e501a31726c728447d155045c0b20adc178`
- **Observed content:** the file identifies itself as v1.7, dated 2026-11-14.

The file's own status header states, in substance, that v1.7 was an unreviewed draft committed only to transfer branch `review/b1-analysis-plan-v1.6-transfer-2026-11-14`, was not accepted or frozen, had not been promoted to the primary review branch, and was never merged or pushed to `master`.

The currently observed tree placement and that header statement are inconsistent. The inconsistency is the fact to be corrected. **The route by which the current master-tree copy arrived there is not established by this note.** The header may be a publication-time status statement, but that interpretation has not been established from the complete commit/branch history and must not be presented as a verified explanation.

## 3. Proposed status treatment

Until the provenance is adjudicated, treat the master-tree file as:

1. an archival copy of an unreviewed v1.7 draft;
2. non-operative and not an accepted analysis plan;
3. not frozen by an exact-hash acceptance decision;
4. not authorized for numerical or executable evaluation; and
5. not evidence that the B1 procedure has been run, calibrated, validated, or empirically supported.

The proposed correction is a conspicuous status banner in the file or a directly adjacent provenance record. It must not silently rewrite the historical text or imply knowledge of the file's route into `master`.

### Proposed status banner

> **ARCHIVAL COPY — UNREVIEWED / NOT ACCEPTED / NOT FROZEN / NON-OPERATIVE.** This v1.7 file is present in the current `master` tree, notwithstanding its historical header statement that it was never merged or pushed to `master`. That header/tree discrepancy is recorded in the companion provenance note. The reason and route by which this copy entered the current tree have not been established here. Its presence in `master` does not constitute acceptance, formal freeze, or execution authorization. Retain this copy for provenance and review only. Do not use it as an operative plan or execute any numerical, simulation, fitting, permutation, or calibration work from it.

Claude should decide whether this banner belongs in the v1.7 file itself or whether the companion note is the preferred permanent correction. No edit to the v1.7 source file is included in this draft PR.

## 4. Keep Rev 1.4 acceptance separate from v1.7 plan status

The repository also contains the Rev 1.4 Amendment E acceptance record:

- **Path:** `lc518-150/review-v1.2/b1-m1-joint-incidence-feasibility/GPT_ACCEPTANCE_RECORD_REV1_4_AMENDMENT_E_2026-11-14.md`
- **Observed Git blob:** `074b40980eb96d164cd8411c8995bb1db4af0d46`

That record accepts Rev 1.4 for the **symbolic and mathematical specification**. It expressly distinguishes acceptance from formal freeze and says that it does not authorize numerical probability evaluation, executable simulation, Monte Carlo or permutation execution, model fitting, solver construction, mutation allocation, generator execution, or bank reuse.

Rev 1.4 acceptance therefore does not accept, freeze, or authorize v1.7. The analysis plan is a separate artifact with its own review/freeze chain. The current v1.7 header says that the plan itself remained unreviewed and unfrozen. No exact-hash v1.7 acceptance/freeze record or further execution GO is identified by this note.

## 5. Execution boundary

The v1.7 plan's own authorization language is explicit: the plan is design/prespecification only; numerical probability evaluation, executable simulation, Monte Carlo/permutation execution, fitting, solver construction, mutation allocation for real bodies, generator execution, bank reuse, and predictive fitting are not authorized or performed. Execution requires a further explicit GO after the plan is reviewed and accepted.

This provenance note does not change that boundary. In particular, it does not authorize:

- synthetic N-control generation or evaluation;
- numerical probability calculations;
- Monte Carlo or exact permutation enumeration;
- model fitting or calibration;
- real-solver population construction or any candidate execution; or
- any claim about exchangeability in real solver populations.

## 6. Proposed adjudication record

Claude's review should decide only the documentation treatment:

- whether the current master copy is labelled archival/unreviewed/non-operative;
- whether the proposed banner should be inserted into the v1.7 file or retained as an adjacent status note; and
- whether a separate history inspection is required before any stronger provenance claim is made.

Any later acceptance or freeze of an analysis-plan version must identify the exact file bytes/hash and occur under the plan's prescribed review chain. Any numerical or executable evaluation requires a separate, explicit execution GO after that review/freeze.

**No scientific result is asserted. No synthetic or numerical work is performed or authorized by this note.**

---

## Source records inspected

1. B1 analysis plan v1.7, current master-tree copy, path and Git blob listed in §2.
2. B1/M1 Rev 1.4 Amendment E acceptance record, path and Git blob listed in §4.
3. Rev 1.4 specification, master-tree copy at `lc518-150/review-v1.2/b1-m1-joint-incidence-feasibility/B1_M1_JOINT_INCIDENCE_FEASIBILITY_SPEC_2026-11-12_v1.4.md`, blob `3728146356a74363a94fe75a87fd06c483954ee2`.
