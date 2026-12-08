# LC518 Stage 2 execution and status policy

**Status: DRAFT FOR CLAUDE REVIEW — NOT ADOPTED. NO STAGE 2 EXECUTION IS AUTHORIZED.**

**Draft basis:** master at commit 95d1a7dd13c97045af01dead1bb548e2759f7b29.

**Purpose:** Define a fail-closed per-invocation execution record and propose how candidate-attributable execution events map to PASS, FAIL, or UNRESOLVED. Separate invalid execution infrastructure from candidate outcomes. Resolve the proposed timeout/memory status semantics without pretending that the candidate runner, memory enforcement, or output transport has passed.

This is a protocol proposal, not an amendment to Rev 1.1, Rev 1.4, B1 v1.7, the adopted Measurement/D6 addendum, or the adopted H6 decision record. It does not create a manifest, Y matrix, diagnostic vector, parent roster, variant population, or inferential result. Claude must adopt or revise it before it becomes operative.

## 1. Current evidence and open blockers

The current repository evidence does not support Stage 2 execution:

1. **Memory enforcement remains NOT VERIFIED.** The completed 128 MiB trusted-control fixture reported a peak above its configured limit and a MemoryError, but did not capture the completion-port event. The later completion-port and memory-only attempts timed out without guest reports. The fixture did not run candidate code.
2. **Candidate output transport remains BLOCKED.** Candidate-mode configuration has read-only inputs and no writable host output mapping. The available writable report mapping was used only by a trusted-control fixture containing no candidate code. The supervisor-only host capture path has not been demonstrated, and the hostile output-share fixture has not been executed.
3. **Timeout/memory outcome mapping remains PROPOSED, NOT ADOPTED.** The current execution_status.py and execution-status-policy.json are fixture-only proposals; their timeout and memory FAIL mappings are not an accepted Rev11/B1 amendment.
4. **The integrated candidate runner is not validated.** Earlier standalone Windows Sandbox fixtures demonstrated bounded process-tree termination and an allocation limit in controlled tests. Those tests were not integrated with the LC518 candidate runner and do not prove candidate-mode capture, process containment, or memory attribution.
5. **Stage 1 is closed as a terminal partial generation run.** The 2026-12-02 status addendum says the 30-request collection stopped after 17 attempts; the formal screen was not evaluated. No candidate was executed or scored, no Y matrix was made, and Stage 2 remained blocked.

The exact source records inspected for this draft are listed in §11. These are repository evidence, not new tests performed for this draft.

## 2. Scope and status vocabulary

The unit classified here is one **candidate invocation on one declared input**. The execution record preserves raw events and the proposed classification. It does not aggregate presentations into canonical identities and does not construct the 78-record Y outcome.

Four distinct raw statuses are required:

| Raw status | Meaning | Candidate-failure count? |
|---|---|---|
| PASS | A validly isolated candidate invocation produced a valid result of the required type matching the verified oracle, completed within every frozen resource limit, and has a complete evidence record. | No |
| FAIL | A validly isolated, confirmed candidate invocation violated the frozen per-invocation execution contract through a wrong or invalid result, candidate exception/crash, or a verified candidate-attributable resource/output limit. | Yes, as a failure of the declared execution contract |
| UNRESOLVED | The execution substrate is valid and candidate invocation is confirmed, but the candidate outcome cannot be classified as PASS or a definite FAIL from the preserved evidence. | No automatic failure |
| INFRASTRUCTURE_FAILURE | The input, oracle, isolation, job assignment, supervisor, capture, or evidence transport is invalid or incomplete, so no valid candidate outcome can be assigned. | No; not a candidate outcome |

**INFRASTRUCTURE_FAILURE is not a synonym for UNRESOLVED.** An unresolved candidate result is produced inside a valid execution substrate. An infrastructure failure means the substrate or evidence chain did not establish a valid candidate trial. Neither may be silently recoded as PASS or FAIL.

This document does not decide whether a raw UNRESOLVED or INFRASTRUCTURE_FAILURE maps to any particular Y value for the 78-record analysis. That is the separate 78-record Y policy gate. It also does not decide the binary-versus-three-category Y representation, H6 aggregation, or the row-specific disposition of any of the 78 identities.

