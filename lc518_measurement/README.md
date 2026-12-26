# LC518 deterministic measurement and support validators

This package implements deterministic, outcome-blind components only. It does not execute candidate solver code, create solver populations, collect real outcomes, run model fits, execute permutations, calibrate tests, or draw scientific inferences.

## Components

- `lc518_measurement.concentration`: exact Berger–Parker `C_D = max(f_j)/sum(f_j)` for eight D1–D8 definite-failure counts, plus sharp rational lower/upper bounds when each unresolved record may ultimately be either a failure or a non-failure. The envelope returns explicit eight-stratum witnesses. For `K=sum(f)`, `F=max(f)`, and unresolved counts `u`, the lower bound checks each attainable final maximum `m` and uses `m / (K + sum_j min(u_j, m-f_j))`; the upper bound checks the observed allocation `F/K` (when `K>0`) and each one-stratum endpoint `max(F, f_j+u_j)/(K+u_j)`. A zero denominator yields `None`, not an artificial concentration. When `K=0` but unresolved records exist, the all-nonfailure resolution is also possible; the returned envelope therefore marks `zero_failure_possible=true`, while its numeric bounds apply only to allocations with at least one definite failure.
- `lc518_measurement.support`: outcome-blind B1 full-population cell support and LOPO fold-cell estimability. Full-population support is `k_fail >= 2`, at least three distinct parents, and at least two distinct observed `C_D` values within `(q, Z, k_fail, k_unresolved)`. Per-fold training support is at least two parents, at least two distinct `C_D` values, and `W_C > 0`. The audit key contains only the selection decisions required by B1 v1.7; numeric diagnostics such as the magnitude of `W_C` are excluded. Input rows reject unrecognized fields, including outcome/Y fields.
- `lc518_measurement.outcomes`: validates already-adjudicated status records and the complete fixed-78 source join. PASS requires an exact built-in integer result equal to the supplied verified-oracle value, a matching receipt/envelope, protected-boundary/stream/handle evidence, an independently resolved resource-profile ID/digest, per-limit evidence covering the complete execution interval, all six separately represented Stage 2 v3 §8.C memory-closeout components, and a terminal closeout bound to the same child/Job Object/attempt/boundary/interval. Every adopted profile must include a positive integer `M_NOTICE` threshold in bytes and matching `M_NOTICE` evidence. The recorded peak must be strictly below that threshold and equal the `M_NOTICE` reading; current memory cannot exceed peak, memory units must be bytes, and negative resource measurements are rejected. The adopted production-profile registry is intentionally empty because Stage 2 v3 §5 has no adopted numeric production limits; therefore this branch cannot accept a production PASS. A private helper can exercise explicitly `SYNTHETIC_TEST_ONLY` profiles in tests, but the public validator does not accept them. Result-based FAILs must carry result receipts with the correct mismatch/type semantics; resource FAILs must name the frozen limit corresponding to their cause code; special MemoryError and candidate exception/crash cases require boundary-scoped structural evidence. It checks the narrow UNRESOLVED rule, SHA-256 attempt-ledger references, attempt-budget accounting, oracle positions, raw H001-H080 positions, canonical payload hashes, and common-set completeness. This PR branch does not yet repair the separate manifest-to-Y oracle binding; the stacked child PR #46 contains that repair. It is not an execution supervisor or evidence authenticator. Structural hashes/flags do not authenticate signatures, trust roots, telemetry, retry histories, process identity, or causal attribution.

## Deliberate H6 stop

The live B1 canonical manifest contains 78 identities, including two two-presentation H6 pairs (`H057/H058` and `H059/H060`); the sorted-ID SHA-256 is pinned to `01bb0e4c8edb2c4a0678d1b6c65c4295bdaf59c9baf2436d793f25c740c3cccd`. The current H6 canonical-outcome decision file is marked `DRAFT FOR CLAUDE REVIEW — NOT ADOPTED`. Consequently `validate_y_coverage` always returns `H6_POLICY_NOT_ADOPTED` for the live 78-ID manifest and does not create a Y matrix. The function also refuses missing, duplicated, extra, unresolved, or not-observed identities. No H6 aggregator is embedded or inferred from the draft policy.

## Pinned source-archive verifier

`lc518_measurement.verify_source_archive` reads the historical source ZIP's JSON bank/oracle members only. It verifies the pinned artifact ID, workflow run, archive digest/size, six member digests, all 144 raw-record hashes, recomputed canonical IDs, held-out/diagnostic strata and duplicate-pair structure, rejection-sidecar schemas/reason strata/contiguous attempts, all 138 stored oracle answers against independent 1D and 2D Coin Change II dynamic programs, exact first-occurrence oracle joins, and the zero-overlap claim between the two canonical banks. It then cross-checks every one of the B1 manifest's 78 canonical rows against its raw held-out record(s), raw positions, raw-record hashes, payload hash, pair roles, and oracle position/value. The verifier does not import or execute the archive's generator/launcher code.

