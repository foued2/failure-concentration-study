# R2 C1 clarification draft — M03 scope and split notation

**Status:** Additive draft for Claude's review. This note proposes the two C1 clarifying sentences only. It does not amend the R2 candidate archive, close C1, freeze or adopt v0.2.1, validate any parent source, or authorize solver construction or execution.

## Proposed C1 sentences

1. In candidate v0.2.1, M03 is assigned only as G30's S-extra adapter; it is not an M03 assignment for G29, whose distinct K5 configuration remains unchanged, including its owner-approved M01 SB adapter and M05 S-extra assignment.

2. The ceil-balanced boundary is a deterministic representation convention for the sorted reduced denomination list only: for any disjoint partition into halves L and R, the product P_L(x)P_R(x) = ∏_{c∈L∪R}(1−x^c)^−1 depends only on the reduced denomination set, so the Cauchy-product coefficient is invariant to the split boundary, including odd-length alternatives.

## Evidence and scope note

The wording was drafted against the candidate-side records `G30_M03_ADAPTER_SPEC.md`, `V0_2_1_CHANGELOG.md`, and `CLAUDE_REVIEW_HANDOFF.md`. Those records describe v0.2.1 as proposed candidate text, not frozen, adopted, source-validated, or a solver patch. The C4 execution record on master (`reviews/LC518_R2_C4_EXECUTION_EVIDENCE_2026-11-27.md`) identifies C1 as open and confirms that the M03 verification was limited to synthetic models, not parent-source or solver execution.

The candidate-side records were inspected as supporting reference files; this note does not claim that those files are present in, or that their bytes were independently extracted from, the R2 ZIP. The proposed language is therefore a draft clarification, not evidence that the substantive design is approved.
