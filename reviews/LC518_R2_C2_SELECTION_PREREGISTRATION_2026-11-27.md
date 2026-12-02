# LC518 R2 C2 Repeat-Pair Replacement: Pre-draw Protocol

**Protocol lock date:** 2026-11-27 (exact lock time and SHA-256 are recorded in the separate draw record before the beacon round is retrieved)  
**Authority:** Owner disposition of Rev11 §4 criterion C2, 2026-11-27  
**Rev11 identity:** SHA-256 `530dad4baf77c00a0afa76f91321c567fcbdfe4cf4a5ae6d0bee336c5dfac739`  
**Input candidate:** R2 ZIP `LC518_A2_FRESH_PRIVATE_CANDIDATE_v0.2.1_2026-11-25_REVIEW_R2.zip`, SHA-256 `c0f3d4184397238d295da790abe7bfc1ba1a49828a8accea21f1a56e03521da7`

## Purpose and firewall

This record fixes a prospective, outcome-independent method to select exactly two distinct repeated mechanism pairs under the owner's C2 disposition. Synthetic A7 results, prior pair-specific performance, and any solver, diagnostic-bank, or held-out outcome are not inputs to the draw or its mapping. The old R2 selection (`M01/M08` and `M02/M04`) remains historical evidence and will not be silently edited.

The agent conducting this procedure has previously reviewed A7 outputs. Accordingly, no pair identity will be manually selected, rejected, or substituted; pair identities are determined only by the public beacon output and the algorithm below. If a resulting allocation or validation condition cannot be met, stop and report it—do not redraw.

## Eligible universe and random source

1. The eligible universe is all 28 unordered pairs from `M01` through `M08`, each pair listed once. Sort mechanism labels by their numeric suffix and enumerate pairs in lexicographic combination order: `(M01,M02)`, `(M01,M03)`, …, `(M07,M08)`.
2. Use drand Quicknet (beacon ID `quicknet`, chain hash `52db9ba70e0cc0f6eaf7803dd07447a1f5477735fd3f661792ba94600c84e971`, period 3 seconds, genesis time `1692803367`, public key `83cf0f2896adee7eb8b5f01fcad3912212c437e0073e911fb90022d3e760183c8c4b450b6a0a6c3ac6a5776a2d1064510d1fec758c921cc22b0e17e63aaf4bcb5ed66304de9cf809bd274ca73bab4af5a6e9c76a4bc09e76eae8991ef5ece45a`). Public API documentation: `https://docs.drand.love/developer/http-api`; chain metadata endpoint: `https://api.drand.sh/v2/beacons/quicknet/info`; round endpoint: `https://api.drand.sh/v2/beacons/quicknet/rounds/{round}`.
3. After this file's exact bytes are hashed and the lock time is recorded, use the first Quicknet round whose scheduled time `genesis_time + (round - 1) * period` is at least 60 seconds after that lock time. Record the lock time, target round, full JSON response, and source URLs. Do not use any earlier round. Polling the same target round until it is published is allowed; changing the target round is not.
4. Retrieve the round only from the chain-specific endpoint above. Independently re-fetch chain metadata and compare beacon ID, chain hash, period, genesis time, and public key with the pinned values. Verify that the round response's `round` equals the requested target, `randomness` is 64 hexadecimal characters, and `signature` is present. Preserve the full metadata and round responses. A reviewer can independently retrieve that exact round and cryptographically verify it against the published Quicknet chain public key and scheme.

## Pair selection algorithm

1. Parse the 32-byte `randomness` hexadecimal string as one unsigned big-endian integer `R`.
2. Set `rank = R mod 378`, where `378 = choose(28, 2)`. This is a single deterministic mapping; it uses no rerolls, additional entropy, or rejection of pair combinations.
3. Enumerate all 378 two-element subsets of the ordered 28-pair universe in lexicographic combination order. The subset at zero-based index `rank` is the selected set. Sort its two pair labels in the original universe order and label them `REPEAT-1` and `REPEAT-2` in that order. Thus the draw selects exactly two distinct pairs without replacement.

## Deterministic allocation application

The existing R2 allocation is the immutable starting template. The only possible source rows for removing an old extra copy are the four rows currently holding the old repeated pairs:

- `M01/M08`: `FRESH-PAIR-07` / parent `G01` / family `K1`, and `FRESH-PAIR-14` / parent `G29` / family `K5`.
- `M02/M04`: `FRESH-PAIR-09` / parent `G02` / family `K1`, and `FRESH-PAIR-29` / parent `G09` / family `K2`.

Apply these rules mechanically:

1. If an old pair is selected, keep both of its existing rows as its two repeated assignments. If an old pair is not selected, keep one of its two rows as its single base assignment and make the other row available for a newly selected pair. The unselected old pair's retained row is the one not used as a source row.
2. For each selected pair that is not already one of the old repeated pairs, identify its unique base row in the R2 allocation. Its extra assignment must use one available source row whose parent family differs from that base row's family. Select source rows by enumerating all valid one-to-one mappings in selected-pair order and choosing the lexicographically smallest tuple of source parent IDs. No manual choice is permitted. If no such mapping exists, stop without changing selected pair identities.
3. In a newly assigned repeat row, set `SA_mutation_A` / `SB_mutation_B` to the exact reverse of that selected pair's unchanged base-row orientation. Both copies of each selected pair must therefore be in different families and have reversed orientations. The `pair` label is the numeric-order canonical label. Mark both selected-pair rows with their `REPEAT-1` or `REPEAT-2` label; all other rows are `BASE`.
4. Preserve the existing R2 `S_extra` count quotas exactly (`M01=3`, `M06=3`, and each of `M02`, `M03`, `M04`, `M05`, `M07`, `M08` = 4) and prohibit `S_extra` from matching either pair mechanism in the same parent row. First keep all unaffected-row `S_extra` values and assign the affected rows the lexicographically smallest feasible permutation of their original `S_extra` multiset, ordering rows by parent ID and mechanism choices by numeric suffix. If that is infeasible, use the lexicographically smallest complete assignment over all 30 rows satisfying the same fixed quotas and no-collision rule. Feasibility is decided mechanically by a complete bipartite matching check; if no assignment exists, stop and report failure without changing the selected pairs.
5. Keep all parent IDs, family IDs, assignment IDs, planned version IDs, and non-allocation design fields unchanged unless a derived file must be regenerated to match the changed allocation. Do not construct or execute any parent solver.

## Revalidation and stop conditions

After the draw is locked, rebuild the candidate as a new artifact; retain R2 byte-for-byte. Update repeat-dependent allocation/compatibility records, the allocation-diff baseline, repeat-order checks, and any derived incidence, raw-floor, A7, report, and manifest files. Run the included candidate validator and synthetic A7/repeat-order checks against the rebuilt candidate in a disposable directory. Record exact commands, outputs, exit codes, and the new archive SHA-256.

Do not relax or suppress any existing validation requirement merely to force a pass. If this selection exposes an incompatible balance constraint, a missing parent-family compatibility, or a failed support check, retain the random selection, report the failure, and leave the candidate unadopted. This protocol authorizes no source construction, solver execution, Rev11 amendment, adoption, or publication.
