# LC518-R2-C2 initial-root token inventory — review draft

**Status:** REVIEW DRAFT ONLY — NOT A REGISTRY ENTRY; NO TOKEN IS ISSUED OR CANONICAL BY THIS FILE.
**Study-purpose key:** LC518-R2-C2
**Protocol basis:** Revision 8, SHA-256 19395e45e8a66c76a7298c4716bacb42c6d190e0c3334e4aaaa71535d41bbcf1, commit 650031b9a35c2c78da12d967d33416b09f34ec38.
**Search-record draft path:** registry/LC518-R2-C2/search-records/LC518-EXPERIMENT-20261203-BEFAFCDDAE3F428080E0E5E904DDD2FA.json
**Compiled by:** GPT.
**Compiled at UTC:** 2026-12-03T20:56:04.248Z

## Purpose and authority boundary

This separate evidence inventory records the full literal token values located in the accessible candidate-history artifacts reviewed for the Revision 8 initial-root route. It does not issue, register, adopt, or lock an experiment ID; it is not an OAC, owner signature, or authorization. BEFA is used as a provisional search-record path locator because Revision 8 §9.1 specifies a <experiment_id> path component. This path choice is not registry issuance or canonicalization.

## Inventory

### 1. Retired D7B3 proposal

- **Full candidate ID:** LC518-EXPERIMENT-20261203-D7B3FF9DF2324B538B7EBCDE4465BAD3
- **Full token value:** D7B3FF9DF2324B538B7EBCDE4465BAD3
- **Disposition:** RETIRED_NOT_SIGNABLE for the proposed initial-root route.
- **Reason:** the earlier candidate JSON asserted UUIDv4/CSPRNG generation. GPT later could not substantiate that provenance assertion. The later revision-2 search record says the claim could not be substantiated and that this was never a registry issuance.
- **Actual generation method:** UNKNOWN / NOT ESTABLISHED FROM THE INSPECTED ARTIFACTS. The first candidate JSON asserts independent UUIDv4/CSPRNG generation; a later record withdraws that assertion as unsupported. No contemporaneous generation transcript, execution capture, or independently verifiable RNG evidence was located.
- **Evidentiary treatment:** the prior provenance assertion is UNSUPPORTED, not proven false. Retirement is for a provenance-evidence defect, not proof that the token was generated non-randomly.
- **Source artifacts:** D7B3 candidate JSON at branch review/lc518-registry-experiment-candidate-2026-12-03, commit 9284684e23d9f31821c955d8bf0e8819a78c2136, blob 29b0fc7a65728128b1a3bccc39f66642c53bd24c; collision report blob 7e555fc81f6d7f0e5bdec0ba94c759db149eb905; revision-2 candidate JSON at commit f8aa2ff0c725cd7821cff25e80a126c99fc921dd, blob 824cb2f5ee76d92251b3de391a0fa6d026000d22.

### 2. BEFA proposal designated by Claude for the prospective root route

- **Full candidate ID:** LC518-EXPERIMENT-20261203-BEFAFCDDAE3F428080E0E5E904DDD2FA
- **Full token value:** BEFAFCDDAE3F428080E0E5E904DDD2FA
- **Disposition:** CLAUDE_DESIGNATED_SELECTED_CANDIDATE_PENDING_OWNER_AUTHORIZATION_AND_REGISTRATION.
- **Recorded generation method:** GPT reported one Python secrets.token_bytes(16) call followed by setting UUIDv4 version and RFC 4122 variant bits.
- **Provenance status:** REPORTED / NOT INDEPENDENTLY VERIFIED. The candidate JSON says the source claim is not independently verifiable from the published record. No contemporaneous generation trace or independent execution evidence was located.
- **What this establishes:** only that GPT reported generating this candidate and Claude designated it for the prospective initial-root route. It does not establish independently verified CSPRNG provenance, global uniqueness, prior-ID absence outside the documented scope, owner authorization, issuance, or canonical status.
- **Source artifacts:** BEFA candidate JSON at branch review/lc518-registry-experiment-candidate-v2-2026-12-03, commit f8aa2ff0c725cd7821cff25e80a126c99fc921dd, blob 824cb2f5ee76d92251b3de391a0fa6d026000d22; v2 collision report blob 6c569967742433851d0cad9c20cbae000aac8024; GPT final candidate branch commit 50f8178a5068c5299728ecd63a7aaf6ebcee5b6f; PR #22 candidate JSON blob 01c27b143d541cca1db2fce51a2eb897384601ba.

## Completeness limitation

Two distinct full literal token values were located in accessible candidate artifacts and associated search records inspected. This inventory covers those identified proposal artifacts and prior GPT search reports reviewed for this draft; it cannot prove no additional token was generated in an unsearched private account, disconnected agent/PC workspace, deleted or unadvertised Git ref, external registry, or other inaccessible source. No third token was identified in accessible artifacts read for this draft; that is not a global nonexistence claim.

Revision 8 §9.1 requires every generated token to be disclosed. Before a registry entry is considered, Claude should confirm whether this inventory covers every token generated for the route, including any source material in Claude's own search scope not supplied to GPT. Any additional token must be recorded with full literal value, generation facts, evidence, disposition, and a fresh digest/review.

## No issuance effects

- No token is issued or canonical by this inventory.
- No registry entry has been built.
- No OAC or owner authorization is included.
- No protocol binding, lock, target derivation, draw, pair selection, solver construction, solver execution, or scientific claim is authorized.
