# LC518 Rev11 C2 Replacement Selection Protocol v0.4 — Draft

**Status: DRAFT. NOT APPROVED. NOT LOCKED. NO DRAW AUTHORIZED.**  
**Date:** 2026-11-27  
**Protocol source being revised:** `reviews/LC518_R2_C2_SELECTION_PREREGISTRATION_2026-11-27.md` (SHA-256 `CE5AF1A4EBF76783D742D6CAC297613C1FBDF6A2A052251CB5C075B724CC3128`)  
**Stopped attempt:** `reviews/LC518_R2_C2_SELECTION_ATTEMPT_2026-11-27.md`; round 34323983 is permanently excluded from any replacement attempt.  
**R2 input candidate:** `LC518_A2_FRESH_PRIVATE_CANDIDATE_v0.2.1_2026-11-25_REVIEW_R2.zip`, SHA-256 `c0f3d4184397238d295da790abe7bfc1ba1a49828a8accea21f1a56e03521da7`.

This draft revises the selection procedure only. It does not adopt R2, amend Rev11, authorize a draw, construct parent sources, execute solvers, or authorize publication.

## 1. Revision history and source corrections

- **v0.2:** contained incorrect hexadecimal strings for the rejection boundary.
- **v0.3:** corrected the maximum accepted 256-bit value to `ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffef` and the first rejected value to `fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff0`. The arithmetic is `2^256 mod 378 = 16`, so these are the rejection-sampling boundary values for the 378-subset mapping. The value equal to the first rejected boundary is rejected.
- Independent Python and Node.js implementations were reported to reproduce four digest vectors, yielding pair indices `5, 23, 19, 13`, and the pair-universe serialization hash. The canonical pair universe used here is the 28 lexicographically ordered lines `M01/M02` through `M07/M08`, UTF-8 encoded with LF after every line (224 bytes); its SHA-256 is `d5e54cd8a071fde1fd06a897b611fb9d39bfa28f5aeecb06e46537a2f93149bd`. The full four digest-vector inputs and outputs were not present in the local predecessor records inspected for this draft; this statement records the reported independent result and must not be mistaken for a fresh reproduction of those vectors.
- The prior explanation that the successful response for round 34323983 lacked `randomness` because of the API v2 endpoint is withdrawn as an explanation of the event. The retained successful URL is `https://api.drand.sh/v2/beacons/quicknet/rounds/34323983`, which identifies v2 by its path; the retained HTTP 200 body contains `round` and `signature`, but no `randomness`. The exact first-attempt status/body were not retained. The successful payload shape is consistent with the documented v2 response; the earlier stop remains procedurally correct because the then-locked preregistration required a wire `randomness` field and did not authorize local derivation.

## 2. Pinned Quicknet identity and random-source lock

The fixed chain is drand Quicknet:

- Beacon ID: `quicknet`
- Chain hash: `52db9ba70e0cc0f6eaf7803dd07447a1f5477735fd3f661792ba94600c84e971`
- Public key: `83cf0f2896adee7eb8b5f01fcad3912212c437e0073e911fb90022d3e760183c8c4b450b6a0a6c3ac6a5776a2d1064510d1fec758c921cc22b0e17e63aaf4bcb5ed66304de9cf809bd274ca73bab4af5a6e9c76a4bc09e76eae8991ef5ece45a`
- Scheme: `bls-unchained-g1-rfc9380`
- Genesis time: `1692803367`; period: `3` seconds

A new draw requires a separately authorized and preregistered attempt. Before requesting any round, preserve the exact preregistration bytes, SHA-256, UTC lock timestamp, endpoint paths, and an independently calculated target round. The target is the first Quicknet round whose scheduled time `genesis_time + (round - 1) * period` is at least 60 seconds after the lock time. Request only that round. Polling that same round until publication is permitted; changing rounds, relays, chains, or entropy sources is not. If the response is rejected or the random value falls in the rejection region below, stop the attempt; do not reroll.

