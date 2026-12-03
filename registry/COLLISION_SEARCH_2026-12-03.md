# LC518 registry experiment-ID candidate — revision 2 collision-scope record

**Date:** 2026-12-03  
**Proposed candidate:** `LC518-EXPERIMENT-20261203-BEFAFCDDAE3F428080E0E5E904DDD2FA`  
**Retired candidate:** `LC518-EXPERIMENT-20261203-D7B3FF9DF2324B538B7EBCDE4465BAD3`  
**Study-purpose key:** `LC518-R2-C2`  
**Status:** Accessible-scope repository/Library searches only; full branch-content scan remains pending Luna.

## 1. Candidate and retired-token distinction

The D7B3 candidate from the prior branch is **RETIRED_NOT_SIGNABLE**. Its prior JSON stated that its token was generated from a cryptographically secure random source, but GPT could not substantiate that statement. The old branch and commit remain unchanged as historical evidence. D7B3 was a proposal only; it was never a registry issuance.

The BEFA candidate is the replacement proposal. Its record states the token-generation account exactly as GPT reported it: one Python `secrets.token_bytes(16)` call followed by setting UUIDv4 version and RFC 4122 variant bits. That provenance is explicitly marked **REPORTED_NOT_INDEPENDENTLY_VERIFIED**. This search record does not independently prove token provenance or non-derivation.

The actual prior registry experiment ID remains **UNLOCATED / UNKNOWN**. Neither D7B3 nor BEFA is represented as recovery of that prior ID.

## 2. Repository searches performed by GPT

- Repository: `foued2/failure-concentration-study`.
- Default branch: `master`, observed tip `a1ea722cf21ebd566742068fb16690ac6b55c7e1`.
- Exact searches on the searchable default-branch index for the BEFA full candidate ID and token returned zero results.
- Exact searches on the searchable default-branch index for the retired D7B3 full candidate ID and token returned zero results.
- The new branch name was searched before creation and no matching branch was returned.
- Earlier branch enumeration returned 103 refs including the original D7B3 proposal branch; 102 other branch heads were not content-scanned by GPT. The GitHub code-search action available here is default-branch scoped, and a branch-qualified `ref:` query did not return useful content results even when directly fetched candidate content was present on that branch.

**Outstanding:** Luna is to perform a local, read-only content search over every available remote branch head for both BEFA and retired D7B3 tokens. This collision record does not claim that the 102 branch heads have been searched. Luna must report the exact command, each remote ref covered, and any refs that could not be fetched or searched. Signing should remain gated on that report.

## 3. Library searches

Exact-token queries for BEFA and retired D7B3 were submitted to the accessible Library search. The returned ranked results did not identify either candidate token. This is not a guaranteed literal scan of every Library object and does not cover unindexed or inaccessible content.

The GLM record dated 2026-12-03 was separately read in full. It records the historical registry identifier as **UNLOCATED / UNKNOWN** and states that GLM's own held-Library search found no issuing artifact, while expressly disclaiming a global negative conclusion.

## 4. Hash-prefix property-test result

The revised validator computes SHA-256 for the 65,536 deterministic ASCII inputs `LC518-HASH-PREFIX-PROPERTY-00000000` through `LC518-HASH-PREFIX-PROPERTY-00065535`. For each digest, it formats the first 128 bits as a candidate token and applies the UUIDv4 version/variant grammar.

- Samples: `65,536`
- UUIDv4-shaped prefixes accepted: `1,085`
- Rejected: `64,451`
- Observed acceptance rate: `1.655579%`
- Expected rate for uniform 128-bit prefixes under the UUIDv4 version and RFC 4122 variant constraints: `1/64 = 1.562500%` (expected count `1,024`)
- Standardized deviation from expected count: `z = 1.9213`

Sample 7 is a documented counterexample:

- SHA-256: `69BD9A61BE464B1C85A3AC1B471D8FAC0DE928D72E9360FE5BC0E03E7306CBBC`
- First 128 bits: `69BD9A61BE464B1C85A3AC1B471D8FAC`
- Formatted candidate-shaped value: `LC518-EXPERIMENT-20261203-69BD9A61BE464B1C85A3AC1B471D8FAC`
- UUIDv4 grammar: **PASS**

Interpretation: a UUIDv4 bit-shape validator rejects most unmodified SHA-256 prefixes but accepts some. It therefore cannot prove that a candidate token was not derived from a hash. The validator makes no universal hash-rejection claim.

## 5. Scope and decision limit

No collision was found in the default-branch code-search results or returned Library retrieval results. The other 102 branch heads remain unscanned by GPT pending Luna's local read-only scan. The external/private registry and unindexed/inaccessible Library surfaces are not covered. This is not a global uniqueness certificate.

The candidate remains unsigned and unissued. The prior registry identifier remains UNLOCATED / UNKNOWN. No protocol adoption, OAC, lock, selection, draw, solver construction, or solver execution is authorized by this record.
