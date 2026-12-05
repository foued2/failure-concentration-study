# C2 selection-integrity hardening — 2026-12-05

This package separates three scopes:

1. `C2_SELECTION_INTEGRITY_HARDENED_VERIFIER.mjs` checks the deterministic selection layer only. It asserts all four 64-hex digest constants exactly, enforces the canonical 28-pair / 224-byte universe SHA-256, and never queries a beacon.
2. `C2_SELECTION_INTEGRITY_MAIN_HARNESS.mjs` invokes the verifier's actual `main()` entry. It tests baseline conformance, forged interior-byte rejection while preserving prefix/suffix/modulo index, and reversed-universe rejection.
3. `REPRODUCE_RETAINED_V05_MAIN_ORACLE.mjs` replays the retained v0.5 main() using captured npm + historical round-1 responses and one test-only injected digest. It is intended to demonstrate the original main() accepting the forged vector. It requires the retained v0.5 package dependencies installed. It does not make external network requests.

## Commands

From repository root:

```bash
node reviews/c2-repair-review-2026-11-28/C2_SELECTION_INTEGRITY_HARDENED_VERIFIER.mjs
node reviews/c2-repair-review-2026-11-28/C2_SELECTION_INTEGRITY_MAIN_HARNESS.mjs
node reviews/c2-repair-review-2026-11-28/REPRODUCE_RETAINED_V05_MAIN_ORACLE.mjs
```

## Current evidence status

- **VERIFIED:** the hardened selection-integrity verifier's `main()` completed its local Node self-test.
- **VERIFIED:** the dedicated main harness passed 3/3 locally; output is committed as `C2_SELECTION_INTEGRITY_MAIN_HARNESS_OUTPUT.json`.
- **NOT YET VERIFIED:** the retained v0.5 main() reproducer has only been syntax-checked; no runtime output is included yet. Do not claim that the original main() forgery has been end-to-end reproduced until this script is run and its exit code/stdout are captured.
- The retained v0.5 verifier's 53-check count is not evidence of full 64-hex digest equality or canonical pair-universe order. The new selection-integrity verifier supplements the retained historical drand/BLS validator; it does not replace beacon signature verification.

## Attribution

The 2026-12-04 GLM parent report and correction addendum remain GLM-attributed work products. Claude has not adopted their findings. The paired source bytes and manifests are on the GLM evidence branch cited in Revision 9.
