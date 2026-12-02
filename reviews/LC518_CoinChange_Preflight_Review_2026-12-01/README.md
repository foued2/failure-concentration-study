# LC518 Coin Change II runner preflight — review only

**Status: fixture-only; candidate collection and candidate execution remain blocked.** This scratch package is separate from the existing dirty worktree. The only model request so far was a metadata GET; this revision makes no API requests, calls no `generateContent`, generates no candidates, executes no model-generated code, constructs no `Y` matrix, and performs no scientific analysis.

## Contents

- `coinchange_runner.py` — pinned D64/H80 archive validator, reference-answer consistency check, and record-level scoring functions.
- `source_identity.py` — preserves one raw-response file per attempt and groups only identical Python AST dumps with source locations omitted; it performs no semantic equivalence normalization.
- `dummy_api_probe.py` — exactly-one-request API readiness preflight using the frozen generation configuration and the fixed dummy `add(a,b)` prompt; it consumes zero LC518 attempts and has not yet been executed.
- `stage1_collect.py` — 30-request natural-solver generation-only runner; it preserves attempts and cannot execute candidate source.
- `stage1_stop_gate_fixtures.py`, `stage1_timeout_fixtures.py` — mocked collector/ledger regression fixtures with network guards; execution against this revised source is pending.
- `sandbox_fixture.py`, `guest_harness.ps1`, `guest_worker.py` — a candidate-free trusted Job Object/resource-control fixture plus a static read-only candidate-config check. The trusted-control fixture alone uses a temporary writable report mapping; no candidate source is mounted or invoked in that run.
- `host_output_attack_fixture.py` — bounded hostile output-share test fixture for a future candidate-isolation run. It is not executed because the current Sandbox transport cannot return results safely.
- `generation_response_audit.py` — raw-response preservation, served-version pinning, and fail-closed stop on HTTP/transport errors; exercised only with synthetic response fixtures.
- `execution_status.py`, `execution-status-policy.json` — proposed raw-execution mapping and synthetic fixtures. This is not an adopted Rev11/B1 amendment.
- `inspect_archive.py` — read-only structural-shape helper used during initial bank inspection.
- `candidate_prompt.txt`, `generation-regime-proposal.json` — exact proposed prompt/configuration, retained for review; neither was submitted to Gemini.
- `gemini-readiness-results.json` — historical metadata-only response; it does not validate the current `generateContent` request or explicit MINIMAL configuration; no API key or candidate output is present.
- `bank-preflight-results.json` — aggregate archive/oracle validation and scoring/source-identity fixture results.
- `sandbox-fixture-results.json` — last recorded Sandbox result, from the earlier fixture that failed the strict 128 MiB peak check and used a writable host output map. It is historical and is not evidence that the revised design passed.
- `sandbox-trusted-control-results.json` — earlier full trusted-control completion-port attempt; the guest report was not produced, so it contains no measurements from that attempt.
- `sandbox-memory-only-results.json` — latest single memory-only Sandbox attempt; it timed out without a guest report and is explicitly `NOT VERIFIED`.
- `candidate-config-preflight-results.json` — static WSB configuration check; candidate-facing folders are read-only and no output share is present.
- `generation-response-fixture-results.json` — synthetic model-version ledger test summary; it contains no real generation response.
- `output-transport-status.json` — explicit candidate-output capture blocker and the boundary of the trusted-only report share.
- `SHA256SUMS.txt` — SHA-256 identities for the listed review artifacts and current Stage 1 source files, excluding the manifest itself.
- `verify_bundle.py` — read-only SHA-256 manifest and JSON syntax verifier. It checks every manifest entry, compares hex digests case-insensitively, validates all top-level JSON files, and reports CRLF-to-LF-only matches as line-ending failures rather than accepting them. The ZIP is a historical convenience snapshot, is not included in `SHA256SUMS.txt`, is not guaranteed to match this branch head, and is not the authoritative review target; use the individual files at the selected commit.

## Fixture checks

Run the bank and scoring preflight with:

```powershell
py -3.14 sandbox-validation\coinchange-runner-scratch\coinchange_runner.py
```

The verified archive is 75,523 bytes, SHA-256 `6e6d60c1cb703ed80c1d4fc8191ad764a81b3c06517caeff9db15bf52db2bbe2`. ZIP CRC and all four member hashes passed. The preflight confirmed 64 diagnostic records, eight in each `D1`–`D8` stratum, 60 diagnostic canonicals, 80 raw held-out presentations, 78 held-out canonicals, and zero cross-bank canonical overlap. The 60 + 78 stored oracle rows matched the runner's local DP reference.

Seven scoring fixture checks, three source-identity checks, four raw-status checks, and four synthetic generation-response checks passed. They cover `f`/`u` arithmetic, unresolved exclusion from `C_D`, zero-failure labeling, H80 raw-presentation scoring, AST identity, infrastructure-vs-candidate status handling, raw stream-presence checks, `modelVersion` recording/drift stop, and byte preservation. These use synthetic statuses/responses and hand-written fixtures; **they are not model-generated solver results**. H80 is labelled raw-presentation exploratory scoring only; no H6 outcome aggregation or B1 outcome matrix is constructed.

The non-launching candidate-configuration preflight checks that networking is disabled, the placeholder D64/H80/runner/runtime mappings are read-only, and no host output directory is mapped. It does not mount actual bank data:

```powershell
py -3.14 sandbox-validation\coinchange-runner-scratch\sandbox_fixture.py
```

Run the resource-control fixture only with:

```powershell
py -3.14 sandbox-validation\coinchange-runner-scratch\sandbox_fixture.py --trusted-controls-only
```