Run it with the pinned artifact ZIP:

```bash
python -m lc518_measurement.verify_source_archive /path/to/LC518_B1_source_archive.zip --manifest reviews/analytical-validity-2026-11-18/B1_78_CANONICAL_ID_MANIFEST_2026-11-21_v3.json
```

The source-audit CI job downloads GitHub Actions artifact `13210063805` from run `41591572358`, checks its SHA-256 and recomputes these relationships on every relevant PR/push. The machine-readable result from CI run `51796300405` is preserved at `reviews/LC518_SOURCE_ARCHIVE_AUDIT_2026-12-25.json`. It reports 80 raw / 78 canonical / 78 oracle rows for H, 64 raw / 60 canonical / 60 oracle rows for D, independent DP agreement on all 138 oracle rows, and zero canonical overlap.

This audit verifies source-bank and oracle integrity only. It does not establish population representativeness, measurement validity for every future study, solver correctness, or predictive value of concentration. The H6 primary outcome choice and D6 measurement treatment remain separate unresolved decisions; no canonical outcome or Y vector is created by this archive audit.

## Source and scope pins

- B1 v1.7 symbolic plan: `lc518-150/review-v1.2/b1-m1-joint-incidence-feasibility/B1_ANALYSIS_PLAN_2026-11-14_v1.7.md`, Git blob `8c666e501a31726c728447d155045c0b20adc178`, SHA-256 `797BD9F72CF94FDC0EFF4A03B1544823D4042F8E530B27F4FB70CBD7F2BACA7C`. The separate exact-hash record accepts it as a symbolic plan only, not an execution GO; that record also leaves its joint-consent provenance caveat open.
- Exact-hash v1.7 acceptance record: `lc518-150/review-v1.2/b1-m1-joint-incidence-feasibility/GPT_ACCEPTANCE_RECORD_B1_ANALYSIS_PLAN_V1.7_2026-11-14.md` (historical branch artifact; the immutable acceptance copy is retained on the original review branch).
- Y-policy v2: `reviews/analytical-validity-2026-11-18/LC518_B1_78_RECORD_Y_POLICY_V2_DRAFT_2026-12-05.md`, blob `246757077b06f3136a0689019951813c09f91640`, adopted as a contingent policy only.
- Stage 2 v3: `reviews/LC518_CoinChange_Preflight_Review_2026-12-01/STAGE2_EXECUTION_AND_STATUS_POLICY_V3_DRAFT_2026-12-05.md`, blob `cc364263cfa1702d88d5d22d325fe3961c3b786a`, adopted as a contingent policy only.
- H6 canonical decision: `reviews/analytical-validity-2026-11-18/LC518_B1_H6_CANONICAL_OUTCOME_DECISION_2026-12-05.md`, blob `f72e440289796a5c928afa8fe18fcd0d2cd7feaa`, DRAFT / NOT ADOPTED.
- 78-ID manifest: `reviews/analytical-validity-2026-11-18/B1_78_CANONICAL_ID_MANIFEST_2026-11-21_v3.json`, blob `4d2dfe3cf103f210c63b1e9476edf9b9fecfd131`.

The 24 December 2026 scientific/project stop remains in force. This branch carries a proposed validator-only amendment in `reviews/LC518_STOPPED_2026-12-24.md`; it is not effective on `master` unless merged after review. No empirical work is reopened. Memory enforcement remains NOT VERIFIED; safe candidate output capture remains BLOCKED; the timeout/memory outcome policy is adopted as a contingent, unimplemented policy.

## Test

From the repository root:

```bash
python -m unittest discover -s tests -p 'test_lc518_measurement.py' -v
```

The tests use synthetic inputs and a bounded exhaustive oracle for unresolved-allocation examples, including all 2,025 feasible two-active-stratum failure/unresolved vectors at the full eight-record-per-stratum capacity, 48 seeded eight-stratum cases checked against every feasible unresolved allocation, and the full eight-stratum `{0,1}` allocation cube (256 allocations for that fixture). Regression coverage now requires `M_NOTICE` in bytes, strict peak-below-limit behavior, equality between the limit reading and recorded peak, current memory no greater than peak, nonnegative resource values, and rejection of negative wall time and non-byte memory units. A CI run also validates the live 78-ID manifest and tests the production-PASS fail-closed rule and synthetic-only profile helper. The current code passed 36 deterministic tests in run [51908904981](https://github.com/foued2/failure-concentration-study/actions/runs/51908904981), plus the pinned source-archive audit. This PR repairs PASS evidence only; the separate oracle/Y defect is addressed by stacked PR #46. It never executes candidate solvers, performs Y coding, or draws scientific conclusions.
