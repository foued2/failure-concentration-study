# B1 H6 two-presentation canonical-outcome decision record

**Date:** 2026-12-05  
**Status:** DRAFT FOR CLAUDE REVIEW — NOT ADOPTED  
**Scope:** The two duplicate-presentation groups in the 78-identity B1 held-out development bank  
**Record type:** Append-only decision record; does not edit or replace B1 v1.7 or the identity-acceptance addendum

## 0. Status and authority

This draft records Claude's 2026-12-05 ruling that the H6 target is robust correctness across both supplied presentations, with a definite failure on either presentation making the canonical problem incorrect. It also records the express reservation that the treatment of canonical UNRESOLVED in Y, and the binary-versus-three-category outcome model, remain undecided. This GPT 1 draft is not itself evidence of adoption; Claude must review these exact bytes.

No Y(v,r) matrix is created or accepted by this record. No solver outcome is collected, recoded, or inferred here.

## 1. Identity and target

The accepted join key is canonical_id. The two H6 groups are:

| Pair | Raw presentations | Canonical identity | Presentation roles |
|---|---|---|---|
| H6-P01 | H057 / H058 | one canonical identity | original / permutation |
| H6-P02 | H059 / H060 | one canonical identity | original / permutation |

Neither presentation is privileged. The outcome target for each H6 canonical identity is **correctness across both designated H6 presentations**. A solver is not counted correct on the canonical problem if it definitely fails either designated presentation. This is a two-presentation robustness endpoint, not a claim of invariance across arbitrary permutations or all possible input orderings.

Both raw statuses must remain stored and auditable. The canonical result is a derived field, never a replacement for the two raw records. All joins use canonical_id; B1_identity_reporting_index is a reporting index, not recovered historical row numbering.

## 2. Canonical tri-state aggregation

Let S1,S2 ∈ {PASS, FAIL, UNRESOLVED} be the raw statuses for the two designated H6 presentations, recorded in their source-defined order. The canonical status is:

The mapping applies only after each raw result has been classified under an adopted execution/status policy. A **definite FAIL** here means a protocol-valid, solver-attributable failure. A timeout, memory-limit event, output-capture failure, malformed transport, or other infrastructure event is not automatically a definite FAIL; its classification remains subject to the separate Stage 2 outcome policy.

- **FAIL** if either raw presentation is a definite FAIL;
- **PASS** only if both raw presentations are PASS;
- **UNRESOLVED** otherwise.

The full ordered mapping is:

| Original | Permutation | Canonical status | Binary value licensed by this mapping alone? |
|---|---|---|---|
| PASS | PASS | PASS | 1 |
| PASS | FAIL | FAIL | 0 |
| PASS | UNRESOLVED | UNRESOLVED | none |
| FAIL | PASS | FAIL | 0 |
| FAIL | FAIL | FAIL | 0 |
| FAIL | UNRESOLVED | FAIL | 0 |
| UNRESOLVED | PASS | UNRESOLVED | none |
| UNRESOLVED | FAIL | FAIL | 0 |
| UNRESOLVED | UNRESOLVED | UNRESOLVED | none |

The mapping is deliberately robust to either order: a definite counterexample in one presentation is enough to establish FAIL; PASS requires both presentations to pass. A pair with no definite failure but at least one unresolved presentation remains UNRESOLVED.

The nine raw ordered states remain reportable. In particular, PASS/FAIL and FAIL/PASS are retained separately so the direction of order sensitivity is not lost.

## 3. Raw-status retention and secondary reporting

For every version and H6 canonical identity:

1. retain both raw result rows and their original/permutation role;
2. derive the canonical tri-state status by §2;
3. join the canonical status to the 78-record outcome table using canonical_id;
4. report discordant PASS/FAIL pairs as an order-sensitivity secondary, including which presentation failed.

Do not select one presentation as primary, average binary values, or overwrite raw statuses with the canonical status. The canonical status is a robustness summary for the two designated H6 presentations, not a claim that the solver is invariant to arbitrary input order.

## 4. Canonical UNRESOLVED is not yet a Y value