A raw FAIL means failure to satisfy this frozen execution contract. In particular, a timeout, memory-budget event, or output-budget event proves failure under the declared bounded-run contract; it does **not**, by itself, prove that the function would return a semantically wrong value if given unlimited time, memory, or output. The cause code must therefore be preserved separately from the common FAIL label. Claude must explicitly accept this operational definition before the FAIL label is used as a correctness outcome.

## 3. Preconditions before candidate code may start

Every invocation must fail closed unless all of the following are established before any candidate-controlled source is loaded, imported, or executed:

1. A unique run ID and invocation ID exist. The record pins the exact candidate source bytes and SHA-256, runner and worker source hashes, runtime/interpreter identity, sandbox configuration hash, input ID and bytes/hash, and the frozen resource profile.
2. The input presented to the candidate is the declared input, mounted or otherwise delivered read-only. The candidate must not receive the oracle answer, oracle file, oracle cache, or any path from which it can retrieve the answer. A trusted scorer verifies the oracle identity and evaluates the captured candidate result outside candidate control.
3. Networking is disabled for the candidate environment. Candidate-facing input, runtime, and runner mappings are read-only. No host evidence directory, writable host mapping, host path, or host supervisor handle is exposed to candidate code.
4. The trusted supervisor creates and configures the candidate Job Object, installs the resource limits and event monitoring, associates the completion port while the job is inactive, and verifies the worker's membership before releasing candidate execution.
5. Candidate source loading is itself inside the measured execution window. Import-time and module-level source execution are candidate execution and must not occur before the Job Object is assigned.
6. The candidate Job Object is created with JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE. Its last owning handle is retained only by the trusted supervisor and is not inherited by or exposed to candidate code; closing that last handle must terminate all remaining candidate processes. Candidate-controlled processes cannot break away from the Job Object or escape the declared resource accounting. The job must not permit JOB_OBJECT_LIMIT_BREAKAWAY_OK or JOB_OBJECT_LIMIT_SILENT_BREAKAWAY_OK. The runner must verify membership and account for all candidate-created processes, not just the initial worker.
7. The trusted supervisor, Job Object event monitor, stdout/stderr drainers, evidence writer, and oracle scorer remain outside the candidate Job Object. They retain the control handles; those handles and host evidence-sink endpoints are not inherited by or exposed to candidate code. The candidate worker and all candidate-controlled descendants are treated as untrusted.
8. The raw stdout/stderr readers, event monitor, and evidence writer are live before candidate execution starts. A capture failure before or during the invocation invalidates the trial; it must not be recast as a candidate failure.
9. The candidate result channel is separate from the trusted supervisor's control/status channel. Candidate-controlled stdout/stderr must never be accepted as proof of worker exit, Job Object membership, oracle identity, timeout, or memory-limit events.

If any precondition fails before candidate source is started, record INFRASTRUCTURE_FAILURE and do not run the candidate. If the precondition cannot be established or verified, candidate execution remains blocked.

### Process-tree containment caveat

Windows Job Objects normally include child processes created through CreateProcess, but Microsoft's Job Objects documentation identifies a caveat for children created through Win32_Process.Create. The implementation must either prevent that process-creation route within the candidate environment or demonstrate that it cannot escape the candidate resource boundary. A test only covering Python subprocess/CreateProcess is insufficient.

The Job Object handle and trusted supervisor control channel must not be inherited by candidate code or exposed through an openable named object. Do not assume that placing the initial worker in a Job Object proves every descendant is contained. If any candidate-controlled process can execute outside the measured Job Object and is not independently bounded and attributed, the run is INFRASTRUCTURE_FAILURE and the runner is not eligible for Stage 2.

## 4. Frozen resource profile

No production candidate resource limits are adopted by this draft. The following values must be set, justified, and frozen in a reviewed execution profile **before the first candidate invocation**:

| Parameter | Required meaning | Current state |
|---|---|---|
| T_wall | Wall-clock limit for one candidate invocation, measured by the trusted supervisor's monotonic clock. | UNSPECIFIED |
| M_notice | Job-wide committed-memory threshold whose guaranteed notification triggers candidate termination and the proposed memory-budget FAIL. | UNSPECIFIED |
| M_hard | Higher Job Object hard cap on total committed memory of the candidate job; must be greater than M_notice and acts as the independent safety ceiling. | UNSPECIFIED |
| B_output | Maximum combined candidate stdout plus stderr bytes per invocation. | UNSPECIFIED |
| M_vm | Windows Sandbox virtual-machine memory ceiling, recorded separately from the candidate Job Object limits. | UNSPECIFIED |

