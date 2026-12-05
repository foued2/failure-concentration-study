# LC518 Rev11 C2 Revision 9 — Correction Addendum

**Date:** 2026-12-05  
**Status:** REVIEW ADDENDUM ONLY; NOT ADOPTED; NOT LOCKED; NO DRAW AUTHORIZED  
**Applies to:** `reviews/c2-repair-review-2026-11-28/LC518_R2_C2_SELECTION_PROTOCOL_REV9_DRAFT_2026-12-04.md`  
**Precedence:** This addendum supersedes the specific statements listed below where they conflict with the original Revision 9 draft. The original draft remains unchanged historical bytes. A fresh Claude review must cover the original draft and this addendum together, by exact hashes.

## 1. Scope and lineage correction

Revision 9 is a prospective protocol for the legacy Rev11 C2 mechanism-pair allocation only. It has **zero evidential weight for B1**. A C2 draw does not establish variation over B1 diagnostic strata D1–D8, does not contribute observations to the B1 estimand, and must not be cited as B1 evidence. The axes remain distinct: `q` is individual mutation identity; `m` is a broad mutation-mechanism category. Reconnecting legacy C2 to B1 requires a new reviewed design decision and an explicit `q`↔`m` crosswalk. No such decision exists in this addendum.

The stale Revision 9 §1 wording that describes the draft as preserving a method/evidentiary scope reviewed in v0.6 is withdrawn. No predecessor verdict transfers to Revision 9. The earlier v0.6 PASS, if accurately attributed, applies only to its exact named bytes and scope.

## 2. Retained v0.5 verifier: precise defect classification

The retained source `reviews/LC518_C2_V05_EVIDENCE/verify_drand_c2_v05.mjs` has two source-level input/test-oracle gaps:

1. Its selection-vector predicate accepts when the digest has a specified 16-hex-character prefix, a specified 4-hex-character suffix, and the expected modulo index. It does not compare the full 64-character digest to a pinned expected digest.
2. Its `selectPairIndices` guard checks for 28 unique items but does not enforce the exact canonical pair-universe content and ordering by hash.

These are deficiencies in the retained verifier's conformance checks and universe validation. They are **not** evidence that the specified two-stage selection mapping is mathematically biased or that the production selection algorithm itself returned a wrong pair.

The v0.5 output's 53-check count is not evidence for full-digest equality or canonical-universe enforcement. Do not describe it as 53 checks that establish those properties.

## 3. Hardened selection-integrity code and actual-main evidence

The hardened verifier is `C2_SELECTION_INTEGRITY_HARDENED_VERIFIER.mjs`. It pins and compares all four expected 64-character digests and checks the exact canonical 28-pair serialization, 224 bytes, SHA-256 `d5e54cd8a071fde1fd06a897b611fb9d39bfa28f5aeecb06e46537a2f93149bd`.

`C2_SELECTION_INTEGRITY_MAIN_HARNESS.mjs` calls that verifier's actual exported `main()` and checks three cases: baseline vectors/canonical universe; rejection of an interior-byte forged digest that preserves prefix, suffix, and modulo index; and rejection of a reversed 28-item universe. GPT executed this harness under Node v22.16.0. Captured result: **PASS, 3 checks, 0 failures, exit code 0**. The committed output file is `C2_SELECTION_INTEGRITY_MAIN_HARNESS_OUTPUT.json`; its bytes are the stdout captured from that execution.

This is an end-to-end test of the hardened selection-integrity verifier's `main()`. It is **not** an end-to-end test of the retained v0.5 verifier's full `main()`.

The separate `REPRODUCE_RETAINED_V05_MAIN_ORACLE.mjs` is a proposed retained-main regression reproducer. It requires the exact retained package dependencies and recorded fixture data. GPT has not executed it because the pinned `node_modules`/tarball prerequisites were not present in the active runtime and external package retrieval was unavailable. Its runtime status remains **NOT EXECUTED / NOT VERIFIED**. It must not be described as a completed end-to-end reproduction of the retained verifier's `main()`.

## 4. GLM attribution and paired report requirement

The GLM parent report dated 2026-12-04 and `GLM_CORRECTION_ADDENDUM_2026-12-04.md` are a paired GLM-attributed evidence package. They must travel together. The parent report alone is not an adequate review object.

The correction addendum:

- retracts the parent's original Hall-check characterization and replaces it with the corrected capacitated Hall condition;
- limits the 26-check Node harness claim to predicate-level testing, not an end-to-end bypass of the retained verifier's `main()`;
- records that its byte-multiple JS negative tests omit the modulo-index assertion present in the Python generator;
- corrects the claim that every result was synthetic/offline, because the historical round-1 relay fixture was retrieved online;
- leaves R2/C2 **NOT ESTABLISHED**.

