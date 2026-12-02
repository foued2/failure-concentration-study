# LC518 Coin Change II runner preflight — review only

**Status: Stage 1 source/fixture review plus dummy API preflight PASS. The frozen 30-request Stage 1 natural-solver generation collection is released under the existing 2026-11-30 owner authorization but has not yet been run. Candidate execution remains blocked.** This review package is separate from the existing dirty worktree. One dummy `generateContent` readiness request was made on 2026-12-02; no LC518 solver candidate has yet been generated, selected, executed, or scored, and no `Y` matrix or scientific analysis has been produced.

## Contents

- `coinchange_runner.py` — pinned D64/H80 archive validator, reference-answer consistency check, and record-level scoring functions.
- `source_identity.py` — preserves one raw-response file per attempt and groups only identical Python AST dumps with source locations omitted; it performs no semantic equivalence normalization.
- `dummy_api_probe.py` — exactly-one-request API readiness preflight using the frozen generation configuration and fixed dummy `add(a,b)` prompt; executed once on 2026-12-02. Its four original artifacts are committed under `local-probes/dummy-api-probe-2026-12-02-01/`; the probe consumed zero LC518 attempts and received Claude PASS / GPT concurrence.
- `stage1_collect.py` — 30-request natural-solver generation-only runner; it preserves attempts and cannot execute candidate source.
- `stage1_stop_gate_fixtures.py`, `stage1_timeout_fixtures.py` — mocked collector/ledger regression fixtures with network guards; execution against this revised source is pending.
- `sandbox_fixture.py`, `guest_harness.ps1`, `guest_worker.py` — a candidate-free trusted Job Object/resource-control fixture plus a static read-only candidate-config check. The trusted-control fixture alone uses a temporary writable report mapping; no candidate source is mounted or invoked in that run.
- `host_output_attack_fixture.py` — bounded hostile output-share test fixture for a future candidate-isolation run. It is not executed because the current Sandbox transport cannot return results safely.
- `generation_response_audit.py` — raw-response preservation, served-version pinning, and fail-closed stop on HTTP/transport errors; exercised only with synthetic response fixtures.
- `execution_status.py`, `execution-status-policy.json` — proposed raw-execution mapping and synthetic fixtures. This is not an adopted Rev11/B1 amendment.
- `inspect_archive.py` — read-only structural-shape helper used during initial bank inspection.
- `candidate_prompt.txt`, `generation-regime-proposal.json` — frozen candidate prompt/configuration for the 30-call collector. The dummy readiness request used the separate fixed `add(a,b)` prompt; `candidate_prompt.txt` was not sent in that request.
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
py -3.14 reviews\LC518_CoinChange_Preflight_Review_2026-12-01\coinchange_runner.py
```

The verified archive is 75,523 bytes, SHA-256 `6e6d60c1cb703ed80c1d4fc8191ad764a81b3c06517caeff9db15bf52db2bbe2`. ZIP CRC and all four member hashes passed. The preflight confirmed 64 diagnostic records, eight in each `D1`–`D8` stratum, 60 diagnostic canonicals, 80 raw held-out presentations, 78 held-out canonicals, and zero cross-bank canonical overlap. The 60 + 78 stored oracle rows matched the runner's local DP reference.

Seven scoring fixture checks, three source-identity checks, four raw-status checks, and four synthetic generation-response checks passed. They cover `f`/`u` arithmetic, unresolved exclusion from `C_D`, zero-failure labeling, H80 raw-presentation scoring, AST identity, infrastructure-vs-candidate status handling, raw stream-presence checks, `modelVersion` recording/drift stop, and byte preservation. These use synthetic statuses/responses and hand-written fixtures; **they are not model-generated solver results**. H80 is labelled raw-presentation exploratory scoring only; no H6 outcome aggregation or B1 outcome matrix is constructed.

The non-launching candidate-configuration preflight checks that networking is disabled, the placeholder D64/H80/runner/runtime mappings are read-only, and no host output directory is mapped. It does not mount actual bank data:

```powershell
py -3.14 reviews\LC518_CoinChange_Preflight_Review_2026-12-01\sandbox_fixture.py
```

Run the resource-control fixture only with:

```powershell
py -3.14 reviews\LC518_CoinChange_Preflight_Review_2026-12-01\sandbox_fixture.py --trusted-controls-only
```

That run contains no candidate `.py` file and does not invoke candidate mode. Its writable report share is limited to this trusted control fixture and must not be reused for untrusted candidates. The preserved completed run reports a 128 MiB job-wide commit limit and a `PeakJobMemoryUsed` value of `137,093,120` bytes (2,875,392 bytes above the configured limit); it also caught `MemoryError` after 112 MiB of fixture allocations. The original strict peak comparison failed. Microsoft’s documentation does not specify whether a rejected commit attempt can affect the peak counter, so the counter alone does not establish that the commit succeeded. A completion-port listener was added to capture `JOB_OBJECT_MSG_JOB_MEMORY_LIMIT`; both the subsequent full-control launch and the later memory-only launch timed out without guest reports. The latter is preserved in `sandbox-memory-only-results.json`, with its temporary run directory recorded. Consequently, the completion-port path and hard-limit enforcement remain **unverified**; do not increase the cap or claim a pass. The prior completed run also reported wall-time/child and CPU-time termination, but it predates the new completion-port code.

## Blocking items and limitations

1. **Generation controls and probe result:** the current runner and dummy probe send `thinkingConfig.thinkingLevel=MINIMAL`; temperature, top-p and top-k are omitted. The historical metadata-only readiness record did not exercise `generateContent`. The separate one-shot dummy preflight did exercise the exact current model/configuration on 2026-12-02: HTTP 200; `ready=true`; `finishReason=STOP`; `modelVersion=gemini-3.5-flash-lite`; exactly one request; zero retries; zero LC518 attempts consumed. Its original `request.json`, `response.body.bin`, `parser-audit.json` and `run.json` are committed under `local-probes/dummy-api-probe-2026-12-02-01/`. Request bytes: 219 bytes, SHA-256 `c4ba72a21394b3285896c873d27face6d06a5b1529b7576ca73ccad4aa39a3db`. Raw response bytes: 856 bytes, SHA-256 `69fa28fa1162e233449ed62ea085af3aef0a34ee8095a982342a5f95d4e5e691`. Claude reviewed all four committed artifacts and returned PASS; GPT independently inspected them and concurs. `run.json` does not record the process exit code; a separate `execution-proof.json` and console-output file were not produced. Luna's reported process exit code and local timestamps remain reported evidence. The dummy response is not an LC518 candidate and does not count toward the 30 calls. The recorded release conditions are met; the frozen 30-request Stage 1 generation-only collection is released under the existing 2026-11-30 owner authorization, with no second owner GO required. No candidate execution, Sandbox, bank/protected-data access, fitting, confirmation, or Stage 2 work is authorized. The synthetic ledger stops on any HTTP/transport error, missing `modelVersion`, or version drift. It requires at least two complete, version-consistent responses with exactly one nonempty non-thought text part before AST diversity is evaluated. The exactly-one-visible-text-part rule is intentional and conservative: a STOP response with multiple non-thought text parts is invalid and excluded from the valid-response count and AST screen. The runner sleeps at least two seconds after each response before starting the next request (so start-to-start spacing includes response duration plus at least two seconds); there are no retries or replacements. The first LC518 request may only be restarted as a new, preserved run when it is the sole attempted request, its ledgered `raw_response_bytes` equals zero, and `candidate_text_nonempty` is false. Any nonempty response body, including an HTTP error body such as a 429/400 body, disqualifies restart. A run with an unrecorded/unknown first response is not restart-eligible. Exit code 0 means the minimum screen cleared; 2 means the run stopped/aborted; 3 means 30 attempts completed but response adequacy or AST diversity did not clear.
2. **Candidate output transport BLOCKER:** Microsoft documents that Windows Sandbox has no process-I/O channel. A writable host mapping is not acceptable for a guest running untrusted candidate code. Candidate-mode WSB config therefore maps only read-only inputs/runtime/runner/D64/H80 and no output folder, but trusted supervisor-only capture is not implemented. The hostile output-share fixture is prepared but not run; this requirement is NOT PASSED.
3. **Memory/resource evidence:** the one preserved completed run has `PeakJobMemoryUsed` above `JobMemoryLimit`; its `MemoryError` is consistent with enforcement, but no completion-port event was captured. The full-control and memory-only attempts with completion-port reporting both timed out without guest reports. The memory-enforcement result therefore remains **NOT VERIFIED**; resource isolation remains BLOCKED.
4. **Status mapping:** `execution_status.py` tests correct/wrong answers, invalid types, candidate exception/crash, timeout, memory/output limits, infrastructure failures, and unresolved outcomes. Its policy is explicitly proposed only; timeout and memory-limit `FAIL` mappings require acceptance in the applicable measurement/execution protocol. Infrastructure/Sandbox/harness failures never become diagnostic failures.
5. **Review and release gate:** the dummy readiness probe's four committed artifacts at `cc0c824` were independently reviewed by Claude (PASS) and GPT (PASS / concurrence). The release conditions recorded for Stage 1 are met. The 30-call Stage 1 generation-only collection is released under the existing 2026-11-30 owner authorization. The parser review notes on mixed thought/answer parts and a missing `thoughtsTokenCount` are logged as Stage 2 follow-ups because the implementation handles these cases but the self-tests do not contain dedicated regression fixtures. They are not represented as newly tested. The source-level review's earlier NOT PASS and subsequent approved corrections remain in the PR history.
6. **Scope:** this is not a full 30-response collector or a complete D64/H80 candidate evaluator. Source identity remains AST-only and has no actual response artifacts to audit.

## Scope boundary

The trusted resource-control Sandbox run does not mount D64/H80 or oracle data and runs no solver/candidate source. The separate candidate-configuration preflight maps D64, H80, runner, input and runtime folders read-only, with networking disabled and no output mapping; it is static validation, not an actual candidate run. The output attack fixture's directory-discovery, overwrite, rename and delete operations are present in its source but were not executed. The archive preflight read public bank/oracle artifacts on the host but did not pass them to a model or candidate. No model-generated candidate was generated, selected, executed, or scored. No H80 candidate-outcome analysis, fitting, or publication occurred.

**Evidence boundary:** `sandbox-fixture-results.json` preserves the earlier captured run, including its memory failure and writable-output mapping; it is not overwritten or relabeled as the revised run. The historical metadata GET had no captured numeric status and no generation `modelVersion`; it is not the current readiness evidence. The separate dummy `generateContent` readiness request is documented above. No LC518 solver-candidate generation, candidate execution, or candidate scoring has yet occurred.

## Stage 2 prerequisite

Before any Stage 2 work, preregister a separate exploratory, source-only structural review of the generated natural solver bodies. The review may classify loop-nesting patterns such as amount-outer versus coins-inner, but must not execute candidates, assign correctness labels, or be treated as a confirmatory outcome. Its criteria and exploratory status must be fixed before Stage 2 begins.