The profile must also pin the Windows build, Python/runtime build and executable, Job Object configuration, completion-port setup, sandbox configuration, runner/worker hashes, output capture transport version, and all relevant command-line arguments. Record any pre-existing parent Job Objects or nested-job membership and verify the effective limits inherited by the candidate job. If the effective job hierarchy or limits cannot be established, the invocation is infrastructure-invalid.

The 128 MiB value used by earlier resource-control fixtures is **not** an adopted LC518 candidate limit. The 2048 MiB Sandbox memory setting in earlier fixtures is also not an adopted production setting. The earlier 1.5-second timeout and 180-second guest-report wait are fixture/watchdog values, not candidate wall-time limits. None may be reused as a production value merely because it appears in an earlier test.

The same frozen profile must apply to every comparable invocation in a run. Values cannot be tuned per candidate, input, observed outcome, or solver family. A profile change requires a new reviewed protocol version before further candidate execution; it cannot be changed mid-run or after outcomes are inspected.

## 5. Wall-time policy

The T_wall clock starts at the trusted supervisor's monotonic timestamp immediately before the candidate worker is released to load candidate source. It therefore includes source loading/import, module-level code, the declared entry-point call, candidate-owned child processes, and production of the terminal candidate result. Sandbox startup, interpreter installation, and pre-invocation job configuration are infrastructure setup and are recorded separately; failure in those steps is not a candidate timeout.

The candidate wall-time interval ends when:

- the candidate worker has produced its terminal result or exception through the declared result channel;
- the initial worker and all candidate-controlled descendants have exited naturally; and
- stdout and stderr have reached EOF and their captured bytes have been finalized.

The trusted supervisor performs the oracle comparison and final manifest write after the candidate wall-time interval. Those trusted post-execution operations are recorded separately and are not charged to T_wall.

If the deadline is reached while the candidate job remains active or the result is incomplete, the supervisor must terminate the entire candidate Job Object and verify that every process in it has exited. A timeout is FAIL only when candidate start, job assignment, timer operation, deadline breach, termination request, and process-tree termination are all independently recorded and valid.

A timeout of Windows Sandbox startup, the host/supervisor's wait for a guest report, the supervisor itself, or the evidence transport is INFRASTRUCTURE_FAILURE—not a candidate timeout. The earlier 180-second wait that expired without a guest report is an infrastructure/control-fixture failure and supplies no candidate timeout observation.

If candidate invocation is confirmed under a valid substrate but the terminal event cannot be attributed to a candidate timeout or a known candidate termination, record UNRESOLVED. If the timer or termination mechanism itself fails, record INFRASTRUCTURE_FAILURE.

## 6. Memory policy

### 6.1 Two distinct Job Object limits are required

The Windows API distinction is material:

- JOB_OBJECT_LIMIT_JOB_MEMORY is the enforceable job-wide committed-memory cap. A commit operation that would exceed that cap fails.
- The JOB_OBJECT_MSG_JOB_MEMORY_LIMIT completion-port message associated with that hard limit is **not guaranteed to be delivered**. The absence of that message cannot prove that the hard limit was never hit.
- JobObjectNotificationLimitInformation provides a separate memory notification threshold. The system sends JOB_OBJECT_MSG_NOTIFICATION_LIMIT for a notification-limit violation, and Microsoft documents delivery of notification-limit messages as guaranteed. However, processes continue to run and may continue allocating memory after that notification; the notification is not itself a hard cap.

Therefore the proposed candidate design uses both limits:

1. Set M_notice as the Job Object memory notification threshold through JobObjectNotificationLimitInformation.
2. Set M_hard as the independent JOB_OBJECT_LIMIT_JOB_MEMORY hard cap, with M_hard greater than M_notice.
3. Associate and monitor the completion port before candidate execution. When JOB_OBJECT_MSG_NOTIFICATION_LIMIT arrives, query JobObjectLimitViolationInformation and require the returned violation flags and memory values to identify the job-memory threshold.
4. On a verified M_notice event, immediately call TerminateJobObject and verify that all processes in the candidate job have exited. Preserve the event, query result, process identity, timestamps, termination result, and final Job Object accounting.
5. The M_hard cap remains the backstop if allocations continue between the notification and supervisor termination. The design must test that the notification-to-termination path is sufficiently prompt and that the hard cap is enforced even under an allocation burst.