These are GLM's findings and corrections. They are not Claude's findings, and they are not adopted as Claude's verdicts merely by citation. The GLM report's manifest and the addendum's separate manifest must both be checked against the exact branch bytes before reliance.

## 5. Allocation and archive gate

No OAC, lock, production beacon retrieval, pair draw, allocation application, solver construction, or solver execution may proceed until all of the following exist and have been independently checked:

- the exact archive `LC518_A2_FRESH_PRIVATE_CANDIDATE_v0.2.1_2026-11-25_REVIEW_R2.zip`, SHA-256 `c0f3d4184397238d295da790abe7bfc1ba1a49828a8accea21f1a56e03521da7`, 87,860 bytes;
- the allocation-application rules pinned to `LC518_R2_C2_SELECTION_PREREGISTRATION_2026-11-27.md`, SHA-256 `ae12ec716ac3c664e996235e828551b2f2b42d5b2326a5d1548de5c6fd892a7a`;
- a verified mapping from selected pair identities to the complete 30-row allocation, including parent-ID ordering, base/extra designation, family mapping, orientation, and preservation-first S-extra treatment.

A substitute archive is not acceptable. A pair-selection result alone does not specify or validate the candidate allocation.

## 6. Owner authorization and bounded-search record

The existing 2026-12-04 owner-message record is **INSUFFICIENT** under Claude's current ruling. Its wording does not by itself establish an exact root selection and acceptance of the final bounded-search snapshot. `FIFA` remains unexplained and must not be silently expanded or interpreted.

The bounded-search JSON must be regenerated from a time-anchored observation of the relevant GitHub refs, with its observation time and the PR #23 head SHA recorded. The 2026-12-05 paginated GitHub branch listing observed 113 branch heads (100 on page 1 and 13 on page 2); this is a count of refs observed, not a claim that all 113 branch trees were recursively inspected. The record must keep these two scopes distinct and list the exact refs actually inspected.

A fresh owner line is required. It must name `LC518-EXPERIMENT-20261203-BEFAFCDDAE3F428080E0E5E904DDD2FA` as the sole initial root and expressly accept the limitations in the final regenerated search record. No agent may author that owner line or convert the old message into fresh acceptance. Until then, BEFA remains a proposal, not an owner-selected root. The registry JSON must not claim `ACCEPTED_BY_OWNER` or `SELECTED_INITIAL_ROOT` on the strength of the old record.

The bounded-search JSON and registry JSON must be regenerated together so the registry points to the exact final search-record digest. They remain blocked from master until the owner line exists and Claude has separately reviewed the exact final bytes of each.

## 7. Activity-record attribution correction

Revision 9 statements attributing the 944-record / ten-page Activity observation, the raw-page digest, or the “independent reproduction” to Claude are not adopted by Claude in the current review. Unless the raw request/response bytes, headers, pagination evidence, and execution provenance are inspected, those claims remain **REPORTED**, not VERIFIED. Re-attribute them to the report/record that actually contains them or preserve them explicitly as reported historical claims. Do not state that Claude performed an independent reproduction unless Claude confirms that attribution for the exact run.

## 8. Continuing holds

- Legacy C2 remains **NOT ESTABLISHED** and separate from B1.
- A targeted exact-title Library search returned adjacent checksum sidecars for the non-R2 REVIEW.zip and R1.zip variants, but did not return the expected R2 ZIP or its duplicate. No R2 archive bytes were fetched or hashed in this turn. The expected R2 digest and size remain unreconciled to an available file. Status: NOT LOCATED / NOT VERIFIED within the current search scope; not proof of global absence. No substitute archive is acceptable.
- The final owner attestation for the regenerated bounded search remains absent.
- The retained-v0.5 full-`main()` regression reproducer remains unexecuted.
- B1 remains blocked by exposure-basis reconciliation, D6 dependence treatment, H6 aggregation/outcome coding, real-target exchangeability, and the absent population manifest/support census.
- Stage 2 execution safeguards remain open: memory enforcement, output capture, and timeout/memory outcome policy. A memory counter exceeding a stated threshold is not, by itself, evidence that the execution was stopped or correctly classified; the actual commit/termination outcome must be recorded.

**No part of this addendum authorizes a draw, allocation, solver execution, B1 reconnection, master commit, or merge of PR #23 as a whole.**
