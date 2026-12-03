# LC518 registry experiment-ID candidate — collision search record

**Date:** 2026-12-03  
**Candidate ID:** `LC518-EXPERIMENT-20261203-D7B3FF9DF2324B538B7EBCDE4465BAD3`  
**Study-purpose key:** `LC518-R2-C2`  
**Status:** Search performed before publication; no candidate identifier was found in the returned repository or Library search results.

## Repository checks

- Repository: `foued2/failure-concentration-study`.
- Default branch at search time: `master`, tip `a1ea722cf21ebd566742068fb16690ac6b55c7e1`.
- Exact candidate-ID code search on the default branch: **0 results**.
- Exact UUID-token code search on the default branch: **0 results**.
- Target branch-name search (`lc518-registry-experiment-candidate`): **0 results**.
- Branch enumeration: 102 branch refs returned across two pages. This is evidence that the target branch name did not already exist; it is not a full content scan of every historical branch.
- GitHub code search is scoped to the repository default branch in the available search action. It does not provide an all-branch historical blob scan.

## Library checks

- Exact candidate-ID and exact UUID-token searches were issued against the accessible Library.
- No returned Library result identified the candidate ID or token. The Library search is ranked retrieval rather than a guaranteed full-corpus literal grep; this is not a proof about unindexed or inaccessible Library content.
- The directly relevant GLM record dated 2026-12-03 was read in full. Its §3 records the prior registry ID as **UNLOCATED / UNKNOWN** and reports GLM's own held-library search for `registry ID`, `experiment ID`, `LC518-EXP*`, and `LC518-REG*` found no artifact issuing an ID. It explicitly says that result is not determinative of absence outside GLM's library.

## Conclusion and limit

No collision was found in the searchable surfaces described above. This is an **accessible-scope collision check**, not a global uniqueness certificate: it does not cover external/private registries, inaccessible sources, unindexed Library content, or a full byte scan of every blob reachable from every historical branch. The candidate therefore remains unsigned and must be reviewed by the owner before it can become a registry issuance.

The candidate ID is generated from an independently generated UUIDv4 token and is not constructed from the Rev5 protocol digest, a Git commit hash, or a branch/ref name. The test suite includes a deliberately hash-derived negative case based on the Rev5 protocol SHA-256 and rejects it.