A captured JOB_OBJECT_MSG_JOB_MEMORY_LIMIT event correlated to the candidate job is also evidence of a hard-cap event. But a missing such message is not evidence that no hard-cap attempt occurred. The policy must not rely on that non-guaranteed message as its sole detector.

### 6.2 Memory outcome mapping

| Observed event | Proposed raw status | Required interpretation |
|---|---|---|
| Verified M_notice notification, queried as a job-memory violation, with event correlated to the candidate job and successful whole-job termination | FAIL | Candidate exceeded the frozen memory-budget threshold. Preserve M_notice, M_hard, violation details, and termination proof. |
| Verified JOB_OBJECT_MSG_JOB_MEMORY_LIMIT event correlated to the candidate job | FAIL | Candidate reached the hard committed-memory cap. The event is positive evidence; its absence cannot be used to prove the opposite. |
| Candidate code raises an uncaught MemoryError after valid invocation, but no verified Job Object memory-limit event is available | FAIL as CANDIDATE_EXCEPTION_MEMORY_ERROR; **not** a verified Job Object memory-budget event | The candidate invocation did not produce a valid result. Do not label the cause M_notice or M_hard unless the corresponding event is proven. |
| Candidate catches an internal MemoryError and subsequently produces a valid exact-int result, with no verified memory-budget event and no other contract violation | Continue normal classification | The exception alone does not prove a Job Object limit event. The completed result is classified by the usual oracle and resource checks. |
| MemoryError originates in the trusted worker, supervisor, monitor, serializer, or capture process | INFRASTRUCTURE_FAILURE | It is not a candidate-attributable failure. |
| PeakJobMemoryUsed exceeds M_hard but no verified limit event or attributable candidate termination is available | INFRASTRUCTURE_FAILURE pending investigation | The peak counter alone is not a candidate FAIL and must not be used to infer a successful or failed commit. |
| Memory event monitoring/query/termination is not operational or cannot be correlated to the candidate job | INFRASTRUCTURE_FAILURE | The trial is not valid for memory-outcome classification. |

The per-job limit is a limit on the job-wide sum of committed memory, not a measure of physical RAM or merely a process working set. M_vm is the separate outer Sandbox VM ceiling. VM exhaustion, host pressure, and job-level memory events must not be conflated. The candidate Job Object must contain the candidate worker and all candidate-controlled descendants, but must not contain the trusted supervisor, event monitor, capture writers, or oracle scorer. Record and validate any parent/nested-job limits that affect the effective candidate-job budget.

The current fixture's hard-limit completion-port path is not sufficient evidence for this design: the last completion-port attempts did not return guest reports, and the prior completed attempt did not capture the hard-limit event. The proposed guaranteed-notification-plus-hard-cap design is a design requirement for review, not a claim that it has been implemented or tested.

## 7. Output capture and transport policy

### 7.1 Candidate mode remains blocked

No writable host-mapped folder may be exposed to untrusted candidate code. A shared output folder is not acceptable merely because it is temporary, uniquely named, or deleted after the run. Microsoft warns that apps in Windows Sandbox may compromise or affect host-mapped folders and that writes to writable mapped folders persist after Sandbox disposal.

The current repository has no demonstrated supervisor-only transport from the guest to a host evidence sink. The trusted-control fixture's temporary writable report mapping is restricted to trusted control code with no candidate source; it is not a candidate-output solution. The output-transport status record marks candidate capture BLOCKED. Candidate mode remains blocked until a different transport is designed, security-reviewed, and tested.

This draft does not assume that a pipe, mapped file, clipboard, named pipe, network endpoint, or other mechanism is safe merely because it exists. The precise host/guest transport architecture is an open implementation gate and must be reviewed before any candidate is mounted or executed.

### 7.2 Required capture behavior

The accepted design must provide all of the following:

1. The trusted supervisor captures candidate stdout and stderr as separate raw byte streams from process start. No newline conversion, Unicode decoding/re-encoding, whitespace trimming, redaction, or normalization may occur before the raw byte files and SHA-256 values are finalized.
2. The supervisor drains stdout and stderr concurrently so a full pipe cannot deadlock the candidate. Candidate-controlled text is not trusted as a status record or as proof of process lifecycle.
3. The supervisor enforces the frozen combined B_output limit. When the limit is crossed, it records the exact stream, cumulative byte count, first-over-limit event, and time; terminates the full candidate job; and preserves the captured prefix plus a streaming SHA-256 and total byte count for each stream through termination. A truncated record must be explicitly marked and may never be represented as a complete raw stream.
4. If the candidate exceeds B_output while the capture mechanism remains valid and records the over-limit event, the proposed status is FAIL with cause OUTPUT_LIMIT_EXCEEDED. If the capture writer, pipe reader, transport, or evidence store fails before the candidate breach is established, the status is INFRASTRUCTURE_FAILURE.
5. The host evidence sink is created exclusively by the trusted host-side collector, is not mounted or addressable by candidate code, and is writable only by the trusted collector. Candidate code must be unable to enumerate, read, overwrite, rename, delete, truncate, replace, or forge evidence files.
6. Every returned record carries a unique run ID and invocation ID, a fresh nonce, pinned source/configuration hashes, per-stream byte counts and SHA-256 values, capture start/end times, process/job identity, termination cause, and an explicit complete/truncated/capture-failed state. The host collector rejects mismatched, duplicate, stale, malformed, or replayed records.
7. The capture and transport layer preserves incomplete manifests, partial streams, event logs, and temporary evidence on abnormal termination. It never silently deletes, rewrites, or replaces forensic evidence to make a run appear complete.

A design that cannot preserve a complete raw stream within B_output, cannot account for all bytes after an output-limit event, or cannot securely return the supervisor's record is not accepted for candidate execution.

### 7.3 Required adversarial transport tests

Before candidate mode is eligible, the proposed transport must pass a bounded hostile-fixture suite in the exact candidate Sandbox configuration. At minimum, the suite must test:

- attempts to discover host paths, mapped shares, temporary evidence directories, and transport endpoints;
- attempts to read, create, overwrite, truncate, rename, replace, and delete a canary evidence file;
- path traversal, reparse-point/symlink substitution where applicable, duplicate IDs, stale nonce, and replayed reports;
- simultaneous stdout/stderr flooding, exact-limit output, one-byte-over-limit output, and output after the candidate entry point returns;
- partial writes, closed pipes, broken transport, supervisor crash, disk-full/write failure, malformed result records, and abrupt Sandbox shutdown;
- preservation of separate stdout/stderr raw bytes, lengths, hashes, event times, and explicit partial-run status.

The fixture must prove that candidate code has no write access to the host evidence destination. The current unexecuted host-output attack fixture is source only; its presence is not a test result.

## 8. Proposed event-to-status decision order

Apply the following order to each invocation. Preserve every raw event even when an earlier rule determines the status.

1. **Validate the substrate first.** Verify input/source/configuration pins, oracle identity, sandbox state, Job Object configuration and membership, process-tree coverage, supervisor health, event monitoring, raw capture, and transport integrity. If a required part is invalid or missing, status is INFRASTRUCTURE_FAILURE. Do not inspect candidate correctness to override an invalid substrate.
2. **Check verified resource/output limit events.** A verified wall-time, M_notice, hard-memory, or B_output breach under the frozen profile is FAIL. Preserve the exact cause code. A later candidate result cannot convert the invocation back to PASS.
3. **Check candidate termination.** A candidate exception or abnormal candidate process crash after confirmed invocation is FAIL. A worker, Sandbox, supervisor, or capture process failure is INFRASTRUCTURE_FAILURE.
4. **Classify the terminal result.** A recognizable candidate result with a non-exact-int value (including bool) is FAIL. A valid exact-int result unequal to the verified oracle is FAIL. A valid exact-int result equal to the verified oracle is PASS only if no resource/output limit event occurred and the complete capture/infrastructure checks passed.
5. **Use UNRESOLVED only for a valid but unclassifiable candidate outcome.** Examples include an unrecognized terminal status or a malformed candidate result record when the trusted capture and supervisor are otherwise valid and complete. Do not use UNRESOLVED to conceal a broken Sandbox, invalid oracle, missing output transport, lost raw streams, or failed supervisor.