## 3. Fixed validation order and rejection labels

Validation is sequential. Record the first failed stage and its reason; later checks must not conceal an earlier failure.

1. **`HTTP_AND_JSON`** — require a successful HTTP status and a syntactically valid JSON response for each requested endpoint.
2. **`CHAIN_IDENTITY`** — fetch chain metadata and require exact equality of beacon ID, chain hash, public key, scheme, genesis time, and period to the pinned values above. Any mismatch rejects before beacon processing.
3. **`ROUND_IDENTITY`** — require the response round to equal the preregistered target round.
4. **`SIGNATURE_HEX`** — require a nonempty, even-length hexadecimal signature string and decode it to bytes.
5. **`SIGNATURE_FORMAT`** — require the decoded signature to have the encoding and length required by the pinned scheme. For Quicknet G1 signatures, require a valid compressed G1 point of 48 bytes; malformed point encodings reject here.
6. **`BLS_VERIFICATION`** — verify the signature against the pinned public key, scheme, and correct round message using a pinned, independently identified implementation. Do not treat an adapter's normalized data as a native v2 client integration.
7. **`RANDOMNESS_CONSISTENCY`** — derive `seed = SHA-256(decoded_signature_bytes)`. If a response supplies `randomness`, require exactly 64 hexadecimal characters and byte equality with the derived seed. If the v2 response omits this optional wire field, use the locally derived seed; omission alone is not a failure. Never accept a supplied mismatch.
8. **`RELAY_AGREEMENT`** — after both relay results independently pass stages 1–7, require identical round, signature bytes, and derived seed. Any difference aborts the attempt.

Retain raw request URLs, HTTP statuses, response bodies, chain metadata, stage-by-stage outcomes, and verifier/package identities. Where an endpoint omits a field by design, retain that absence exactly and record the locally derived value separately.

## 4. Selection mapping and unbiased rejection boundary

The eligible universe consists of all 28 unordered mechanism pairs from `M01` through `M08`, each pair listed once in numeric lexicographic combination order: `(M01,M02)`, `(M01,M03)`, …, `(M07,M08)`. The canonical bytes are each `Mxx/Myy` line followed by LF, with a final LF; expected byte length 224 and SHA-256 `d5e54cd8a071fde1fd06a897b611fb9d39bfa28f5aeecb06e46537a2f93149bd`.

After both relay results pass and agree:

1. Parse the 64-hex-character derived seed as one unsigned 256-bit big-endian integer `R`.
2. For `n = 378 = choose(28, 2)`, accept only `R <= 2^256 - 17`, whose 64-hex maximum is `ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffef`. The first rejected value is `2^256 - 16`, `fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff0`. If `R` is at or above the first rejected value, stop with no selection; no second round, reroll, or alternate source is allowed by this attempt.
3. Set `rank = R mod 378`.
4. Enumerate all 378 two-element subsets of the ordered 28-pair universe in lexicographic combination order. Select the subset at zero-based index `rank`; order the two pair labels by the original universe order and label them `REPEAT-1` and `REPEAT-2`.

The full seed, threshold decision, integer conversion convention, rank, ordered universe hash, selected subset, and an independent recomputation must be retained. Do not calculate or reveal pair identities before the protocol is approved and a new draw is authorized.

## 5. Required negative tests

Each test record must name its fixture, expected stage, actual first-failure stage, and pass/fail result. Tests may use fixed historical data and fault-injected fixtures; they must not request a new beacon round.

| Fixture | Required rejection stage |
|---|---|
| HTTP non-2xx or malformed JSON | `HTTP_AND_JSON` |
| Wrong chain hash | `CHAIN_IDENTITY` |
| Wrong public key | `CHAIN_IDENTITY` |
| Wrong response round | `ROUND_IDENTITY` |
| Malformed hexadecimal signature | `SIGNATURE_HEX` |
| Decodable signature of invalid scheme length/encoding | `SIGNATURE_FORMAT` |
| Tampered but correctly encoded signature with its derived randomness recomputed | `BLS_VERIFICATION` |
| Valid signature with deliberately incorrect supplied v1 randomness | `RANDOMNESS_CONSISTENCY` |
| Seed equal to or above the first rejected boundary | Stop before pair mapping; no selection |

