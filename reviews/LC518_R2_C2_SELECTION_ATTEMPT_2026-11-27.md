# LC518 R2 C2 Repeat-Pair Selection Attempt — Stopped

**Status:** NO PAIRS SELECTED; no replacement candidate archive generated.  
**Date:** 2026-11-27  
**Pre-draw protocol:** `reviews/LC518_R2_C2_SELECTION_PREREGISTRATION_2026-11-27.md`  
**Pre-draw protocol SHA-256:** `CE5AF1A4EBF76783D742D6CAC297613C1FBDF6A2A052251CB5C075B724CC3128`  
**Pre-draw protocol size:** 7,483 bytes  
**Lock time (UTC):** `2026-11-27T10:27:30.7954535Z`  
**R2 input ZIP SHA-256:** `c0f3d4184397238d295da790abe7bfc1ba1a49828a8accea21f1a56e03521da7`

## Fixed target

The preregistered source was drand Quicknet, chain hash `52db9ba70e0cc0f6eaf7803dd07447a1f5477735fd3f661792ba94600c84e971`, period 3 seconds, genesis time `1692803367`. Applying the preregistered 60-second minimum after the lock time gave target round `34323983`, scheduled for `2026-11-27T10:28:33Z`. The lock-plus-60-second time was `2026-11-27T10:28:30.795Z`.

The chain metadata endpoint returned metadata matching the preregistered values, including beacon ID `quicknet`, the chain hash, period, genesis time, public key, and scheme `bls-unchained-g1-rfc9380`.

## Observed response and stop reason

The first request to the fixed round endpoint returned the service error `Requested future beacon`. After waiting eight seconds, a request to the **same** endpoint succeeded with HTTP 200:

- URL: `https://api.drand.sh/v2/beacons/quicknet/rounds/34323983`
- Raw response: `{"round":34323983,"signature":"8aa9ab6fd871e73ed6c414cb03936e92b89d95af666c89a30e0ccf94dc00531659e4cd748a0cdc51df27784475479e84"}`

The response contains `round` and `signature`, but no `randomness` field. The pre-draw protocol requires a 64-hex-character `randomness` field and defines the mapping from that field. Because that required input is absent, its acceptance condition is not met. No value was derived from the signature, no modulo/rank calculation was performed, no selected pair identities are recorded, and no alternative round or source was requested.

This is a protocol-format error in the pre-draw record: the endpoint's observed payload shape does not match the field the record required. The record will not be edited retroactively to authorize a different derivation. A future selection would require a separately authorized and pre-registered method before obtaining any new random output; this attempt does not authorize one.

## Scope and repository effects

No R2 archive contents were edited. No allocation row, compatibility record, C6 floor, A7 output, or candidate manifest was changed. No package validator, A7 screen, solver construction, or solver execution was run. No replacement candidate archive was produced. The R2 archive remains a candidate reviewed PASS WITH CONDITIONS, not adopted.
