# Stage 1 status addendum — terminal partial-run disposition (2026-12-02)

**Status: ADDITIVE STATUS CORRECTION.** This note supersedes only the stale Stage 1 status and evidence statements identified below. It does not modify the README, `generation-regime-proposal.json`, the checksum manifest, the review bundle, raw responses, attempt records, run manifest, AST summary, execution proof, or frozen collector protocol.

**Base:** `master` at `a1ea722cf21ebd566742068fb16690ac6b55c7e1` (the merged PR #20 commit).

## 1. Statements superseded

This addendum governs the current interpretation of the Stage 1 run where the review-package README and JSON still describe the raw run as not independently inspected:

- `README.md`: the opening Stage 1 status paragraph and the later “Evidence boundary” / “Partial Stage 1 evidence” statements that say the raw responses and their identity have not been independently inspected.
- `generation-regime-proposal.json`: `status`, `partial_run_report.evidence_status`, `partial_run_report.attempt_16_reported`, and the raw-artifact review-status wording.

The JSON's `partial_run_report.normalized_ast_diversity_reported` value (one normalized AST across the fifteen valid completions) is consistent with this addendum. It concerns extracted-source AST identity, not byte identity of the complete raw responses.

Those files retain their original bytes and hashes. This addendum is the later status record; it does not silently rewrite the historical package or its checksum chain.

## 2. Stage 1 disposition (operative on merge)

Stage 1 is **CLOSED as a terminal partial exploratory generation run**. It is not a completed 30-request collection, and its formal screen was not evaluated.

- Thirty requests were planned; seventeen were started.
- Fifteen responses met the frozen valid-completion rule.
- Attempt 16 was rejected as invalid candidate content because it contained two nonempty visible non-thought text parts, whereas the collector requires exactly one. The recorded `candidate_text_nonempty: false` is consistent with that predicate: the collector did not extract one admissible singular candidate-text value. It does not mean that the response contained no visible text, and it is not an algorithm-correctness judgment.
- Attempt 17 ended with HTTP 429 `RESOURCE_EXHAUSTED`; collection stopped.
- There were zero retries and zero replacements. No restart or replacement is permitted for this run.
- The formal state remains `NOT_EVALUATED_COLLECTION_STOPPED`. There was no candidate execution, Sandbox candidate run, correctness scoring, `Y` matrix, fitting, or scientific inference.

**Raw-response identity is distinct from extracted-source identity.** The fifteen raw response files have fifteen distinct SHA-256 hashes; the raw responses were not byte-identical. **All 15 extracted candidate source texts were byte-identical.** The common extracted-source SHA-256 is `aa60245556890df1e96f2b0cdcc4f9c262b44f71a7f8692ccb17cbcf7859eac2`. Their normalized ASTs were also identical under the frozen location-free AST representation (SHA-256 `2ac2798fbcbfb1698f3d12be000a136c7771ca6c6373efada5efb3d31d20b3f9`). This establishes source-text/AST identity for the fifteen valid extracted candidates; it does not establish semantic correctness or test the LC518 hypothesis.

## 3. Independent reproduction boundary

The following checks were independently performed by GPT against the committed review package:

1. **Manifest integrity:** all 90 files covered by the package's SHA-256 manifest matched their recorded digests.
2. **Archive consistency:** all 89 ZIP entries matched their corresponding loose files byte-for-byte; the ZIP CRC check passed.
3. **Bounded pattern scan:** no credential-pattern matches were found in the 90 manifest-covered files under the patterns used for that scan. This is a bounded scan of that set, not a general security audit.
4. **Tracked source identity:** the execution proof records collector commit `9179f7cba961b00b07ed105261f0d8828590150a`. GPT checked the recorded versions of `stage1_collect.py`, `generation_response_audit.py`, and `source_identity.py` against the repository's tracked blobs; those files matched.

The boundary is material:

- GPT did **not** reproduce the separate 94-file local scan described in the execution proof, nor independently inspect its complete local scan transcript/output. The execution-proof claim about 94 scanned files therefore remains **REPORTED**, not independently verified here. The independent 90-file manifest check above must not be described as a 94-file scan.
- The 89-entry ZIP consistency check is an archive-integrity comparison; it is not evidence that the separate 94-file local scan was performed.
- The execution proof records a commit but does not provide a contemporaneous `git status` or runtime per-file hashes. The tracked source files match the recorded commit, but an uncommitted local modification at execution time cannot be ruled out. This is a bounded qualification, not evidence that such a modification existed.
- **Authorization and key-origin boundary:** The 2026-11-30 owner message is available in the governance record only as an attributed summary, not as a verbatim reproduced message; timestamps for the final spot-check and pre-launch notice are unestablished. The execution proof's `api_key_env_present: true` establishes only that the environment variable was present; it does not identify who supplied the key or its origin. This addendum draws no conclusion about either the authorization chain or key provenance.
- GPT did not repeat the provider requests or rerun the collection. The artifact checks do not independently recreate the remote generation event, establish provider/account provenance, or provide candidate execution or correctness evidence.

## 4. Stage 2 remains BLOCKED

No Stage 2 activity is authorized. The blockers remain:

1. **Output transport:** a safe candidate-output capture path has not been demonstrated; a writable host mapping for untrusted candidate execution is not an acceptable substitute.
2. **Memory enforcement:** hard memory-limit enforcement remains unverified.
3. **Execution-status policy:** timeout and memory-limit outcome mapping remains proposed, not adopted.
4. **Collector regressions:** `stage1_stop_gate_fixtures.py` and `stage1_timeout_fixtures.py` remain pending. They are deferred until a collector revision is proposed; this addendum does not authorize their execution against the current collector.

## 5. Effect

This note records the corrected interpretation and evidence boundary only. It does not reopen Stage 1, authorize a new generation run, change the sampling regime, authorize Stage 2, or make a scientific claim. The original partial-run artifacts remain immutable.
