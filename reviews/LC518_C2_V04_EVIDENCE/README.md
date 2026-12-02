# LC518 C2 v0.4 — Bounded Verification Evidence

**Status:** implementation evidence for a draft only; no draw, pair selection, adoption, or solver work.  
**Only live beacon fetched:** fixed historical Quicknet round 1. The stopped round 34323983 was not requested or reused.

## Artifacts

- `../LC518_R2_C2_SELECTION_PROTOCOL_v0.4_2026-11-27.md` — draft amendments and unresolved protocol requirements.
- `verify_drand_c2_v04.mjs` — bounded verifier and fault-injection tests; SHA-256 `e5ad951d943592e0ce19fb6873ffc6548f85ccd15366f34bc31e072b8c302382`.
- `run-evidence.json` — structured source responses, package/lock identities, test fixture outcomes, and the retained stopped-attempt facts; generated `2026-11-27T11:47:47.033Z`, SHA-256 `7dabc2afd075800ce2fb6feeead7b21991cbd7a5913faaff630186567816a87f9`.
- `RUN_OUTPUT.txt` — JSON-shaped stdout snapshot from the successful bounded verifier run; it is retained as a text record, not represented as an OS-native redirected log.
- `drand-client-1.4.2.tgz` — npm package tarball; 551,599 bytes; SHA-1 `f9108eef6881e62c0c0f154f30f7bd0a818ea809`; registry integrity `sha512-jeNJmrVplfgIA/GVndxxJ5mo8y63BS2pEdNhk1siU4pQ+z/BnxsqRnxjH9ag1ip887s12SEgo0MTZPbQNz27NA==`.
- `package.json` and `package-lock.json` — `drand-client` exactly pinned to `1.4.2`; direct test dependency `@noble/curves` exactly pinned to `1.9.7`. The lockfile records the complete resolved dependency tree and integrity values.
- `drand-http-api-docs.snapshot.html` and `npm-metadata.json` — retained source snapshots; metadata was fetched from the npm registry package-version endpoint.

Other identity references: npm metadata snapshot SHA-256 `c39a7bc2b282e6e513a50f5ce9a8e41d7cdfc4f5276d28a35acd69565c8aa5af`; HTTP API documentation snapshot SHA-256 `cc87c4d084f12d30bbdc2c132f1be864a72e48dfe985edbecb7f321c8b0eada6`; package tarball SHA-256 `81de34afba38520b461152bf032cfb5139bb6ced205bf9f50bc8216fdc394eef`; lockfile SHA-256 `7a1375707949ea4803d6a7253671199d987ee3f4bd7e93c9ca8706ea20196cde`; v0.4 protocol draft SHA-256 `a3364c000927392bf55a01c4964c726f050e27e19a6044dde0e5b301a79185`.

## Commands and outcomes

Executed from the project root (PowerShell):

```text
npm install --prefix reviews\LC518_C2_V04_EVIDENCE --ignore-scripts --no-audit --no-fund
node --check reviews\LC518_C2_V04_EVIDENCE\verify_drand_c2_v04.mjs
node reviews\LC518_C2_V04_EVIDENCE\verify_drand_c2_v04.mjs
```

All three commands completed with exit code `0`; the install reported `up to date`, syntax check emitted no errors, and the verifier printed the results summarized in `RUN_OUTPUT.txt`. The latest verifier run completed at `2026-11-27T11:47:47Z`; its full machine-readable output is `run-evidence.json`.

## Results

- Registry metadata for `drand-client@1.4.2` and its tarball integrity were checked against the downloaded tarball.
- The installed native v1 client verified Cloudflare Quicknet round 1. A fixed drand.sh v2 response for the same round was normalized by a clearly labeled test adapter and cryptographically verified; decoded signature bytes and locally derived SHA-256 randomness agreed across the two responses.
- **Native v2 client test: NOT SATISFIED.** `drand-client@1.4.2` exposes no native v2 client. The adapter path is not a substitute for the requested v2 client integration; protocol approval remains blocked on a pinned, reviewed v2-capable client or an explicitly authorized alternative.
- All nine stage-specific negative fixtures passed at their expected first rejection stage: HTTP non-2xx, malformed JSON, wrong chain hash, wrong public key, wrong round, malformed signature hex, wrong signature length, tampered signature with recomputed randomness, and incorrect supplied v1 randomness.
- D1 full-workflow fault injection aborted at `BLS_VERIFICATION`, as expected for a different invalid signature. D2 comparator injection rejected at `RELAY_AGREEMENT`; its inputs are explicitly fault-injected comparator objects, not claimed valid signatures.
- The verifier checks the 378-pair rejection boundary: maximum accepted `...ffef` passes; first rejected `...fff0` and maximum uint256 are rejected before rank/pair mapping. It also reproduces the 28-pair universe's 224-byte serialization and SHA-256 `d5e54cd8a071fde1fd06a897b611fb9d39bfa28f5aeecb06e46537a2f93149bd`.
- The stopped-round investigation is based solely on the existing local attempt record. The retained successful v2 payload omitted wire `randomness`; the then-locked protocol required it and did not permit derivation. The exact initial failed response status/body were not retained. The withdrawn v2-omission explanation does not change the correctness of the procedural stop under the old preregistration.

## Limits and authorization

The historical client test is not a draw or an end-to-end replacement-selection execution. The direct v2 client requirement remains open. No target round was selected, no pair rank or identities were calculated, no allocation was changed, and no solver or candidate validator was run. Claude's explicit protocol PASS and owner authorization are still required before any new draw attempt.