A BLS negative fixture must pass all earlier stages, and its randomness must be recomputed from the tampered signature so it cannot fail merely at the consistency check.

## 6. Cross-relay disagreement tests

Both tests are mandatory and distinct.

**D1 — full workflow fault injection:** relay A supplies the valid fixed historical beacon. Relay B supplies a different correctly formatted signature for the same round and pinned chain, with randomness recomputed from that signature. Verify relay B independently; an invalid alternative signature must fail at `BLS_VERIFICATION` before agreement. The workflow must abort. Do not claim that `RELAY_AGREEMENT` was exercised by D1 if BLS verification failed first.

**D2 — comparator unit test:** inject two explicitly fault-injected validation-result objects with the same round but differing signature bytes and derived seeds. The comparator must reject at `RELAY_AGREEMENT`. Clearly label these objects as injected comparator inputs, not as two cryptographically verified valid signatures.

## 7. Historical v1/v2 client verification and package evidence

Use fixed historical round 1 only; this does not authorize or use a draw round. Required client-level test:

- Run the exact pinned `drand-client@1.4.2` native v1 client against Cloudflare's v1 endpoint.
- Run an exact pinned, v2-capable client against drand.sh's v2 endpoint, and have that client verify the beacon. Capture both raw responses and compare round, decoded signature bytes, and locally derived SHA-256 seed.
- Retain the npm tarball, registry integrity metadata, lockfile, installed exports, complete dependency versions, client-specific raw requests/responses, and verification script SHA-256.

The local bounded check verified Cloudflare v1 with native `drand-client@1.4.2`. The package exposes no native v2 client. The drand.sh v2 response was normalized by a clearly labeled test adapter and then verified by the package; this verifies the signature-validation path, but **does not satisfy the required native v2-client integration test**. That item remains open. Do not claim full section 7 completion until an exact pinned v2-capable client is selected and independently reviewed, or an authorized alternative is recorded.

## 8. Investigation of stopped round 34323983

The retained attempt record identifies the successful request as `https://api.drand.sh/v2/beacons/quicknet/rounds/34323983`, so the API version is v2. Its successful HTTP status was 200; its exact retained body is:

```json
{"round":34323983,"signature":"8aa9ab6fd871e73ed6c414cb03936e92b89d95af666c89a30e0ccf94dc00531659e4cd748a0cdc51df27784475479e84"}
```

The response contains no `randomness` field. The first request to the same fixed URL returned service text `Requested future beacon`; the exact first-response status and body were not retained and must not be reconstructed. The then-locked preregistration required a 64-hex `randomness` response field and defined no signature-based derivation. Therefore the attempt stopped before any rank or pair calculation. The stop is valid under that protocol even though the explanation that the API response itself was malformed is withdrawn.

Do not retrieve, reuse, map, or select from round 34323983. Do not present the original attempt as a successful selection attempt. Record only the retained evidence and its limits.

## 9. Evidence, approval, and authorization boundary

Before a new round is queried, Claude must review this exact protocol and the retained evidence, including the unresolved native-v2-client item. Claude must issue an explicit PASS on the final protocol. The owner must then authorize a new preregistered attempt. A draft, passing fixture tests, successful historical check, or owner interpretation alone is not a draw authorization.

All protocol versions, hashes, timestamps, package/source snapshots, raw network records, tests, and outputs must be retained. No pair selection, replacement allocation, parent-source construction, solver execution, candidate adoption, Rev11 amendment, or publication is authorized by this draft. If any preregistered check or allocation feasibility condition fails, stop and preserve the failure without rerolling or changing the selected output.
