# LC518 registry experiment-ID candidate — revision 2 collision-scope record

- **Date:** 2026-12-03
- **Proposed candidate:** `LC518-EXPERIMENT-20261203-BEFAFCDDAE3F428080E0E5E904DDD2FA`
- **Retired candidate:** `LC518-EXPERIMENT-20261203-D7B3FF9DF2324B538B7EBCDE4465BAD3`
- **Study-purpose key:** `LC518-R2-C2`

**Status:** Branch-head content scan complete across all 104 remote heads advertised at scan time; external/private registries and non-branch objects remain outside scope.

## 1. Candidate and retired-token distinction

The D7B3 candidate from the prior branch is **RETIRED_NOT_SIGNABLE**. Its prior JSON stated that its token was generated from a cryptographically secure random source, but GPT could not substantiate that statement. The old branch and commit remain unchanged as historical evidence. D7B3 was a proposal only; it was never a registry issuance.

The BEFA candidate is the replacement proposal. Its record states the token-generation account exactly as GPT reported it: one Python `secrets.token_bytes(16)` call followed by setting UUIDv4 version and RFC 4122 variant bits. That provenance is explicitly marked **REPORTED_NOT_INDEPENDENTLY_VERIFIED**. This search record does not independently prove token provenance or non-derivation.

The actual prior registry experiment ID remains **UNLOCATED / UNKNOWN**. Neither D7B3 nor BEFA is represented as recovery of that prior ID.

## 2. Repository and remote-head searches

- Repository: `foued2/failure-concentration-study`.
- Default branch at scan time: `master`, tip `a1ea722cf21ebd566742068fb16690ac6b55c7e1`.
- Exact searches on the searchable default-branch index for both full candidate IDs and their 32-character tokens returned zero results.
- A local `git ls-remote --heads origin` returned 104 advertised branch heads; after `git fetch origin`, the local `refs/remotes/origin/*` set contained the same 104 heads. No advertised branch head was missing locally.
- The following read-only PowerShell scan searched every fetched remote head for the retired ID/token and replacement ID/token, including binary blobs:

```powershell
$refs = @(git for-each-ref '--format=%(refname)' refs/remotes/origin/ | Where-Object { $_ -ne 'refs/remotes/origin/HEAD' })
foreach ($token in @(
  'LC518-EXPERIMENT-20261203-D7B3FF9DF2324B538B7EBCDE4465BAD3',
  'D7B3FF9DF2324B538B7EBCDE4465BAD3',
  'LC518-EXPERIMENT-20261203-BEFAFCDDAE3F428080E0E5E904DDD2FA',
  'BEFAFCDDAE3F428080E0E5E904DDD2FA'
)) {
  git grep '-l' '-a' '-F' $token @refs
}
```

**Branch-scan results:**

- The retired D7B3 full ID and token occur in `registry/COLLISION_SEARCH_2026-12-03.md` and `registry/LC518_EXPERIMENT_ID_CANDIDATE_2026-12-03.json` on both `origin/review/lc518-registry-experiment-candidate-2026-12-03` and `origin/review/lc518-registry-experiment-candidate-v2-2026-12-03`.
- The replacement BEFA full ID and token occur in those two files on `origin/review/lc518-registry-experiment-candidate-v2-2026-12-03`. This is an existing unsigned proposal occurrence, not evidence of registry issuance.
- All four searches returned matches with exit code 0; no read errors or advertised branch heads that could not be scanned were reported. Thus, no fetched remote branch head was unscanned at scan time.
- This scan is limited to blobs reachable from the 104 advertised heads fetched from this `origin` remote. It does not cover deleted/unadvertised refs, unreachable objects, other repositories/remotes, external registries, or unindexed/inaccessible Library content.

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

No occurrence was found in the searchable default-branch index or returned Library retrieval results, but the replacement text already occurs in the unsigned v2 proposal branch as detailed above. The full current remote-head scan found no unread or unscanned advertised branch heads; deleted/unadvertised refs, unreachable objects, other remotes, external/private registries, and unindexed/inaccessible Library surfaces remain outside scope. This is not a global uniqueness certificate.

The candidate remains unsigned and unissued. The prior registry identifier remains UNLOCATED / UNKNOWN. No protocol adoption, OAC, lock, selection, draw, solver construction, or solver execution is authorized by this record.
