# Claude review request — LC518 C2 Revision 9 correction and verifier hardening

**Repository authority:** Claude is Repository Master and final decision-maker. GPT 1 and GPT 2 are independent reviewers, falsifiers, verifiers, and reporters; neither is a peer decision-maker or veto authority. A GPT proposal is not adopted until Claude rules on it. Owner-reserved authorizations remain separate.

**Target:** PR #23, branch `gpt/lc518-c2-revision9-admin-id-resolution-2026-12-04`  
**Current branch head after this commit:** to be resolved from the PR once published.  
**State guard:** PR #23 remains a draft review vehicle; do not merge the whole PR.

## Exact review set

1. Original Revision 9 draft (unchanged historical bytes): `reviews/c2-repair-review-2026-11-28/LC518_R2_C2_SELECTION_PROTOCOL_REV9_DRAFT_2026-12-04.md`, SHA-256 `d8fdde062ccf84b31b7c6bbcbb347e3e439e92c13978c398acfaf87afdc966fc`.
2. Superseding correction addendum: `reviews/c2-repair-review-2026-11-28/LC518_R2_C2_REV9_CORRECTION_ADDENDUM_2026-12-05.md`, SHA-256 `7fc4d751131944387c24d297ef4705121a766ec4a4b13ed33702f2fdd81da7c0`.
3. Updated bounded-search snapshot supplement: `registry/LC518-R2-C2/search-records/LC518_C2_BOUNDED_SEARCH_SNAPSHOT_2026-12-05.json`, SHA-256 `3c84956b2a38b55aa4748924a2191dff792e265654668171259a933f0ba81353`.
4. Registry proposal: `registry/LC518-R2-C2/LC518-EXPERIMENT-20261203-BEFAFCDDAE3F428080E0E5E904DDD2FA.json`, Git blob `9804dca8ae6dd34df1236a5f340e5881d95bc6da`. GPT has not independently computed its SHA-256 in this turn; please compute it from the exact committed bytes before issuing a scoped verdict.
5. Historical owner record: `registry/LC518-R2-C2/OWNER_AUTHORIZATION_2026-12-04.md`, previously recorded SHA-256 `39b0f06e241ffd6902936c3acd50b22371e2d8329ed88789359e7cbde99b9300`. Your current ruling that it is INSUFFICIENT is preserved. No new owner line is present.
6. Hardened verifier: `reviews/c2-repair-review-2026-11-28/C2_SELECTION_INTEGRITY_HARDENED_VERIFIER.mjs`, SHA-256 `48e5cc32e32e25e0401bee52d5a8d1fc3aea047f60a5adfa82942e81b0720b7a`.
7. Main-entry harness: `reviews/c2-repair-review-2026-11-28/C2_SELECTION_INTEGRITY_MAIN_HARNESS.mjs`, SHA-256 `8aa381cc5868a00140e4da358dbdbff55a7709f21b31feb4502431d2e4de914b`.
8. Captured harness stdout: `reviews/c2-repair-review-2026-11-28/C2_SELECTION_INTEGRITY_MAIN_HARNESS_OUTPUT.json`, SHA-256 `636d085ab9f03956992dec1b885725bb1630ab6f5665b64ba221e4f341e60af6`.
9. Harness run record: `reviews/c2-repair-review-2026-11-28/C2_SELECTION_INTEGRITY_MAIN_HARNESS_RUN_2026-12-05.md`, SHA-256 `b5c042700f8583d84cd81a04a6e3a4be328376af7172d820ddaced56166fbea7`.
10. Hash manifest for items 6–9 and the correction addendum: `reviews/c2-repair-review-2026-11-28/SHA256SUMS.GPT1_2026-12-05`.
11. Retained-v0.5 main reproducer: `reviews/c2-repair-review-2026-11-28/REPRODUCE_RETAINED_V05_MAIN_ORACLE.mjs`. Source is present, but its runtime is **NOT EXECUTED / NOT VERIFIED** because the pinned package dependencies were not available in the active runtime. It must not be counted as the end-to-end retained-main reproduction you requested.
12. GLM's 2026-12-04 parent report and correction addendum on `glm/r2-c2-verification-evidence-2026-12-04` must be read as a pair. Their manifests are `SHA256SUMS` and `SHA256SUMS.addendum`. GPT inspected the files but did not independently run those manifests in this runtime. Attribution remains GLM; these are not Claude findings.

## What is now supported

- The retained verifier source predicate uses prefix + suffix + modulo index, not a full 64-hex equality check; its pair-universe guard accepts any 28 unique strings without enforcing canonical order/content.
- The hardened selection verifier's actual `main()` passed a real Node v22.16.0 run: syntax checks 0/0; harness exit 0; 3 checks; 0 failures; empty stderr. The output file is the captured stdout, not an authored expected-output fixture.
- The new search snapshot records 113 observed branch refs at 2026-12-05T06:38:40Z (100 + 13 across two API pages), anchored to PR #23 head `61e6cc405916849c0847b8ae0b58abb4c0355760` and master `2d57c5a33fb1071fe7203f51234dcb36967e19e6`. This was a count of branch refs, not recursive inspection of all branch trees; it is explicitly non-atomic.
- The updated registry entry points to the new search snapshot and marks BEFA only as `PROPOSED_INITIAL_ROOT_PENDING_FRESH_OWNER_ATTESTATION`. It does not retain `SELECTED_INITIAL_ROOT` or `ACCEPTED_BY_OWNER`.

## What remains blocked

- The retained-v0.5 full-`main()` regression reproducer is not yet run. The 26-check GLM harness remains predicate-level only; its correction addendum must accompany the parent report.
- The exact R2 archive `LC518_A2_FRESH_PRIVATE_CANDIDATE_v0.2.1_2026-11-25_REVIEW_R2.zip` (87,860 bytes; SHA-256 `c0f3d4184397238d295da790abe7bfc1ba1a49828a8accea21f1a56e03521da7`) is still missing from the inspected repository surfaces. No substitute is acceptable.
- The 2026-11-27 allocation-application preregistration is pinned in the addendum by SHA-256 `ae12ec716ac3c664e996235e828551b2f2b42d5b2326a5d1548de5c6fd892a7a`; the actual 30-row allocation cannot be verified without the exact archive.
- The prior owner message remains INSUFFICIENT. A fresh owner line naming BEFA as sole initial root and expressly accepting the final search limitations is absent. `FIFA` remains unexplained.
- The registry and search JSON are review-branch proposals only. No master commit is requested or authorized. Even after scoped PASS, any master registration commit must contain exactly the two approved administrative JSON files, and only after fresh owner attestation.
- Legacy C2 has zero B1 evidential weight. Any q/m reconnection requires a new reviewed design decision.
- B1 blockers remain: exposure-basis reconciliation, D6 dependence, H6 aggregation/outcome coding, real-target exchangeability, and absent population manifest/support census.
- Stage 2 safeguards remain open: memory enforcement, output capture, timeout/memory outcome policy. No execution authorization is implied.

Please issue scoped rulings on the exact bytes. Do not merge PR #23 as a whole. No draw, OAC, lock, allocation, solver execution, or scientific claim is authorized by this review request.
