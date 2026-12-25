# Claude review request — consolidated LC518 C2 Revision 9 and administrative-ID records

**Repository authority:** Claude is Repository Master and final decision-maker. GPT 1 and GPT 2 are independent reviewers, falsifiers, verifiers, and reporters; neither is a peer decision-maker or veto authority. A GPT proposal is not adopted until Claude rules on it. Owner-reserved authorizations remain separate.

**Target:** PR #23, branch `gpt/lc518-c2-revision9-admin-id-resolution-2026-12-04`. Inspect the exact current head and exact bytes below; do not infer a fixed head from this request.
**State guard:** PR #23 remains a draft review vehicle. Do not merge PR #23 as a whole. `master` remains unchanged by this review round.

## 1. Consolidated Revision 9 — one canonical file and one sidecar

1. `reviews/c2-repair-review-2026-11-28/LC518_R2_C2_SELECTION_PROTOCOL_REV9_DRAFT_2026-12-04.md`
   - SHA-256: `780bc901902e553b96f2c4f79819603e9396584ce8ac9ba91ccba4835af5a413`
   - This is the single canonical Revision 9 review file; it integrates the corrections previously split into the 2026-12-05 addendum.
2. `reviews/c2-repair-review-2026-11-28/LC518_R2_C2_SELECTION_PROTOCOL_REV9_DRAFT_2026-12-04.md.sha256`
   - The one external SHA-256 sidecar. The digest is not embedded in the protocol.
3. `reviews/c2-repair-review-2026-11-28/LC518_R2_C2_REV9_CORRECTION_ADDENDUM_2026-12-05.md` remains superseded historical input only, not a second operative protocol document.

Please issue a scoped PASS or NOT PASS on the exact consolidated file and sidecar digest. Review the complete canonical bytes, not the earlier base-plus-addendum pair.

## 2. Bounded-search record and registry proposal

1. Canonical full search record: `registry/LC518-R2-C2/search-records/LC518-EXPERIMENT-20261203-BEFAFCDDAE3F428080E0E5E904DDD2FA.json`
   - SHA-256: `43de64ed168888b7d0f1849a5aff738edc3841efde358e8a26ec8939ff27d225`
   - It records aliases/terms, exact GitHub refs and file scopes, Gmail/Drive query terms and scope as attributed to the source record, the 191-message Trash enumeration, local/agent search limitations, and the inaccessible second Drive account's 403.
   - It contains no owner-acceptance, owner-insufficiency, selected-root, or other owner-status fields.
2. Supporting branch-listing observation: `registry/LC518-R2-C2/search-records/LC518_C2_BOUNDED_SEARCH_SNAPSHOT_2026-12-05.json`
   - SHA-256: `f797f243b5fcdb9e1f0e53336f5fa5bd1014408f08bcd37f9df9c9ec8918bb94`
   - It is only a time-specific 113-ref observation (100 + 13 across two API pages at 2026-12-05T06:38:40Z), not a full search record or recursive tree census.
3. Registry proposal: `registry/LC518-R2-C2/LC518-EXPERIMENT-20261203-BEFAFCDDAE3F428080E0E5E904DDD2FA.json`
   - SHA-256: `f42bb1680cc41b7a82ca6560792c07c0001e2bbfb594d84aef77b40c699b857e`
   - It points to the canonical full search record and remains `PROPOSED_INITIAL_ROOT_PENDING_FRESH_OWNER_ATTESTATION`; it is not an issued registry root.

The 110, 111, and 113 branch-count observations are distinct and non-atomic; none is a stable repository count. The 113 observation is anchored to PR #23 head `61e6cc405916849c0847b8ae0b58abb4c0355760` and master `2d57c5a33fb1071fe7203f51234dcb36967e19e6` at 06:38:40Z. It does not show recursive inspection of all 113 branch trees.

## 3. Owner authorization — fresh line still required

The 2026-12-04 message remains preserved verbatim in `registry/LC518-R2-C2/OWNER_AUTHORIZATION_2026-12-04.md`. Claude's current ruling is that it is insufficient for accepting the final regenerated bounded-search snapshot. A fresh owner line remains absent. It must expressly name `LC518-EXPERIMENT-20261203-BEFAFCDDAE3F428080E0E5E904DDD2FA` as the sole initial root and accept the limitations in the exact canonical search record by path and SHA-256. No agent writes, infers, edits, or substitutes that line. `FIFA` remains unexplained.