If simultaneous events occur, preserve all of them. Any infrastructure/capture defect that prevents validation of the trial makes the invocation INFRASTRUCTURE_FAILURE. A verified candidate FAIL may be retained only where the required candidate attribution and event evidence remain independently complete despite the other event; otherwise the trial is infrastructure-invalid. Claude should confirm this precedence rule before adoption.

## 9. Required per-invocation evidence record

The trusted collector must write a pre-execution manifest atomically, before candidate source is released, and finalize it atomically after the invocation. At minimum, each invocation record must include:

- run ID, invocation ID, unique nonce, input ID and exact input hash;
- candidate raw source bytes and SHA-256, model response reference/raw response hash where applicable, and source extraction/parser disposition;
- runner, worker, evaluator, runtime/interpreter, sandbox configuration, and execution-policy hashes/versions;
- frozen resource profile: T_wall, M_notice, M_hard, B_output, M_vm, plus the units and enforcement mechanism for each;
- oracle identifier, oracle hash/version, and trusted verification status; the oracle value itself is not exposed to candidate code;
- process IDs, candidate start marker, Job Object identity, pre-release membership proof, child-process membership/coverage, breakaway configuration, and process exit codes;
- monotonic start, deadline, terminal/termination and capture timestamps;
- stdout/stderr raw bytes or the explicit capped-prefix plus total-length/full-stream-hash record, stream byte counts, hashes, and complete/truncated status;
- every Job Object completion/notification event, its process ID, completion key, message ID, queried violation flags/limits, and supervisor action;
- timeout and output-limit event details, termination API result, and proof that all candidate-controlled processes exited;
- candidate terminal result type/value or exception/termination envelope, the oracle comparison, proposed raw status, and cause code;
- manifest and artifact hashes, plus any error that prevented complete finalization.

The evidence writer must not rely on a candidate-produced JSON field to establish candidate start, process exit, memory event, timeout, oracle status, or capture completion. Preserve the raw record; derived labels are additional fields and never overwrite source bytes or events.

## 10. Acceptance gates before any Stage 2 execution

This policy is not operational until Claude adopts the policy and the following technical gates are independently demonstrated:

1. Freeze and review all numeric resource-profile values and the target execution environment. No fixture value is promoted to a production limit by default.
2. Demonstrate Job Object membership before candidate source execution, no candidate breakaway, full descendant coverage including the Win32_Process.Create caveat, and whole-job termination.
3. Demonstrate the guaranteed memory-notification threshold plus hard-cap backstop in the exact runner and Sandbox build. Show the event, queried violation details, timely supervisor response, hard-cap enforcement under burst allocation, and complete raw event capture. Do not accept a test that only shows MemoryError or a peak counter.
4. Demonstrate the exact supervisor-only output transport and host evidence sink under the hostile fixture suite. No writable host mapping visible to candidate code is permitted.
5. Demonstrate raw stdout/stderr capture, bounded concurrent draining, exact byte counts/hashes, output-limit termination, partial-run preservation, and collector integrity under fault injection.
6. Run the candidate-free and hostile fixtures through the integrated runner, not merely the earlier stand-alone Sandbox harness. Retain complete raw outputs, source/config hashes, commands, exit statuses, and a reproducible verification report.
7. Have an independent reviewer inspect the exact committed runner, worker, tests, configuration, and raw test outputs. Summary statements alone are insufficient.
8. Adopt the Stage 2 execution/status policy and the separate 78-record Y policy before any outcome coding or candidate execution. The Y policy must settle binary versus three-category coding and the disposition of every UNRESOLVED/infrastructure-invalid record.
9. Separately satisfy the existing Stage 2 prerequisite in the review-package README: preregister the exploratory source-only structural review of generated natural solver bodies. It may inspect source structure only; it may not execute candidate code, assign correctness labels, or be presented as a confirmatory result.
10. Obtain the separate authorization required for any candidate execution. This policy draft and the accepted symbolic B1 v1.7 plan are not execution GO.

If any gate fails or cannot be demonstrated, candidate execution is unavailable. The result is no execution / descriptive-only, not a fallback to a weaker runner, a host-import path, a writable host share, or an unreviewed timeout/memory rule.