That run contains no candidate `.py` file and does not invoke candidate mode. Its writable report share is limited to this trusted control fixture and must not be reused for untrusted candidates. The preserved completed run reports a 128 MiB job-wide commit limit and a `PeakJobMemoryUsed` value of `137,093,120` bytes (2,875,392 bytes above the configured limit); it also caught `MemoryError` after 112 MiB of fixture allocations. The original strict peak comparison failed. Microsoft’s documentation does not specify whether a rejected commit attempt can affect the peak counter, so the counter alone does not establish that the commit succeeded. A completion-port listener was added to capture `JOB_OBJECT_MSG_JOB_MEMORY_LIMIT`; both the subsequent full-control launch and the later memory-only launch timed out without guest reports. The latter is preserved in `sandbox-memory-only-results.json`, with its temporary run directory recorded. Consequently, the completion-port path and hard-limit enforcement remain **unverified**; do not increase the cap or claim a pass. The prior completed run also reported wall-time/child and CPU-time termination, but it predates the new completion-port code.

## Blocking items and limitations

1. **Generation controls:** the current runner and dummy probe explicitly send `thinkingConfig.thinkingLevel=MINIMAL`; temperature, top-p and top-k are omitted. The older metadata-only readiness record did not exercise `generateContent` and is now labelled as historical. The current exact configuration has not yet been exercised by a generation request. The one-shot dummy preflight is included within the owner's 2026-11-30 exploratory Stage 1 generation authorization: it sends only the fixed dummy `add(a,b)` prompt with the exact model/config, no candidate content, one request and zero retries, and consumes zero LC518 attempts. Its raw request/response and returned status/model metadata are preserved. A failed probe is recorded not-ready, is not retried or replaced, and does not authorize the 30-call collection. The synthetic ledger stops on any HTTP/transport error, missing modelVersion, or version drift. It requires at least two complete, version-consistent responses with exactly one nonempty non-thought text part before AST diversity is evaluated. The exactly-one-visible-text-part rule is intentional and conservative: a STOP response with multiple non-thought text parts is invalid and excluded from the valid-response count and AST screen. The runner sleeps at least two seconds after each response before starting the next request (so start-to-start spacing includes response duration plus at least two seconds); there are no retries or replacements. The first LC518 request may only be restarted as a new, preserved run when it is the sole attempted request, its ledgered `raw_response_bytes` equals zero, and `candidate_text_nonempty` is false. Any nonempty response body, including an HTTP error body such as a 429/400 body, disqualifies restart. A run with an unrecorded/unknown first response is not restart-eligible. Exit code 0 means the minimum screen cleared; 2 means the run stopped/aborted; 3 means 30 attempts completed but response adequacy or AST diversity did not clear.
2. **Candidate output transport BLOCKER:** Microsoft documents that Windows Sandbox has no process-I/O channel. A writable host mapping is not acceptable for a guest running untrusted candidate code. Candidate-mode WSB config therefore maps only read-only inputs/runtime/runner/D64/H80 and no output folder, but trusted supervisor-only capture is not implemented. The hostile output-share fixture is prepared but not run; this requirement is NOT PASSED.
3. **Memory/resource evidence:** the one preserved completed run has `PeakJobMemoryUsed` above `JobMemoryLimit`; its `MemoryError` is consistent with enforcement, but no completion-port event was captured. The full-control and memory-only attempts with completion-port reporting both timed out without guest reports. The memory-enforcement result therefore remains **NOT VERIFIED**; resource isolation remains BLOCKED.
4. **Status mapping:** `execution_status.py` tests correct/wrong answers, invalid types, candidate exception/crash, timeout, memory/output limits, infrastructure failures, and unresolved outcomes. Its policy is explicitly proposed only; timeout and memory-limit `FAIL` mappings require acceptance in the applicable measurement/execution protocol. Infrastructure/Sandbox/harness failures never become diagnostic failures.
5. **Review gate:** Claude's review of `ccb8a887` returned NOT PASS. Claude's subsequent review of `8a511d5` found no remaining source-level blockers and approved this final fixture/verifier patch with the additions documented in the review thread. Final Stage 1 collection review remains pending re-review of the resulting commit and an auditable zero-network proof. Candidate collection and execution remain blocked. The exact dummy generation probe is NOT RUN; it is included as the single preflight within the 2026-11-30 Stage 1 authorization and may run only after Claude's review of this exact amendment. The 30-call collection remains blocked pending the recorded probe result, Claude review, and GPT adjudication.
6. **Scope:** this is not a full 30-response collector or a complete D64/H80 candidate evaluator. Source identity remains AST-only and has no actual response artifacts to audit.

## Scope boundary

The trusted resource-control Sandbox run does not mount D64/H80 or oracle data and runs no solver/candidate source. The separate candidate-configuration preflight maps D64, H80, runner, input and runtime folders read-only, with networking disabled and no output mapping; it is static validation, not an actual candidate run. The output attack fixture's directory-discovery, overwrite, rename and delete operations are present in its source but were not executed. The archive preflight read public bank/oracle artifacts on the host but did not pass them to a model or candidate. No model-generated candidate was generated, selected, executed, or scored. No H80 candidate-outcome analysis, fitting, or publication occurred.

**Evidence boundary:** `sandbox-fixture-results.json` preserves the earlier captured run, including its memory failure and writable-output mapping; it is not overwritten or relabeled as the revised run. The metadata GET succeeded, but its numeric status was not captured and it contains no generation `modelVersion`. No generation request was made.

## Stage 2 prerequisite

Before any Stage 2 work, preregister a separate exploratory, source-only structural review of the generated natural solver bodies. The review may classify loop-nesting patterns such as amount-outer versus coins-inner, but must not execute candidates, assign correctness labels, or be treated as a confirmatory outcome. Its criteria and exploratory status must be fixed before Stage 2 begins.
