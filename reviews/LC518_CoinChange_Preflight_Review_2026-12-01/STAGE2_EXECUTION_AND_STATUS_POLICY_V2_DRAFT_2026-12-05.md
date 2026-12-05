# LC518 Stage 2 execution and status policy — v2

**Status: DRAFT FOR CLAUDE REVIEW — SEMANTICS ACCEPTED IN PRINCIPLE, NOT OPERATIVE. NO STAGE 2 EXECUTION IS AUTHORIZED.**

**Draft basis:** the v1 proposal at blob \`c788de59c8af6df745866eb21f86a2a9cd7981b2\`, reviewed by Claude, and repository master \`95d1a7dd13c97045af01dead1bb548e2759f7b29\`.

**Purpose:** revise the execution/status proposal in response to Claude's eight required revisions. This v2 records the proposed handling of invalid invocations, pre-release versus post-release infrastructure failures, resource limits, timing, threat model, cause-code reporting, H6's interface, Sandbox memory headroom, and the terminal disposition of peak-memory-counter discrepancies.

This is still a protocol proposal. It is not an amendment to Rev 1.1, Rev 1.4, B1 v1.7, the adopted Measurement/D6 addendum, or the adopted H6 decision record. Claude's acceptance of the semantics in principle does not make this document operative. The engineering gates in §12 remain unmet.

## 0. Change control and R1–R8 disposition

| Claude item | v2 disposition |
|---|---|
| R1 — invalid invocation and re-execution | Adds attempt ledger, fresh-environment retry conditions, a predeclared maximum attempt count, external-substrate-only retry triggers, and a prohibition on retrying valid PASS/FAIL/UNRESOLVED results |
| R2 — candidate-induced infrastructure failure | Adds an irreversible pre-release/post-release flag; makes post-release infrastructure failure potentially informative missingness; adds active-process, guest-disk/temp-growth, and handle ceilings |
| R3 — wall time | Adds per-invocation CPU-time capture and an input-specific wall-time formula based only on a reference solution measured before candidate execution |
| R4 — threat model | Limits the engineering threat model to accidental or ordinary-privilege user-mode misbehaviour; makes no kernel-exploitation or Sandbox-escape guarantee |
| R5 — cause-code reporting | Requires immutable per-invocation cause codes, a mutually exclusive primary cause, concurrent-event codes, and cause composition by candidate and stratum |
| R6 — H6 interface | Keeps the adopted H6 tri-state aggregator restricted to PASS/FAIL/UNRESOLVED; unresolved infrastructure status produces NOT OBSERVED until valid re-execution resolves it |
| R7 — Sandbox memory margin | Defines a baseline-relative M_notice and an explicit M_vm headroom inequality, with a same-profile test gate |
| R8 — peak memory counter | Replaces “pending investigation” with a finite post-run reconciliation and a closed disposition |

The v1 file remains an append-only historical proposal. This v2 supersedes it for review; neither version is adopted or operative.

## 1. Current evidence and authorization boundary

The repository evidence inspected for v1 still governs the current state:

1. **Memory enforcement is NOT VERIFIED.** The earlier completed trusted-control fixture reported a peak-memory counter above its configured 128 MiB limit and a MemoryError, but did not capture the relevant completion-port event. Later completion-port and memory-only attempts timed out without guest reports. No candidate code ran in those tests.
2. **Candidate output transport is BLOCKED.** The candidate-mode configuration has read-only inputs and no writable host output mapping. The writable report mapping was used only by a trusted-control fixture that did not contain or execute candidate code. No supervisor-only guest-to-host evidence path has been demonstrated.
3. **The integrated candidate runner is NOT VALIDATED.** Standalone Sandbox/Job Object fixtures do not prove integrated candidate containment, event capture, or safe output return.
4. **The current \`execution_status.py\` and \`execution-status-policy.json\` are fixture-only proposals.** They are not an adopted Rev11/B1 amendment.
5. **Stage 1 is closed as a terminal partial generation run.** Its formal 30-request screen was not evaluated. No candidate was executed or scored; no Y matrix or scientific inference exists.

No production resource profile is fixed by this document. The accepted B1 v1.7 plan remains a symbolic analysis plan, not execution GO. No manifest, Y matrix, parent acquisition, variant generation, population build, candidate execution, permutation, calibration, or simulation is authorized.

## 2. Attempt state, release flag, and R1 re-execution policy

### 2.1 Irreversible release flag

Every candidate-input presentation has a stable \`logical_invocation_id\`. Every actual launch attempt has a distinct \`attempt_id\` and monotonically increasing \`attempt_index\`.

The trusted supervisor must write and durably finalize an irreversible \`candidate_release_committed\` event immediately before it releases the worker to load candidate source. The release event pins the candidate source hash, exact input hash, oracle identity, runtime, sandbox configuration, and full resource profile. It is not a value supplied by candidate code.

- **PRE_RELEASE:** the trusted supervisor has not committed the release event. Candidate source has not been released for loading or execution.
- **POST_RELEASE:** the release event has been committed. This state is irreversible, even if the worker subsequently fails before the supervisor can prove that a candidate function body began.

Record \`candidate_start_confirmed\` separately from \`candidate_release_committed\`. A missing start marker after release is not proof that the attempt was PRE_RELEASE.

### 2.2 When re-execution is permitted

An \`INFRASTRUCTURE_FAILURE\` attempt is not a PASS, FAIL, or UNRESOLVED candidate outcome. It may be re-executed only when all conditions below hold:

1. The failure reason is supported by trusted substrate evidence and belongs to a retryable reason class frozen before the first candidate manifest.
2. The retry decision does not use candidate stdout/stderr, candidate return value, oracle mismatch, candidate exception text, a fitted score, or any other candidate-produced result.
3. The retry runs in a fresh disposable Sandbox/VM instance, fresh Job Object, fresh temporary workspace, and fresh host-side evidence directory.
4. Candidate source bytes and SHA-256, input bytes and SHA-256, oracle identity/version, runtime/interpreter, runner/worker hashes, sandbox configuration, and every resource-profile value are identical to the failed attempt.
5. The attempt count remains below a single predeclared positive integer \`A_max\`, fixed for the complete study before the first manifest. No attempt is added after seeing candidate outputs or outcomes.
6. The failed attempt, its raw events, partial evidence, retry trigger, and retry decision remain in the ledger. A later successful attempt does not erase it.

A valid PASS, FAIL, or UNRESOLVED result is terminal for that logical invocation and **must never be re-executed**. A timeout, verified memory/output/process/disk/handle limit breach, uncaught candidate exception, or candidate crash is a candidate outcome under the bounded contract, not a retryable infrastructure event.

### 2.3 PRE_RELEASE and POST_RELEASE retry rules

- A PRE_RELEASE infrastructure failure may be retried when independent supervisor/host evidence establishes a predeclared retryable substrate fault.
- A POST_RELEASE infrastructure failure may be retried only when independent substrate evidence establishes an external fault that is not caused or materially induced by candidate behaviour, and the retry trigger was predeclared. Examples must be limited to a closed, reviewed list such as a host-side Sandbox startup/runtime fault or an independently evidenced host storage-controller failure.
- A POST_RELEASE failure that may have been induced by candidate output, disk/temp growth, process creation, handle growth, CPU use, or other candidate activity is **not automatically retryable**. It remains a POST_RELEASE infrastructure event and potentially informative missingness unless the event is positively attributed to a frozen candidate resource limit, in which case it is a cause-coded FAIL.
- A failed capture transport cannot be used as a reason to retry merely because the candidate output is missing. The supervisor must establish the substrate cause independently of the missing candidate output.

If the permitted attempts are exhausted, record the logical invocation as NOT OBSERVED with its PRE_RELEASE or POST_RELEASE phase and reason. Never convert exhausted infrastructure failure to zero, FAIL, PASS, or UNRESOLVED by default.

## 3. Status vocabulary and attribution

The four raw statuses remain:

| Raw status | Definition | Candidate outcome? |
|---|---|---|
| PASS | Valid candidate execution under a valid substrate; exact required result type and value match the verified oracle; no frozen resource/contract limit was breached; complete evidence exists | Yes |
| FAIL | A validly attributed candidate invocation violates the bounded execution contract: wrong/invalid return, candidate exception/crash, or verified candidate-attributable limit breach | Yes |
| UNRESOLVED | Candidate invocation and substrate are valid, but the candidate's terminal result is not classifiable as PASS or definite FAIL | Yes, but no binary Y value is licensed by this label alone |
| INFRASTRUCTURE_FAILURE | Substrate/evidence failure prevents a valid candidate outcome; always tagged PRE_RELEASE or POST_RELEASE | No |

The phase field is mandatory for every INFRASTRUCTURE_FAILURE. It does not create a fifth candidate outcome.

**Candidate-induced resource exhaustion must not be relabelled as infrastructure failure merely because it disrupts a service.** If the trusted supervisor positively records a candidate's breach of a frozen output, process, guest-disk, temporary-storage, or handle budget and successfully terminates the candidate job, classify FAIL with the corresponding cause code. If candidate activity may have induced an unmeasured supervisor/capture/guest failure and no valid resource-breach event is available, classify POST_RELEASE INFRASTRUCTURE_FAILURE and preserve it as potentially informative missingness. It is not ignorable by default.

A timeout, memory, output, process, disk, temporary-storage, or handle FAIL means failure under the bounded execution contract. It does not establish that the function would return an incorrect value if allowed unlimited resources. The cause code is mandatory and remains distinct from semantic wrong-answer failure.

## 4. Threat model (R4)

The engineering target is accidental or ordinary-privilege user-mode misbehaviour by untrusted candidate code, including malformed output, unbounded output, excessive allocation, CPU use, process creation, handle creation, guest-disk/temp growth, attempts to access mapped paths, attempts to discover host evidence paths, and attempts to tamper with evidence or control channels.

This protocol does **not** claim to defend against kernel exploitation, hypervisor compromise, a Windows Sandbox escape, administrator-level host compromise, or a malicious host kernel/driver. The hostile-fixture suite tests ordinary user-mode attempts within the declared boundary. An observed Sandbox escape, host compromise, or kernel-level event is outside this threat model and invalidates the execution environment; it is not a solver outcome.

The scope limitation is not permission to expose writable host evidence paths. Candidate code remains untrusted, candidate-facing host mappings remain read-only, and the host evidence sink must remain unreachable and unwritable by candidate code.

## 5. Frozen resource profile and limits

No numeric production limits are adopted here. Before the first candidate manifest, the complete profile must specify and pin:

| Parameter | Meaning | Required capture/enforcement |
|---|---|---|
| \(T_{\mathrm{wall}}(x)\) | Input-specific wall-time ceiling | Trusted monotonic supervisor clock |
| \(T_{\mathrm{CPU}}\) | Optional aggregate CPU-time ceiling, if adopted | Job Object accounting/limit event |
| \(B_{\mathrm{job},0}\) | Measured no-op candidate-job committed-memory baseline | Same runtime, worker, and Job Object setup |
| \(M_{\mathrm{notice}}\) | Candidate memory-budget threshold above no-op baseline | Job Object notification-limit information |
| \(M_{\mathrm{hard}}\) | Independent job-wide committed-memory hard cap; \(M_{\mathrm{hard}}>M_{\mathrm{notice}}\) | \`JOB_OBJECT_LIMIT_JOB_MEMORY\` |
| \(B_{\mathrm{VM},0}\) | Measured no-op Sandbox VM memory baseline | Same Sandbox image/configuration |
| \(M_{\mathrm{VM}}\) | Sandbox VM memory ceiling | \`MemoryInMB\` plus same-profile stress test |
| \(B_{\mathrm{output}}\) | Combined stdout/stderr byte ceiling | Concurrent trusted drainers and streaming byte counters |
| \(P_{\max}\) | Maximum active candidate-job process count | Job Object active-process limit |
| \(D_{\mathrm{guest}}\) | Maximum candidate guest-disk growth | Guest-only quota or bounded guest volume |
| \(D_{\mathrm{temp}}\) | Maximum candidate temporary-file growth | Guest-only temp quota |
| \(H_{\max}\) | Maximum aggregate handles across candidate processes | Trusted process-tree monitoring and tested enforcement |
| \(A_{\max}\) | Maximum total attempts per logical invocation, including initial attempt | Predeclared retry ledger |

All values, units, rounding rules, query intervals, termination latencies, and profile hashes are fixed before any candidate manifest. The same profile applies across comparable candidates and inputs. No limit may be tuned per candidate, stratum, input, observed outcome, or solver family.

### 5.1 No-op baseline and M_notice (R7)

Measure \(B_{\mathrm{job},0}\) before candidate execution using a fixed no-op worker under the exact candidate runtime, interpreter, runner, Job Object, and Sandbox configuration. The baseline protocol must predeclare the number of repetitions and the summary statistic used. The candidate receives no special baseline or calibration run.

Set:

\[
M_{\mathrm{notice}}=B_{\mathrm{job},0}+\Delta_{\mathrm{candidate}},
\]

where \(\Delta_{\mathrm{candidate}}\) is a positive, numerically frozen candidate-memory allowance. The allowance is not selected after candidate results are inspected.

The Job Object remains the candidate-job accounting boundary. It must contain the candidate worker and every candidate-controlled descendant, but not the trusted supervisor, completion-port monitor, output drainers, host evidence writer, or oracle scorer.

### 5.2 Other process and storage limits (R2)

- \(P_{\max}\): enforce the active-process ceiling on the candidate Job Object. No breakaway is permitted.
- \(D_{\mathrm{guest}}\): candidate scratch files live only on a guest-owned filesystem/volume with an independently enforced capacity. Do not implement this quota by exposing a writable host-mapped directory.
- \(D_{\mathrm{temp}}\): candidate temporary data is on an isolated, quota-controlled guest temp location; it cannot share the host evidence volume.
- \(H_{\max}\): the trusted monitor counts handles across the candidate worker and all descendants. A design that cannot reliably enumerate and enforce the aggregate limit is not eligible for execution.

The guest operating-system volume, trusted supervisor resources, and host evidence volume must be isolated from candidate-writable storage. If any of these limits cannot be independently enforced and tested without candidate access to the host evidence sink, candidate execution remains unavailable.

### 5.3 Effective nested-job limits

The candidate Job Object's configured values are not sufficient if the Sandbox or host places the worker in a parent/nested Job Object. Record the full job hierarchy and verify the effective limit for each resource. Windows documents that the most restrictive limit in the job chain applies. If the hierarchy or effective values cannot be established before release, classify INFRASTRUCTURE_FAILURE_PRE_RELEASE and do not start the candidate.

## 6. Wall time and CPU time (R3)

For each exact input \(x\), measure a correct reference solution on the same pinned runtime, Sandbox build, VM configuration, and resource-isolation path **before any candidate execution**. The reference-run count, percentile/summary method, warm-up rule, and environment fingerprint must be frozen in the profile.

Let \(t_{\mathrm{ref}}(x)\) be the predeclared reference-runtime summary. Set:

\[
T_{\mathrm{wall}}(x)=\max\{T_{\min},\gamma_T\,t_{\mathrm{ref}}(x)\},
\]

where \(T_{\min}\) and \(\gamma_T>1\) are numerically fixed before any candidate is run. No candidate timing, timeout frequency, solver family, or observed result may be used to tune \(\gamma_T\), \(T_{\min}\), or \(T_{\mathrm{wall}}\).

The wall clock begins immediately before the trusted supervisor releases the worker to load candidate source. It includes import/module-level code, the declared entry point, all candidate descendants, and finalization of candidate stdout/stderr. It excludes Sandbox startup and trusted post-execution oracle comparison/manifest writing; those are recorded separately.

Record aggregate job CPU time for every attempt, whether it passes, fails, times out, or becomes infrastructure-invalid. Use Job Object accounting for total user-mode plus kernel-mode time across active and terminated job processes. Record the raw counters, conversion units, and final value. If a separate CPU ceiling \(T_{\mathrm{CPU}}\) is adopted, freeze it before the manifest and give it a separate cause code; do not infer CPU-time breach from wall time.

On a verified \(T_{\mathrm{wall}}(x)\) breach, terminate the entire candidate Job Object and verify that all candidate processes exit. This is FAIL only when the release event, job membership, monotonic timer, deadline, termination action, and whole-job exit evidence are complete. A Sandbox startup timeout, host supervisor wait timeout, or evidence-transport timeout is INFRASTRUCTURE_FAILURE, not candidate wall-time FAIL.

## 7. Memory policy and R7 VM headroom

### 7.1 Two separate Job Object memory controls

Use both:

1. \(M_{\mathrm{notice}}\), set through JobObjectNotificationLimitInformation. Microsoft documents that notification-limit messages are guaranteed to arrive at the associated completion port. This notification does not terminate the job automatically; the trusted supervisor must act.
2. \(M_{\mathrm{hard}}\), set through \`JOB_OBJECT_LIMIT_JOB_MEMORY\`, with \(M_{\mathrm{hard}}>M_{\mathrm{notice}}\). It is the independent job-wide committed-memory hard cap and backstop.

The completion-port listener must be associated and running before candidate release. A verified notification-limit event must be correlated to the candidate Job Object, queried for its job-memory violation details, and followed immediately by \`TerminateJobObject\`. Record the event, queried violation flags/values, timestamps, process/job identity, supervisor action, termination result, and proof that every candidate process exited.

The ordinary \`JOB_OBJECT_MSG_JOB_MEMORY_LIMIT\` message for the hard memory cap is positive evidence when received, but Microsoft does not guarantee delivery of ordinary Job Object completion-port messages. Its absence is not evidence that no hard-cap allocation was attempted or refused.

### 7.2 Memory outcome mapping (Claude's clarification)

| Observed event | Proposed status | Required handling |
|---|---|---|
| Verified committed-usage breach of \(M_{\mathrm{notice}}\) | FAIL — \`MEMORY_NOTICE_LIMIT\` | Terminate whole job; preserve event and query evidence |
| Verified \`JOB_OBJECT_MSG_JOB_MEMORY_LIMIT\` correlated to this job | FAIL — \`MEMORY_HARD_LIMIT\` | Preserve event and termination evidence |
| Uncaught candidate \`MemoryError\` after valid release | FAIL — \`UNCAUGHT_MEMORY_ERROR\` | Candidate did not produce a valid result; do not claim a verified M_notice/M_hard event unless independently captured |
| Candidate receives a refused allocation / \`MemoryError\`, handles it, and returns a correct exact-int result without a verified M_notice event or other contract breach | Continue normal classification; this alone is not FAIL | Record \`ALLOCATION_DENIED_HANDLED\`; retain any peak-counter anomaly |
| Candidate catches \`MemoryError\` but later returns a wrong/invalid result | FAIL under the actual result/exception cause | Preserve both the allocation event and terminal result |
| Trusted supervisor/monitor/capture process raises MemoryError or fails | INFRASTRUCTURE_FAILURE with PRE/POST_RELEASE phase | Never classify as candidate memory FAIL |
| VM exhaustion or Sandbox reset occurs before a verified candidate Job Object event | POST_RELEASE INFRASTRUCTURE_FAILURE if after release | Not a candidate memory FAIL; preserve potentially informative missingness |

The \(M_{\mathrm{notice}}\) threshold is the proposed operational candidate memory budget. \(M_{\mathrm{hard}}\) protects the job boundary during notification/termination latency. A single allocation larger than the remaining hard-cap allowance may be refused without a committed-usage notification. If the candidate handles that refusal and returns the correct result, it is not a memory FAIL by itself. An uncaught MemoryError remains a candidate FAIL under the bounded execution contract.

### 7.3 R7: explicit Sandbox VM margin

Measure \(B_{\mathrm{VM},0}\), the predeclared no-op guest VM memory baseline, on the same Sandbox build/configuration. Require:

\[
M_{\mathrm{VM}}-B_{\mathrm{VM},0}\ \ge\ 2M_{\mathrm{hard}}.
\]

Thus, after the measured no-op VM baseline, the VM ceiling reserves at least twice the candidate job's hard committed-memory cap; at least one full \(M_{\mathrm{hard}}\) remains as headroom above the candidate hard cap. The inequality, unit conversion, baseline protocol, and configured \(M_{\mathrm{VM}}\) must be pinned before execution. If the platform's memory metrics cannot support this comparison or the inequality cannot be met, the Windows Sandbox configuration is ineligible.

**Required R7 test:** in a disposable Sandbox with the exact proposed profile, run a candidate-free stress fixture that drives a separate test job to its hard memory boundary while recording (i) the notification event and supervisor termination latency, (ii) hard-cap refusal under a burst allocation, (iii) guest VM memory high-water, (iv) Sandbox responsiveness and exit state, and (v) the preserved evidence chain. The test must show the VM remains below its ceiling and responsive while the Job Object limit is reached/refuses the allocation. A mere guest-visible \`MemoryInMB\` setting or a MemoryError is not this test.

## 8. R8: terminal closure for PeakJobMemoryUsed discrepancies

\`PeakJobMemoryUsed\` is a diagnostic counter, not a standalone candidate-failure event. It may reflect a refused commit attempt; a value above a configured limit does not by itself prove that committed usage crossed the limit.

At every attempt's terminal point, the trusted supervisor must execute a deterministic closeout:

1. Verify the event-monitor thread and completion-port association remained healthy from before release through job termination.
2. Drain all queued completion/notification messages for the candidate Job Object and store them with timestamps and message identifiers.
3. Query Job Object limit-violation information and final accounting while the Job Object is still available.
4. Record current and peak memory counters, configured \(M_{\mathrm{notice}}\) and \(M_{\mathrm{hard}}\), all positive memory events, the exact candidate terminal event, and the closeout query results.
5. Assign exactly one terminal memory-evidence disposition:
   - \`VERIFIED_NOTICE_LIMIT\`;
   - \`VERIFIED_HARD_LIMIT\`;
   - \`UNCAUGHT_MEMORY_ERROR_NO_LIMIT_EVENT\`;
   - \`PEAK_COUNTER_ONLY_RECONCILED\`; or
   - \`MEMORY_TELEMETRY_INVALID\`.

**Closing rule:** if the only anomaly is a peak counter above a configured limit, but the monitor/query path is demonstrably healthy and no corresponding committed-usage/notification event or attributable uncaught MemoryError exists, close it as \`PEAK_COUNTER_ONLY_RECONCILED\`. The counter alone does not produce FAIL; classify the candidate by its otherwise valid terminal result and retain the anomaly. If monitor health, queue draining, query validity, or job correlation cannot be demonstrated, close immediately as POST_RELEASE INFRASTRUCTURE_FAILURE with cause \`MEMORY_TELEMETRY_INVALID\`. There is no indefinite “pending investigation” state and no retrospective upgrade to FAIL without a preserved qualifying event.

## 9. Output capture, process/storage limits, and R4 containment

### 9.1 Candidate output remains blocked pending a supervisor-only transport

No writable host-mapped folder may be visible to candidate code. Windows Sandbox documentation warns that writable mapped folders persist after Sandbox disposal and can be compromised or affect the host. The trusted-control fixture's temporary writable report mapping is not a candidate-output solution.

The accepted future design must keep the host evidence sink on the host side, inaccessible to candidate code, and return only a supervisor-authenticated record through a reviewed transport. Do not assume a named pipe, shared memory, mapping, clipboard, network endpoint, or other channel is safe without a threat analysis and hostile testing.

### 9.2 Raw stdout/stderr and output ceiling

The trusted host supervisor captures stdout and stderr concurrently from process start as separate raw byte streams. It must drain both streams to prevent pipe deadlock; preserve bytes without newline conversion, decoding/re-encoding, trimming, or normalization; and compute streaming hashes and byte counts.

At \(B_{\mathrm{output}}\), record the exact first-over-limit event, stream, cumulative bytes, monotonic timestamp, and termination action. Terminate the entire candidate job. If the capture path remains valid and proves the candidate crossed the frozen output ceiling, classify FAIL — \`OUTPUT_BYTE_LIMIT\`. Preserve the captured prefix, total byte count/hash accounting, and explicit truncation state. A truncated stream must never be represented as complete.

If the pipe reader, supervisor, host evidence sink, or transport fails before a candidate output-limit event is established, classify INFRASTRUCTURE_FAILURE with phase. A missing stream is not an empty stream and must not be interpreted as candidate success or failure.

### 9.3 Candidate process, guest disk/temp, and handle ceilings (R2)

- Enforce \(P_{\max}\) with the active-process Job Object limit; preserve denied child-creation and process-limit events.
- Place all candidate scratch and temporary files on a bounded guest-only filesystem/volume with \(D_{\mathrm{guest}}\) and \(D_{\mathrm{temp}}\) ceilings. Do not use a writable host mapping to implement these limits.
- Monitor aggregate candidate-process handles against \(H_{\max}\) using a trusted mechanism that covers every process in the Job Object. If the handle count cannot be reliably observed and enforced across the full process tree, execution is unavailable.
- Record each cap, enforcement event, attempted/observed value, monitor identity, and termination result. Verified candidate-attributable limit breaches are FAIL with a stable cause code; host-side storage failure, monitor failure, or loss of evidence transport is INFRASTRUCTURE_FAILURE.

Candidate code cannot enumerate, read, create, overwrite, truncate, rename, replace, or delete host evidence files or supervisor control objects. The trusted supervisor, event monitor, drainers, evidence writer, and oracle scorer remain outside the candidate Job Object. The Job Object handle is not inherited by or exposed to the candidate; it is created with \`JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE\`, and the trusted supervisor owns the last handle. If the supervisor dies, closing that last handle must terminate remaining candidate processes.

### 9.4 Required adversarial transport/resource fixtures

Use the exact candidate Sandbox configuration and test, at minimum: host-path discovery; attempted read/write/overwrite/delete/rename of evidence canaries; replayed/stale/mismatched nonces; simultaneous stdout/stderr floods; exact and one-byte-over output; candidate guest-disk and temp growth; active-process ceiling; handle growth; supervisor/monitor failure; disk full; closed pipes; partial writes; abrupt guest termination; and preservation of partial artifacts.

The threat model is ordinary-privilege user-mode behaviour. The tests must prove isolation of host evidence and full candidate-job resource accounting; they do not establish resistance to kernel exploitation.

## 10. R5 cause-code schema and stratum reporting

Every FAIL record must carry one immutable \`primary_cause_code\` and a list of any additional verified concurrent event codes. Cause-code values are closed and versioned before the manifest.

Proposed primary codes:

- \`WRONG_RESULT\`;
- \`INVALID_RETURN_TYPE\`;
- \`CANDIDATE_EXCEPTION\`;
- \`CANDIDATE_CRASH\`;
- \`WALL_TIME_LIMIT\`;
- \`MEMORY_NOTICE_LIMIT\`;
- \`MEMORY_HARD_LIMIT\`;
- \`UNCAUGHT_MEMORY_ERROR\`;
- \`OUTPUT_BYTE_LIMIT\`;
- \`ACTIVE_PROCESS_LIMIT\`;
- \`GUEST_DISK_LIMIT\`;
- \`TEMP_GROWTH_LIMIT\`;
- \`HANDLE_LIMIT\`;
- \`CPU_TIME_LIMIT\` only if a CPU ceiling is separately adopted.

Infrastructure failures use separate phase/reason fields and never receive a candidate FAIL cause code. UNRESOLVED has a separate candidate-outcome reason code and is not a FAIL cause.

When more than one event occurs, the earliest verified event that independently satisfies the frozen FAIL definition is the primary cause; preserve all concurrent events. If the event ordering cannot be resolved, use \`MULTIPLE_SIMULTANEOUS_CAUSES\` as primary and retain the complete event set. Do not select a cause based on which produces a more favourable concentration or outcome result.

### 10.1 Mandatory cause composition

For each candidate/version, report:

- **Diagnostic bank:** D1–D8, the raw N=64 record-level basis, with counts by primary FAIL cause, UNRESOLVED, PRE_RELEASE infrastructure, POST_RELEASE infrastructure, permitted retries/recoveries, and complete/incomplete vector status.
- **Held-out bank:** H1–H8, raw-presentation status/cause counts and canonical-identity status counts, with POST_RELEASE infrastructure rates and retry/recovery rates.
- **Both:** report denominators, unique logical invocations, attempts, candidate-release counts, and cause-code composition. Attempts must not be counted as additional solver/input observations.

For the diagnostic vector, all cause-coded candidate FAILs enter \(f_j\); valid candidate UNRESOLVED outcomes enter \(u_j\); infrastructure failures enter neither. If any required diagnostic record remains infrastructure-invalid after the permitted retry policy, the diagnostic vector is incomplete and \(C_D\) is not computed for that version. Do not treat an infrastructure-invalid record as zero failures.

For cause composition, report mutually exclusive primary-cause counts and separate non-exclusive concurrent-event counts. This prevents a record with two simultaneous events from being counted twice in the primary-cause denominator.

## 11. Required per-attempt evidence record

Before release, atomically write a manifest with at least:

- study/run ID, logical invocation ID, attempt ID/index, \(A_{\max}\), nonce, PRE_RELEASE/POST_RELEASE state, and the irreversible release event;
- candidate source bytes/hash, source-extraction disposition, raw model response reference/hash where applicable;
- exact input bytes/hash, input ID, stratum, canonical ID or diagnostic record ID, and source presentation role;
- oracle ID/hash/version and trusted verification status; oracle value is never exposed to candidate code;
- runner/worker/evaluator/interpreter/runtime hashes and exact environment fingerprint;
- Sandbox configuration and full effective Job Object hierarchy/limit values, including parent/nested-job limits;
- \(T_{\mathrm{wall}}(x)\), reference-solution timing records, CPU-time start/end/counters, \(B_{\mathrm{job},0}\), \(M_{\mathrm{notice}}\), \(M_{\mathrm{hard}}\), \(B_{\mathrm{VM},0}\), \(M_{\mathrm{VM}}\), \(B_{\mathrm{output}}\), \(P_{\max}\), \(D_{\mathrm{guest}}\), \(D_{\mathrm{temp}}\), \(H_{\max}\), and all other frozen limits;
- process IDs, candidate Job Object identity, pre-release membership proof, all candidate child-process membership evidence, no-breakaway configuration, and kill-on-job-close configuration;
- stdout/stderr raw bytes or explicitly capped prefixes, byte counts, hashes, full/truncated/capture-failed state, and capture timestamps;
- every completion-port/notification event, process ID, message ID, completion key, query result, and supervisor action;
- guest-disk/temp/handle/process-count observations and all cap/termination events;
- worker result/exception envelope, exit codes, oracle comparison, proposed status, primary cause, concurrent cause codes, and any infrastructure failure phase/reason;
- final manifest/artifact hashes, attempt retry trigger/decision, and complete/partial closeout state.

Candidate-produced stdout/stderr or JSON fields cannot establish worker start, Job Object membership, oracle verification, timeout, memory events, release state, or evidence completion.

## 12. Acceptance gates and tests before Stage 2

The following must be completed and independently reviewed before any Stage 2 candidate execution:

1. Claude adopts a final v2 execution/status policy and the separate all-78 Y policy.
2. Numerically freeze the complete resource profile, reference-runtime calibration method, attempt cap \(A_{\max}\), baseline repetitions/statistics, notification-to-termination latency limit, and all process/disk/temp/handle/output caps before any manifest.
3. Demonstrate PRE_RELEASE/POST_RELEASE event integrity and the bounded re-execution ledger on fault-injected substrate failures. Prove no retries occur after valid PASS/FAIL/UNRESOLVED and that no retry trigger inspects candidate output.
4. Demonstrate the Job Object contains every candidate process, does not contain the supervisor, disallows breakaway, retains the last handle only in the supervisor, and terminates all candidate processes on supervisor-handle closure.
5. Test nested-job limits and report the most restrictive effective limit in the hierarchy. Include a child created through the documented \`Win32_Process.Create\` pathway; if containment is not established, the runner is unavailable.
6. Attack the memory design with (a) one allocation larger than \(M_{\mathrm{hard}}\) minus current job usage, caught by the candidate and followed by a correct result; (b) the same allocation producing an uncaught MemoryError; (c) a burst/race after \(M_{\mathrm{notice}}\) notification and before supervisor termination; (d) nested-job restrictions; and (e) a peak counter above a configured limit with and without a captured notification. Apply the exact R8 terminal closeout to each.
7. Demonstrate the \(M_{\mathrm{VM}}-B_{\mathrm{VM},0}\ge2M_{\mathrm{hard}}\) inequality and pass the same-profile Sandbox stress test without VM exhaustion or Sandbox reset preceding Job Object enforcement.
8. Demonstrate the supervisor-only output transport and the full hostile suite. No writable host mapping visible to candidate code is permitted.
9. Integrate the process, disk/temp, handle, output, memory, wall, and CPU evidence paths in one candidate-free and hostile-fixture runner. Preserve source/config hashes, commands, raw outputs, exit status, and reproducible verification.
10. Independently inspect the exact committed runner, worker, tests, configuration, and raw evidence. Summary statements alone are insufficient.
11. Adopt the all-78 Y mapping before outcome coding; no partial outcome matrix or candidate run is authorized while the coding policy is open.
12. Obtain separate execution authorization after all policy and engineering gates. Neither v2 nor the accepted symbolic B1 v1.7 plan is execution GO.

If any required gate fails or cannot be demonstrated, Stage 2 candidate execution remains unavailable. Do not weaken the gate, switch silently to a host-import path, or expose a writable host evidence directory. If the Windows Sandbox architecture cannot pass the supervisor-only transport gate after one complete design-and-test cycle, Claude's stated direction is to change isolation architecture rather than relax the gate.

## 13. Repository evidence and external documentation

### Repository records read

- \`reviews/LC518_CoinChange_Preflight_Review_2026-12-01/README.md\` — blob \`8218a4020fa716418d77872f0748feea23c964aa\`.
- \`reviews/LC518_CoinChange_Preflight_Review_2026-12-01/ADDENDUM_STAGE1_FINAL_STATUS_2026-12-02.md\` — blob \`cd7777c5031ae3d7d850e6ecd850afabca0c2740\`.
- \`reviews/LC518_CoinChange_Preflight_Review_2026-12-01/execution_status.py\` — blob \`9e52bfb1256de981cb7b9842b657ef0dbf2e9d4f\`.
- \`reviews/LC518_CoinChange_Preflight_Review_2026-12-01/execution-status-policy.json\`.
- \`reviews/LC518_CoinChange_Preflight_Review_2026-12-01/output-transport-status.json\`.
- \`reviews/LC518_CoinChange_Preflight_Review_2026-12-01/sandbox-fixture-results.json\`.
- \`reviews/LC518_CoinChange_Preflight_Review_2026-12-01/sandbox-trusted-control-results.json\`.
- \`reviews/LC518_CoinChange_Preflight_Review_2026-12-01/sandbox-memory-only-results.json\`.
- \`sandbox-validation/SANDBOX_VALIDATION_RESULTS.md\`.
- \`sandbox-validation/FOLLOWUP_VALIDATION_RESULTS.md\`.
- \`sandbox-validation/guest_bounded_runner_harness.ps1\`.

All above repository sources were inspected at master commit \`95d1a7dd13c97045af01dead1bb548e2759f7b29\`.

### Microsoft documentation

- Windows Sandbox configuration, memory setting, and mapped-folder risk: https://learn.microsoft.com/en-us/windows/security/application-security/application-isolation/windows-sandbox/windows-sandbox-configure-using-wsb-file
- Job Objects: process membership, nested jobs, notifications, accounting, and kill-on-job-close: https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects
- Job Object active-process and kill-on-job-close flags: https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_basic_limit_information
- Job Object basic accounting, including user/kernel CPU time and active/terminated process counts: https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_basic_accounting_information
- Job memory notification limits: https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_notification_limit_information
- Completion-port notification delivery: https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_associate_completion_port
- Querying job limit violations: https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_limit_violation_information
- Terminating all processes in a job: https://learn.microsoft.com/en-us/windows/win32/api/jobapi2/nf-jobapi2-terminatejobobject

## 14. Claude decisions required

1. Adopt, revise, or reject R1's exact pre-release/post-release retry eligibility and the required \(A_{\max}\) parameter.
2. Confirm which candidate-attributable process, disk/temp, and handle limit breaches are FAIL, and which POST_RELEASE events remain potentially informative infrastructure missingness.
3. Confirm the reference-runtime summary and \(T_{\mathrm{wall}}\) margin formula.
4. Confirm the explicit \(M_{\mathrm{VM}}-B_{\mathrm{VM},0}\ge2M_{\mathrm{hard}}\) requirement or specify another numerical headroom rule before any manifest.
5. Accept the R8 peak-counter closeout and its no-indefinite-pending rule.
6. Confirm primary-cause versus concurrent-event counting and D1–D8/H1–H8 cause reports.
7. Confirm that the accepted H6 mapping receives only PASS/FAIL/UNRESOLVED, with any unresolved INFRASTRUCTURE_FAILURE producing NOT OBSERVED until valid re-execution resolves it.

**End of GPT 1 v2 proposal. NOT ADOPTED AND NOT OPERATIVE. No Luna task, manifest, Y matrix, candidate execution, outcome collection, permutation, calibration, simulation, or execution GO is authorized.**
