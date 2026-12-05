# C2 selection-integrity main-harness run record

**Run date:** 2026-12-05  
**Runtime:** Node.js v22.16.0  
**Execution mode:** local, offline; no beacon, network, package install, production seed, or production pair selection  
**Command:** `node C2_SELECTION_INTEGRITY_MAIN_HARNESS.mjs`

## Inputs

- `C2_SELECTION_INTEGRITY_HARDENED_VERIFIER.mjs`
- `C2_SELECTION_INTEGRITY_MAIN_HARNESS.mjs`

## Output

- Exit code: **0**
- Syntax check for verifier: **0**
- Syntax check for harness: **0**
- Harness summary: **PASS — 3 checks, 0 failures**
- Captured stdout: `C2_SELECTION_INTEGRITY_MAIN_HARNESS_OUTPUT.json`
- Captured stderr: empty
- Captured stdout SHA-256: `636d085ab9f03956992dec1b885725bb1630ab6f5665b64ba221e4f341e60af6`

The three checks were: (1) baseline acceptance of all four exact 64-hex vectors and the canonical pair universe; (2) rejection by the verifier's `main()` of an interior-byte forged digest preserving prefix, suffix, and modulo index; and (3) rejection by `main()` of a reversed 28-item universe.

This is a run of the **new hardened selection-integrity verifier**. It is not a run of the retained v0.5 verifier's full `main()` and does not establish the retained-main end-to-end reproducer. The separate retained-main reproducer remains NOT EXECUTED because its exact pinned dependencies were not present in this runtime.