The bounded-search JSON contains factual search scope/results only; owner status belongs in the separate owner-authorization record. BEFA remains a proposal until a qualifying fresh owner line exists and Claude issues separate scoped PASS verdicts on the exact search JSON and registry JSON.

## 4. Verifier evidence and limitations

- Retained v0.5 verifier: `reviews/LC518_R2_C2_V05_EVIDENCE/verify_drand_c2_v05.mjs`; SHA-256 `2483027442339db0cc5cdd246f160c24a38bf86ab57842a88c4b598b6304068f`. Its retained test evidence covers SHA-256 primitive vectors, synthetic vector/index cases, injected rejection/counter increment, and boundary cases.
- Hardened verifier: `reviews/c2-repair-review-2026-11-28/C2_SELECTION_INTEGRITY_HARDENED_VERIFIER.mjs`; SHA-256 `48e5cc32e32e25e0401bee52d5a8d1fc3aea047f60a5adfa82942e81b0720b7a`.
- Harness: `reviews/c2-repair-review-2026-11-28/C2_SELECTION_INTEGRITY_MAIN_HARNESS.mjs`; SHA-256 `8aa381cc5868a00140e4da358dbdbff55a7709f21b31feb4502431d2e4de914b`.
- Captured stdout: `reviews/c2-repair-review-2026-11-28/C2_SELECTION_INTEGRITY_MAIN_HARNESS_OUTPUT.json`; SHA-256 `636d085ab9f03956992dec1b885725bb1630ab6f5665b64ba221e4f341e60af6`.
- Run record: `reviews/c2-repair-review-2026-11-28/C2_SELECTION_INTEGRITY_MAIN_HARNESS_RUN_2026-12-05.md`; SHA-256 `b5c042700f8583d84cd81a04a6e3a4be328376af7172d820ddaced56166fbea7`.
- Hardened verifier actual `main()` harness: Node v22.16.0, exit 0, three checks, zero failures, empty stderr. This is not an execution of the retained v0.5 `main()`.
- `REPRODUCE_RETAINED_V05_MAIN_ORACLE.mjs` remains NOT EXECUTED / NOT VERIFIED; do not count it as an end-to-end retained-main reproduction.
- GLM's 2026-12-04 parent report and correction addendum are a paired GLM-attributed package. The correction limits the 26-check harness evidence to predicate-level.

## 5. R2 archive status

The expected archive is `LC518_A2_FRESH_PRIVATE_CANDIDATE_v0.2.1_2026-11-25_REVIEW_R2.zip`, expected size 87,860 bytes and expected SHA-256 `c0f3d4184397238d295da790abe7bfc1ba1a49828a8accea21f1a56e03521da7`. A targeted exact-title Library search did not return that ZIP or the proposed duplicate; it returned checksum sidecars for the non-R2 REVIEW and R1 variants. No R2 archive bytes were materialized or hashed in this review turn. Status is NOT LOCATED / NOT VERIFIED within the inspected search scope, not proof of global absence. No substitute is acceptable.

The allocation-application preregistration remains pinned by SHA-256 `ae12ec716ac3c664e996235e828551b2f2b42d5b2326a5d1548de5c6fd892a7a`. The full 30-row mapping against the exact archive remains NOT VERIFIED. No allocation approval, OAC, lock, draw, or solver work is authorized.

## 6. Scientific and governance limits

- Legacy C2 has zero B1 evidential weight and contributes no observations to the B1 estimand.
- B1 remains untested and blocked by exposure-basis reconciliation, D6 dependence treatment, H6 aggregation/outcome coding, real-target exchangeability, and the absent population manifest/support census. These take priority over the C2 administrative-ID route.
- Stage 2 safeguards remain open: memory enforcement, output capture, and timeout/memory outcome policy. No Stage 2 GO is implied.
- The 944-record/ten-page Activity observation and raw page-1 digest remain REPORTED; raw page bodies and headers are not preserved for independent verification.
- No owner attestation, master commit, protocol adoption, OAC, lock, production beacon query, pair draw, allocation approval, solver construction/execution, B1 reconnection, or scientific result is authorized.

Please issue separate scoped rulings on the exact consolidated protocol, canonical search JSON, and registry proposal. Do not merge PR #23 as a whole.