## 11. Repository evidence and external API references

### Repository sources inspected

All repository sources below were read from master at commit 95d1a7dd13c97045af01dead1bb548e2759f7b29 unless otherwise stated.

- reviews/LC518_CoinChange_Preflight_Review_2026-12-01/README.md — blob 8218a4020fa716418d77872f0748feea23c964aa. Records the candidate-output transport blocker, unverified memory enforcement, unadopted fixture status mapper, and Stage 2 scope boundary.
- reviews/LC518_CoinChange_Preflight_Review_2026-12-01/ADDENDUM_STAGE1_FINAL_STATUS_2026-12-02.md — blob cd7777c5031ae3d7d850e6ecd850afabca0c2740. Operative terminal partial-run status; Stage 2 remains blocked.
- reviews/LC518_CoinChange_Preflight_Review_2026-12-01/execution_status.py — blob 9e52bfb1256de981cb7b9842b657ef0dbf2e9d4f. Fixture-only mapper; not an adopted Rev11/B1 amendment.
- reviews/LC518_CoinChange_Preflight_Review_2026-12-01/execution-status-policy.json. Explicitly proposed fixture contract; timeout and memory FAIL mappings require acceptance.
- reviews/LC518_CoinChange_Preflight_Review_2026-12-01/output-transport-status.json. Candidate output capture marked BLOCKED; host output attack fixture not executed.
- reviews/LC518_CoinChange_Preflight_Review_2026-12-01/sandbox-fixture-results.json. Earlier trusted-control and hand-written fixture results; strict memory peak condition failed and the fixture used a writable report mapping.
- reviews/LC518_CoinChange_Preflight_Review_2026-12-01/sandbox-trusted-control-results.json and sandbox-memory-only-results.json. Completion-port/memory-only attempts produced no guest reports; memory enforcement NOT VERIFIED.
- sandbox-validation/SANDBOX_VALIDATION_RESULTS.md and sandbox-validation/FOLLOWUP_VALIDATION_RESULTS.md. Earlier stand-alone Sandbox/Job Object fixtures; not integrated candidate-runner proof.
- sandbox-validation/guest_bounded_runner_harness.ps1. Stand-alone trusted fixture harness; its own text says it is not integrated with the pilot executor.

### Microsoft API documentation

- Windows Sandbox configuration and mapped-folder security: https://learn.microsoft.com/en-us/windows/security/application-security/application-isolation/windows-sandbox/windows-sandbox-configure-using-wsb-file
- Job Objects, child process membership, breakaway behavior, completion ports, and kill-on-job-close: https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects
- AssignProcessToJobObject; limits apply after assignment, and pre-assignment memory operations are not examined: https://learn.microsoft.com/en-us/windows/win32/api/jobapi2/nf-jobapi2-assignprocesstojobobject
- JOB_OBJECT_LIMIT_JOB_MEMORY and hard-cap behavior: https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_basic_limit_information
- Job memory notification limits and their non-terminating behavior: https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_notification_limit_information
- Guaranteed notification-limit delivery versus non-guaranteed ordinary Job Object completion-port messages: https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_associate_completion_port
- Querying job limit violations: https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_limit_violation_information
- Terminating all processes in a job: https://learn.microsoft.com/en-us/windows/win32/api/jobapi2/nf-jobapi2-terminatejobobject

## 12. Questions reserved for Claude's adoption decision

1. Adopt, revise, or reject the four raw statuses and the rule that INFRASTRUCTURE_FAILURE is not a candidate outcome.
2. Confirm whether timeout, verified job-memory threshold, and output-budget breaches are FAIL under the bounded execution contract, with cause codes kept separate from semantic wrong-answer failures.
3. Confirm the proposed two-threshold memory design: guaranteed M_notice notification plus independent M_hard enforcement cap, with the supervisor terminating the job on notification.
4. Confirm the precedence rule when a candidate event and an infrastructure/capture fault occur in the same invocation.
5. Decide whether the current Windows Sandbox architecture can satisfy the process-tree and supervisor-only capture gates, or whether candidate execution should remain unavailable under this environment.

**End of GPT 1 proposal. NOT ADOPTED. No manifest, Y matrix, candidate execution, outcome collection, permutation, calibration, simulation, or execution GO is authorized by this document.**