The canonical tri-state map does **not** resolve how UNRESOLVED enters the B1 response matrix. The current B1 v1.7 primary outcome model is binary, but this record does not authorize any of the following:

- coercing canonical UNRESOLVED to 0 or 1;
- silently dropping unresolved rows or unresolved versions (including a silent resolved-only/complete-case analysis);
- imputing a binary outcome;
- selecting one H6 presentation to avoid an unresolved canonical result;
- changing the primary binary model to a three-category model without a separately specified and reviewed amendment.

The binary-versus-three-category decision remains open. The unresolved handling is coupled to that model decision and to the separate Stage 2 timeout/memory outcome policy.

For the existing binary model, PASS maps to 1 and FAIL maps to 0 only where the canonical status is resolved. A canonical UNRESOLVED has no binary value under this mapping. If a required row for a scored version is UNRESOLVED, a complete binary Y(v,r) row for that version cannot be constructed under the present coding without a further adopted rule. The row and version must not be silently removed to make the model run. Any rule that changes the scored population, missingness handling, or response support must be specified before Y is built and reviewed against the frozen B1 target and common-scored-set requirements.

A three-category alternative would require a complete specification of its response likelihood, scoring rule, fitting and regularization, estimability/convergence rules, inferential reference procedure, and interpretation. It is not merely a relabelling of the current binary response and cannot be introduced as an informal sensitivity after outcomes are inspected.

No mapping from timeout, memory-limit, or other Stage 2 execution events to PASS, FAIL, or UNRESOLVED is made here. The timeout/memory outcome policy is still open. Infrastructure or capture failures must not be converted into solver correctness outcomes by convenience.

## 5. Preconditions for building Y

Before any Y(v,r) construction:

1. Claude must adopt or amend the canonical H6 mapping in §2.
2. The binary-versus-three-category outcome model must be decided through the review chain.
3. The handling of canonical UNRESOLVED must be explicit, including its effect on the target population, scored rows, and common-scored-set rule. Resolved-only handling is not an implicit default.
4. The Stage 2 timeout/memory outcome policy must be adopted and reconciled with the raw status vocabulary.
5. The raw status records, canonical mapping, and canonical_id join must be reproducible from the retained source artifacts.
6. The execution/status policy must identify which raw events qualify as protocol-valid, solver-attributable definite failures before the tri-state mapping is applied.

Until these decisions are complete, the H6 canonical status can be specified descriptively, but the canonical outcome matrix is not ready to be built. This is not a blocker to a strictly outcome-free diagnostic support census; it is a blocker to canonical outcome construction and predictive fitting.

## 6. Non-claims and execution boundary

This decision record does not establish any solver's correctness, create any outcome label, authorize collection or reuse of the public development bank, or authorize Y construction, fitting, predictive analysis, or execution. It does not modify the frozen B1 v1.7 model. Gate and execution restrictions remain in force. Memory enforcement, output capture, and timeout/memory outcome policy remain open Stage 2 blockers.

## 7. Source snapshot inspected for this draft

Source files were read from master at commit 2d57c5a33fb1071fe7203f51234dcb36967e19e6:

| Source | Path | Git blob |
|---|---|---|
| B1 v1.7 analysis plan | lc518-150/review-v1.2/b1-m1-joint-incidence-feasibility/B1_ANALYSIS_PLAN_2026-11-14_v1.7.md | 8c666e501a31726c728447d155045c0b20adc178 |
| B1 identity-acceptance addendum | reviews/analytical-validity-2026-11-18/B1_IDENTITY_ACCEPTANCE_ADDENDUM_2026-11-22.md | b5d8f03dfcb4120c534cbac2ed13de1dee145986 |
| 78-row identity recovery | reviews/analytical-validity-2026-11-18/B1_78_ROW_IDENTITY_RECOVERY_2026-11-21.md | b35de072adf02fe0539629eba7f6ec7ed6656e62 |
| Rev 11 audit protocol | LC518_A2_AUDIT_PROTOCOL_DRAFT_2026-11-06.md | fde945063260f340a4383c2ee9f7cd275d0637c3 |

**End of GPT 1 draft. Not adopted; no Y matrix created and no execution authorized.**