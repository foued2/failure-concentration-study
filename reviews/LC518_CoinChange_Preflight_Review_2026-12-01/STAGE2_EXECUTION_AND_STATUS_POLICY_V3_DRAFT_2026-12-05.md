# LC518 Stage 2 execution and status policy — v3

**Status: CONTINGENT POLICY RECORD — DRAFT FOR GPT 2 ADVERSARIAL REVIEW AND CLAUDE DECISION. NOT ADOPTED OR OPERATIVE. NO STAGE 2 ENGINEERING-GATE WORK, CANDIDATE EXECUTION, POPULATION BUILD, OR Y CODING IS AUTHORIZED.**

**Draft basis:** Stage 2 v2 at blob `9c63804e9c27e3082a6b50e558bea50dd9719f05`; Claude's 2026-12-05 review; and the M1–M6 findings transmitted by Claude. GPT 1 inspected the exact master harness source identified in §13 and independently reviewed GPT 2's 2026-12-06 falsification report and the cited Microsoft documentation.

**Purpose:** carry R1–R8 forward and incorporate M1–M6 plus Claude's two required all-78-policy protections. This v3 specifies bounded PRE_RELEASE/POST_RELEASE retries, candidate FAIL only on trusted telemetry establishing a candidate-attributable breach of a frozen contract limit, diagnostic-only failure signatures/families/controls, conservative NOT OBSERVED handling when attribution remains uncertain, a narrow supervisor-only UNRESOLVED state, pre-resume Job Object assignment, hard-cap versus notification semantics, measured notification overshoot, per-resource nested-job inheritance, measured guest commit headroom, and limits of process/PID reporting.

This remains a contingent policy proposal, not an amendment to Rev 1.1, Rev 1.4, B1 v1.7, the adopted Measurement/D6 addendum, or the adopted H6 decision record. Claude's adopted population-build NO-GO is effective independently of this policy. Stage 2 engineering, hostile-fixture, memory, output-transport, candidate, and population work remain parked unless a separate reopening proposal satisfies the adopted NO-GO memorandum's §8 and Claude affirmatively reopens that work. This document authorizes no such work.

## 0. Change control and R1–R8 / M1–M6 disposition

| Item | v3 disposition |
|---|---|
| R1 — invalid invocation and re-execution | Preserves attempt ledger, bounded fresh-environment retries, fixed A_max, trusted substrate-only triggers, attempt preservation, and the rule that a retry PASS cannot erase an earlier unresolved candidate-attribution event |
| R2 — candidate-induced infrastructure failure | Candidate FAIL requires trusted supervisor telemetry directly establishing a candidate-attributable breach of a frozen contract limit; candidate exception attribution uses the authenticated execution boundary/phase, not worker PID alone; recurrence, failure-family grouping, and passing controls never establish causation |
| R3 — wall time | Defines the trusted candidate-start event and single normal endpoint; fixes the absolute monotonic deadline at t_start + T_wall(x), counts equality as timely, separates scheduled from observed timestamps, and permits WALL_TIME_LIMIT only on affirmative evidence of non-quiescence at the deadline before clock invalidation; requires affirmative ownership/closure evidence for every candidate-side stdout/stderr writer handle; accounts for descendants, stream finalization, and separate post-deadline cleanup |
| R4 — threat model | Preserves ordinary-privilege user-mode threat boundary and makes no kernel-escape claim |
| R5 — cause-code reporting | Retains CANDIDATE_INDUCED_SUBSTRATE_FAULT only for a directly verified candidate-attributable frozen-contract breach; retains primary/concurrent event coding |
| R6 — H6 interface | Preserves PASS/FAIL/UNRESOLVED-only aggregation and NOT OBSERVED precedence when either H6 presentation remains infrastructure-invalid |
| R7 — memory | Replaces the 2× MemoryInMB comparison with measured guest commit headroom; distinguishes M_hard containment from M_notice detection |
| R8 — peak-memory counter | Defines an ordered primary-disposition decision table across six memory-evidence categories for applicable candidate intervals; retains all concurrent evidence; pre-start attempts carry a separate not-applicable marker; unresolved peak-counter discrepancies cannot authorize PASS |
| M1 — startup accounting | Requires a suspended worker assigned to the candidate Job Object before ResumeThread; records pre-assignment creation footprint separately |
| M2 — hard-cap semantics | Treats M_hard as containment backstop, not a reliable detection event; adds normative refused-allocation / handled-result fixture |
| M3 — notification race | Requires complete threshold-crossing detection, including the PID-reporting suppression exception, or declares the memory profile ineligible; then quantifies overshoot and latency |
| M4 — ancestor limits | Applies per-resource nested-job inheritance rules and requires restrictive-parent testing |
| M5 — guest headroom | Uses measured guest commit capacity, baseline, non-job growth, and frozen reserve |
| M6 — PID reporting | Treats PIDs and ordinary process completion-port messages as incomplete observations; adds Win32_Process.Create denial gate |

The v1 and v2 files remain append-only historical proposals. This v3 is a contingent review draft only; it supersedes v2 for future policy review but does not make any engineering gate operative.

## 1. Current evidence and authorization boundary

The repository evidence inspected for v1 still governs the current state:

1. **Memory enforcement is NOT VERIFIED.** The earlier completed trusted-control fixture reported a peak-memory counter above its configured 128 MiB limit and a MemoryError, but did not capture the relevant completion-port event. Later completion-port and memory-only attempts timed out without guest reports. No candidate code ran in those tests.
2. **Candidate output transport is BLOCKED.** The candidate-mode configuration has read-only inputs and no writable host output mapping. The writable report mapping was used only by a trusted-control fixture that did not contain or execute candidate code. No supervisor-only guest-to-host evidence path has been demonstrated.
3. **The integrated candidate runner is NOT VALIDATED.** Standalone Sandbox/Job Object fixtures do not prove integrated candidate containment, event capture, or safe output return.
4. **The current `execution_status.py` and `execution-status-policy.json` are fixture-only proposals.** They are not an adopted Rev11/B1 amendment.
5. **Stage 1 is closed as a terminal partial generation run.** Its formal 30-request screen was not evaluated. No candidate was executed or scored; no Y matrix or scientific inference exists.

No production resource profile is fixed by this document. The accepted B1 v1.7 plan remains a symbolic analysis plan, not execution GO. No manifest, Y matrix, parent acquisition, variant generation, population build, candidate execution, permutation, calibration, or simulation is authorized.

## 2. Attempt state, release flag, and R1 re-execution policy

### 2.1 Irreversible release flag

Every candidate-input presentation has a stable `logical_invocation_id`. Every actual launch attempt has a distinct `attempt_id` and monotonically increasing `attempt_index`.

The trusted supervisor must write and durably finalize an irreversible `candidate_release_committed` event immediately before it releases the worker to load candidate source. The release event pins the candidate source hash, exact input hash, oracle identity, runtime, sandbox configuration, and full resource profile. It is not a value supplied by candidate code.

- **PRE_RELEASE:** the trusted supervisor has not committed the release event. Candidate source has not been released for loading or execution.
- **POST_RELEASE:** the release event has been committed. This state is irreversible, even if the worker subsequently fails before the supervisor can prove that a candidate function body began.

Record `candidate_start_confirmed` separately from `candidate_release_committed`. A missing start marker after release is not proof that the attempt was PRE_RELEASE.

### 2.2 When re-execution is permitted

An INFRASTRUCTURE_FAILURE attempt is not itself PASS, FAIL, or UNRESOLVED. It may be followed by another attempt only when all conditions below hold:

1. A trusted supervisor or host-side monitor records a predeclared retry-trigger event from a closed substrate-event list. The trigger is independent of candidate stdout/stderr, candidate return values, oracle mismatch, candidate exception text, fitted scores, and every other candidate-produced result.
2. The event record identifies the failing substrate component, operation, event/error class, release phase, and relevant measured resource or transport state. Missing candidate output alone is not a retry trigger.
3. The retry uses a fresh disposable Sandbox/VM, fresh Job Object, fresh temporary workspace, fresh evidence directory, and fresh supervisor-side transport session.
4. Candidate source bytes/hash, exact input bytes/hash, oracle identity/version, runtime/interpreter, runner/worker hashes, Sandbox configuration, and every frozen resource-profile value are identical.
5. The attempt count remains below one positive integer A_max, counting the initial candidate attempt and all candidate retries. A_max is fixed before any candidate manifest; if the protocol permits retries, A_max must be at least 2.
6. The failed attempt, raw events, partial evidence, exact failure signature, failure-family classification (if assigned), control results, retry trigger, and decision remain in the ledger. A later successful attempt never erases an earlier failure or unresolved attribution question.
7. Retry eligibility uses trusted substrate evidence only; candidate output/result cannot trigger a retry. Exact-signature and failure-family matches are retained for audit/reporting and retry diagnostics only; neither match establishes candidate causation or qualifies an attempt as candidate FAIL.

A valid FAIL obtained on any attempt is terminal FAIL because that attempt independently establishes a frozen-contract violation; preserve all earlier attempts and do not use them to infer an unproven substrate cause. A retry PASS resolves the logical invocation only when every earlier potentially candidate-induced infrastructure-invalid attempt has been affirmatively adjudicated substrate-only under §2.5; otherwise the logical invocation is NOT OBSERVED. A retry UNRESOLVED does not clear an earlier unresolved potentially candidate-induced event; if such an event remains, the logical invocation is NOT OBSERVED. No attempt overwrites or deletes another attempt's evidence.

### 2.3 PRE_RELEASE and POST_RELEASE retry rules

- **PRE_RELEASE:** retry only when independent trusted evidence establishes a predeclared retryable substrate fault before candidate source release. PRE_RELEASE failures cannot be attributed to candidate behaviour because candidate source has not been released.
- **POST_RELEASE:** a trusted substrate event after the irreversible release flag may trigger bounded re-execution only when its event class is on the frozen retry list and the trigger is recorded by trusted supervisor/host telemetry. The retry runs in a fresh environment with the identical frozen profile.
- A POST_RELEASE event positively established under §2.4 as a breach of a frozen candidate contract/resource limit is immediate cause-coded FAIL; no retry is allowed.
- A POST_RELEASE event without that direct, trusted candidate-attributable breach is INFRASTRUCTURE_FAILURE, even if its exact signature recurs, a related failure-family ID recurs, or matched controls pass. It may be retried under the trusted substrate policy, but recurrence is not a candidate outcome.
- Preserve every prior attempt. A valid FAIL obtained on a retry is terminal FAIL because the retry itself independently establishes a frozen-contract violation. A retry PASS resolves the logical invocation only if every earlier potentially candidate-induced infrastructure-invalid attempt has been affirmatively adjudicated substrate-only under §2.5; otherwise the logical invocation remains NOT OBSERVED. A retry UNRESOLVED does not resolve an earlier potentially candidate-induced event; if that earlier attribution remains unresolved, the logical invocation remains NOT OBSERVED.
- If A_max is exhausted without a valid outcome and without independent adjudication of all earlier potentially candidate-induced faults, classify NOT OBSERVED with its phase/reason. Do not coerce it to PASS, FAIL, or UNRESOLVED.

### 2.4 Direct candidate-contract breach attribution; signatures, families, and controls

**Candidate-induced FAIL is limited to a directly demonstrated breach of a frozen candidate contract.** It requires trusted supervisor/host telemetry, independently reviewable from candidate-produced content, that identifies the candidate-owned process or resource and establishes the breached frozen limit. The evidence record must include, at minimum:

1. the immutable candidate source/invocation identity and trusted process/Job Object/resource attribution;
2. the exact frozen contract-limit identifier and value, the measured value, units, and the comparison establishing the breach;
3. the trusted telemetry source, event/API/provider code, resource scope, and ordered timestamps/sequence needed to establish that the candidate-attributable resource crossed the limit;
4. the supervisor/monitor identity and integrity-protected raw evidence, with enough detail for an independent reviewer to reconstruct the attribution; and
5. the frozen resource-profile and taxonomy versions applicable to that attempt.

Eligible limits include the predeclared candidate process-count, handle-count, guest-disk/temp-growth, committed-memory, output-byte, and any separately adopted CPU or wall-time limits. For an output-byte limit, the evidence is a trusted byte counter on the candidate output channel, not the content of stdout/stderr. Candidate stdout/stderr text, candidate return text, candidate exception text, and free-text error messages are never evidence of candidate-induced substrate causation. A trusted worker's direct observation of the exact candidate return remains governed by §§3.1–3.2; it is not a substitute for resource telemetry.

A candidate-owned frozen-limit breach satisfying all five requirements is a terminal candidate **FAIL** under the frozen bounded execution contract. Assign the most specific predeclared cause code for the limit actually breached (for example, MEMORY_NOTICE_LIMIT, OUTPUT_BYTE_LIMIT, HANDLE_LIMIT, ACTIVE_PROCESS_LIMIT, GUEST_DISK_LIMIT, TEMP_GROWTH_LIMIT, WALL_TIME_LIMIT, or CPU_TIME_LIMIT if adopted). Do not retry that logical invocation. Do not replace a specific resource-limit cause code with the generic CANDIDATE_INDUCED_SUBSTRATE_FAULT code. Reserve CANDIDATE_INDUCED_SUBSTRATE_FAULT for a distinct downstream infrastructure/substrate fault only when trusted telemetry separately establishes both the candidate-attributable frozen-limit breach and the causal link from that breach to the distinct substrate fault; preserve both events and apply the frozen earliest-qualifying-event primary-cause rule. If the telemetry does not independently establish the frozen-limit breach and candidate attribution, do not assign a candidate FAIL.

**Exact failure signatures are diagnostic, not causal.** A failure signature is a versioned canonical serialization of trusted event telemetry, including the trusted failing component; operation/API or transport stage; stable event/error class and OS/provider code; affected resource/channel; PRE_RELEASE/POST_RELEASE phase; supervisor-observed state transition; and relevant measured values. It excludes candidate stdout/stderr, candidate return text, candidate exception text, candidate-selected IDs, volatile PIDs, and wall-clock timestamps. The canonicalization version and signature hash are frozen before the first manifest. An exact signature match can establish recurrence/reproducibility of the observed event only; it never establishes a candidate-contract breach or upgrades INFRASTRUCTURE_FAILURE to FAIL.

**Related non-identical events are grouped under a frozen failure-family taxonomy.** Before the first manifest, freeze a versioned structured mapping with (a) immutable failure_family_id; (b) the allowed trusted event-class/provider-code/signature-class members; (c) component, operation, resource/channel, and phase dimensions used for mapping; (d) explicit inclusion/exclusion rules for near-neighbour event classes; and (e) taxonomy version/hash. Assignment uses trusted structured fields only, never free-text messages or candidate output. The family ID is retained for reporting, recurrence description, and diagnostic review. A family match never proves candidate causation and never independently produces FAIL.

**Matched controls are substrate checks, not causal counterfactuals.** A matched trusted control is a fixed, versioned control body that does not load or execute candidate code and returns a predeclared exact result. Run it before and after the candidate attempt in the same fresh environment using the same Sandbox image, runtime, runner/worker hashes, Job Object/resource profile, output-drain path, and evidence-transport path; pin the control input and expected result. Preserve each control's raw telemetry and complete-evidence decision. Controls are validation records, not candidate attempts, solver observations, or Y rows. Passing controls show that the substrate and evidence path worked for that control workload at those checks. They do not show that candidate activity caused an intervening event; failed or incomplete controls make the control check unavailable, not candidate FAIL.

**Disposition of non-attributed POST_RELEASE events and retry outcomes:**

- A POST_RELEASE substrate event not independently attributable to a candidate frozen-contract breach remains INFRASTRUCTURE_FAILURE, irrespective of recurrence, family grouping, or control results.
- The event may trigger a bounded retry only if it is on the predeclared trusted retry list. Every retry uses the fresh-environment and identical-input/profile conditions in §2.2.
- Preserve an attempt ledger containing each attempt, raw telemetry, exact signature, family ID (if assigned), controls, retry trigger, adjudication, and final status.
- If a later retry returns PASS, that PASS resolves the logical invocation only if every earlier potentially candidate-induced infrastructure event has been affirmatively adjudicated substrate-only under §2.5. If any such event remains causally ambiguous, the logical invocation is **NOT OBSERVED**, not PASS and not candidate FAIL.
- If A_max is exhausted and no valid terminal outcome exists, or an earlier potentially candidate-induced fault remains unresolved, the logical invocation is **NOT OBSERVED**. Accept incomplete 78-row vectors rather than manufacture candidate FAILs.


### 2.5 Positive evidence required for substrate-only adjudication

A POST_RELEASE infrastructure-invalid attempt may be treated as **substrate-only** for purposes of allowing a later retry PASS to resolve the logical invocation only after an affirmative, independently reviewable determination under this subsection. The default when any element is missing or ambiguous is **NOT OBSERVED**. Absence of a candidate FAIL signal is not proof of substrate-only causation.

Only these two evidence pathways are admissible:

1. **Positive pre-start temporal proof.** Trusted, integrity-protected host/supervisor telemetry establishes that the failure occurred before the complete candidate source bytes were delivered to the worker and hash-verified, and before `candidate_start_confirmed`. The record must identify the failed trusted component and operation, show the exact source-delivery state, and establish that candidate-controlled code had no opportunity to cause the event. A POST_RELEASE flag alone does not establish that source delivery or candidate start occurred.
2. **Independently established trusted-substrate defect after start.** The exact trusted runner/worker/transport component and version are pinned; raw telemetry identifies the failing operation and trusted component; a source-level root-cause analysis identifies the defect path; and an independent reproducer on the same pinned trusted component/version reproduces the same failure with candidate source withheld or replaced by a fixed inert input. The evidence must establish that the defect and the observed failure do not depend on candidate-controlled state, output, resource use, or action. A candidate-free reproduction or source review alone is insufficient if the defect could be triggered by candidate behaviour.

For either pathway, the immutable adjudication packet must contain: the complete pre-release manifest and ordered event ledger; their integrity hashes; raw trusted telemetry and API/provider codes; exact candidate, runner, worker, runtime, Sandbox, input, and profile hashes; source-delivery and candidate-start events; the applicable resource counters and monitor-coverage proof; the event signature/family data; the root-cause argument; and all reproduction commands, source, and raw outputs where pathway 2 is used. The packet must positively establish the substrate origin; matched-control PASS, signature recurrence, family membership, non-recurrence on retry, or a missing candidate event are supporting facts only and can never satisfy the rule by themselves.

The run operator may collect and submit evidence but may not adjudicate their own attempt. GPT 1 prepares the source-pinned packet; GPT 2 independently reviews the exact packet; **Claude is the final adjudicator** and must record an explicit reasoned decision tied to the packet hash. A missing independent review or missing Claude decision leaves the event unresolved. No automated runner rule may make this causal adjudication.

If a later attempt PASSES, it resolves the logical invocation only when every earlier potentially candidate-induced infrastructure event has satisfied this §2.5 rule. Otherwise preserve all attempts and classify the logical invocation **NOT OBSERVED**. There is no discretionary exception based on a good retry result. This rule accepts incomplete 78-row vectors rather than weakening causal attribution.

## 3. Status vocabulary and attribution

The raw status vocabulary is:

| Raw status | Definition | Candidate outcome? |
|---|---|---|
| PASS | Valid candidate execution; trusted worker captures a return whose exact runtime type is built-in int (not bool or an int subclass), whose value equals the verified pinned oracle; no frozen candidate-budget limit was breached; every relevant candidate-budget detector is proven complete for the attempt; and evidence is complete | Yes |
| FAIL | A validly attributed violation of the frozen exact-int/bounded-execution contract: wrong value; malformed, unrecognized, missing, or non-exact-int candidate return; candidate exception/crash; or a directly telemetry-verified candidate-attributable breach of a frozen contract/resource limit under §2.4 | Yes |
| UNRESOLVED | Narrow supervisor/oracle adjudication ambiguity after a valid exact-int candidate result, complete evidence, and verified substrate; never a label for malformed candidate output or missing candidate evidence | No binary Y value |
| INFRASTRUCTURE_FAILURE | Trusted substrate/evidence failure prevents valid candidate adjudication; always tagged PRE_RELEASE or POST_RELEASE | No |

The release-phase field is mandatory for every INFRASTRUCTURE_FAILURE. After A_max is exhausted without a valid candidate result or §2.4 attribution, the logical invocation is NOT OBSERVED.

### 3.1 Exact-int contract and malformed candidate results

The candidate entry point must return a value whose exact runtime type is the required built-in integer type. In Python, the predicate is type(value) is int; bool is rejected even though it is a subclass of int. The trusted worker inspects the returned object directly before building its authenticated result envelope. Candidate stdout/stderr is not the return-value channel and cannot substitute for the function result.

**Candidate-execution boundary and exception attribution.** The fixed trusted worker process is inside the candidate Job Object for containment/accounting purposes, but that process identity does not determine whether an exception is candidate-originated or infrastructure-originated. The authenticated `candidate_start_confirmed` event opens a unique candidate-execution boundary immediately before the trusted worker begins candidate-source parsing/compilation/loading/import or any candidate-controlled module-level operation. The worker records the active `execution_boundary_id` and an explicit `execution_phase`: `TRUSTED_BOOTSTRAP`, `CANDIDATE_MODULE_LOAD`, `CANDIDATE_ENTRYPOINT`, or `TRUSTED_POST_EXECUTION`.

Candidate-controlled module loading includes parsing/compilation of the submitted source, import execution of candidate modules, and all top-level/module-scope candidate code. After module loading completes, the trusted worker records `candidate_module_load_completed` and `candidate_entrypoint_entered` before invoking the candidate entry point. The boundary remains open through the candidate entry-point invocation and closes only with an authenticated `candidate_execution_returned` event (normal return) or `candidate_execution_exception` event (an exception escaping candidate module/import or entry-point execution). An exception during candidate source parsing/compilation, module/import execution, or the entry point that escapes the guarded candidate invocation is **FAIL — CANDIDATE_EXCEPTION**, even though it was raised or observed in the same worker process that performed trusted bootstrap. Attribute it by the open boundary, phase, source hash and call/exception record, not by PID or Job Object membership alone.

A candidate exception event must preserve, at minimum, the boundary ID; candidate source hash; phase; trusted event sequence and monotonic timestamp; worker process instance (PID plus creation identity/retained process handle); executing thread identity; candidate module/source location or compile/import failure location; authenticated exception type and traceback/frame provenance; and the wrapper's record that the exception escaped the guarded candidate invocation. The trusted wrapper records this event before converting the exception into a result envelope. If the event cannot be durably authenticated, do not manufacture candidate FAIL from candidate-produced text; classify the affected evidence as infrastructure-invalid/NOT OBSERVED unless another independent valid FAIL exists.

An exception in trusted bootstrap before `candidate_start_confirmed`, in trusted worker result/oracle/envelope processing after `candidate_execution_returned`, or in the independent supervisor, monitor, drainer, transport or evidence-writer operation outside the guarded candidate invocation is **INFRASTRUCTURE_FAILURE**. Record the trusted component, operation, phase and fault evidence. Such infrastructure faults remain infrastructure failures even when the fixed worker process itself belongs to the candidate Job Object. Conversely, a synchronous exception escaping candidate-controlled module/import or entry-point execution while the boundary is open remains a candidate exception; it is not reclassified merely because trusted worker frames or the worker PID also appear in the traceback.

A wrong integer value is FAIL — WRONG_RESULT. A non-integer, bool, None, missing return, or otherwise non-exact-int candidate return is FAIL — INVALID_RETURN_TYPE. A malformed or unauthenticated worker result envelope, by contrast, is an infrastructure/evidence failure and must not be attributed to the candidate. A candidate exception or crash is FAIL under its corresponding cause.

Do not assign UNRESOLVED because candidate output is malformed, unrecognized, absent, or difficult to parse. If the worker, authenticated envelope, transport, or trusted evidence path fails before the candidate return can be reliably observed, classify INFRASTRUCTURE_FAILURE with phase/reason; do not impute a candidate return value.
### 3.2 Narrow supervisor-only UNRESOLVED

UNRESOLVED is reserved for a genuine adjudication conflict attributable to the trusted supervisor/oracle layer after candidate execution and evidence capture are otherwise valid. One admissible example is that two independently integrity-verified, pre-pinned authoritative oracle records for the same canonical identity disagree and no predeclared precedence/adjudication rule resolves the conflict. The candidate must have returned a valid exact-int value, runtime and evidence path must be valid, and the conflict must be recorded entirely from trusted sources.

An oracle hash mismatch, missing oracle artifact, invalid worker envelope, missing candidate result, failed monitor, failed transport, or incomplete evidence is INFRASTRUCTURE_FAILURE, not UNRESOLVED. Candidate-controlled malformed/unrecognized output is FAIL, not UNRESOLVED. The only unresolved reason code is SUPERVISOR_ADJUDICATION_AMBIGUITY; no free-form unresolved reason may be introduced after outcomes are observed.

### 3.3 Y-policy interface

Under Claude's accepted Y estimand, PASS maps to 1 and every valid FAIL—including a directly telemetry-verified candidate-attributable contract/resource-limit breach—maps to 0, with cause-code reporting. A repeated signature, failure-family match, or passing matched control never creates FAIL. UNRESOLVED and exhausted NOT OBSERVED have no binary value. Any UNRESOLVED or NOT OBSERVED among the required 78 canonical identities makes the all-78 vector incomplete. This policy remains contingent until Claude adopts the exact Stage 2 v3 and Y-policy records together; this paragraph does not create Y or authorize outcome coding.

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
| \(\Delta_{\mathrm{candidate}}\) | Frozen incremental candidate-job commit budget above the no-op baseline | Numerically fixed before fixtures/manifests |
| \(M_{\mathrm{notice}}\) | Absolute job-wide committed-memory notification threshold, \(B_{\mathrm{job},0}+\Delta_{\mathrm{candidate}}\) | JobObjectNotificationLimitInformation |
| \(M_{\mathrm{hard}}\) | Independent job-wide committed-memory hard cap; \(M_{\mathrm{hard}}>M_{\mathrm{notice}}\) | `JOB_OBJECT_LIMIT_JOB_MEMORY` |
| C_guest_limit and C_guest_0 | Measured guest commit limit and no-candidate guest commit baseline | Guest OS commit counters/API under the exact Sandbox profile |
| MemoryInMB | Sandbox VM memory setting, recorded as configuration only | Same-profile guest commit measurements; not used as a direct M_hard multiplier |
| J_increment | M_hard minus B_job,0; incremental candidate-job commit capacity | Same-profile Job Object counters and frozen hard cap |
| G_nonjob | Upper bound on non-candidate guest commit growth | Same-profile supervisor/monitor/transport stress measurements |
| S_guest | Positive guest commit reserve | Numerically fixed before memory fixtures |
| H_guest | C_guest_limit minus C_guest_0 | Guest commit measurements under the exact Sandbox profile |
| O_max | Maximum measured memory overshoot from M_notice crossing through whole-job exit | Predeclared burst/transient/latency fixture |
| U_race | Upper bound on sampling/counter/timestamp uncertainty | Frozen measurement and uncertainty procedure |
| S_race | Positive overshoot safety reserve | Numerically fixed before memory fixtures |
| Delta_overshoot | M_hard minus M_notice | Must satisfy Delta_overshoot >= O_max + U_race + S_race |
| \(B_{\mathrm{output}}\) | Combined stdout/stderr byte ceiling | Concurrent trusted drainers and streaming byte counters |
| \(P_{\max}\) | Maximum active candidate-job process count | Job Object active-process limit |
| \(D_{\mathrm{guest}}\) | Maximum candidate guest-disk growth | Guest-only quota or bounded guest volume |
| \(D_{\mathrm{temp}}\) | Maximum candidate temporary-file growth | Guest-only temp quota |
| \(H_{\max}\) | Maximum aggregate handles across candidate processes | Trusted process-tree monitoring and tested enforcement |
| \(A_{\max}\) | Maximum total attempts per logical invocation, including initial attempt | Predeclared retry ledger |

All values, units, rounding rules, query intervals, termination latencies, ancestor-chain effective values, measured guest commit margins, and profile hashes are fixed before any candidate manifest. The same profile applies across comparable candidates and inputs. No limit may be tuned per candidate, stratum, input, observed outcome, or solver family.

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

### 5.3 Effective nested-job limits (M4)

Do not apply "the most restrictive ancestor limit wins" indiscriminately to every Job Object resource. Windows specifies resource-specific inheritance for nested jobs:

- For priority class, processor affinity, job memory/commit charge, per-process user-time limit, scheduling class, and working-set minimum/maximum, the effective value is the most restrictive value in the parent-job chain.
- For other resource limits, the process inherits the applicable value from its immediate job. Do not assume an ancestor's active-process, I/O, or other limit automatically becomes the child's effective limit.
- Breakaway behaviour is also affected by the job hierarchy. Candidate configuration must not enable breakaway, and effective behaviour must be tested across the entire hierarchy.

Before release, enumerate and record the full job chain, query each accessible ancestor's relevant settings, apply the documented inheritance rule per resource, and calculate the effective value. For Job Object job memory/commit charge, declared effective M_hard cannot exceed an applicable ancestor limit. If an ancestor is more restrictive, either freeze that ancestor value as the effective profile and recompute M_notice, overshoot, and guest headroom before any manifest, or classify the environment as ineligible. Never use an unrecorded or post hoc effective limit.

**Required restrictive-parent fixture:** place a child Job Object with a deliberately less restrictive job-memory cap beneath a parent Job Object with a lower job-memory/commit-charge cap. Demonstrate that the parent constrains effective child-process commit. Preserve both configurations, effective accounting, allocation/refusal result, and termination evidence. Test the reverse ordering (parent less restrictive than child) and verify the child value is the lower effective limit. This fixture is contingent on a future reopening decision and is not authorized now.

### 5.4 Startup accounting and process-creation sequence (M1)

The integrated worker must not execute user-mode bootstrap code before assignment to the candidate Job Object. The required sequence is:

1. The trusted supervisor creates the candidate Job Object and configures frozen memory, process, no-breakaway, kill-on-job-close, and completion-port settings while the job is inactive.
2. The supervisor creates the fixed trusted worker using CreateProcessW with CREATE_SUSPENDED, a restricted token, an explicit inherited-handle allowlist, and no candidate source in its command line or environment. The initial thread remains suspended.
3. Before any worker thread resumes, assign the process to the candidate Job Object.
4. Verify membership with IsProcessInJob against the exact Job Object handle; record PID, process creation time, retained process/thread handle identity, and queried job state.
5. Start and verify the completion-port listener, stdout/stderr drainers, process/resource monitors, and evidence writer. They must be live before ResumeThread.
6. Resume the initial thread. The worker executes only trusted bootstrap inside the Job Object. It does not load, import, evaluate, or execute candidate source at this stage.
7. The worker waits for a supervisor-authenticated release message. The supervisor durably commits candidate_release_committed, pinning source/input/oracle/runtime/profile hashes, and only then releases candidate bytes through the reviewed supervisor-only channel.
8. Candidate source may be loaded only after the irreversible release event. Record candidate_start_confirmed separately.
9. Immediately before the first candidate-controlled source parsing/compilation, module load/import, module-level operation or entry-point operation, the trusted worker durably records `candidate_start_confirmed` with a unique `execution_boundary_id`, `execution_phase=CANDIDATE_MODULE_LOAD`, source hash, process-instance identity, thread identity and supervisor-correlated monotonic timestamp. This event opens the candidate-execution boundary; it is not inferred from Job Object membership or candidate output.
10. The trusted worker records `candidate_module_load_completed` and `candidate_entrypoint_entered` in order, with the boundary ID, phase and event sequence. If the submitted module fails to parse, compile or import before entry-point entry, record `candidate_execution_exception` with `execution_phase=CANDIDATE_MODULE_LOAD`; do not treat the absence of `candidate_entrypoint_entered` as a pre-start failure.
11. The guarded invocation records exactly one terminal boundary event: `candidate_execution_returned` with the direct return-object identity/type/value evidence, or `candidate_execution_exception` with the authenticated exception/traceback and phase evidence. The boundary closes at that event. Trusted worker oracle comparison, result-envelope serialization, closeout and transport processing after a normal return are `TRUSTED_POST_EXECUTION`; faults in those operations are infrastructure failures.

If assignment fails, terminate the still-suspended worker, preserve the failure, and do not resume it. If the worker executes before assignment or candidate source is available before the release event, the environment is invalid and no candidate outcome may be coded.

Process creation necessarily precedes Job Object assignment by a short suspended interval. Record the worker's private commit/working-set footprint immediately after CREATE_SUSPENDED and immediately before assignment; record Job Object accounting immediately after assignment and before ResumeThread. Do not claim that the Job Object hard cap contained the pre-assignment creation footprint. Record that footprint separately and include it in guest-wide commit-headroom accounting. Once assigned, trusted interpreter/bootstrap and candidate execution remain inside the Job Object accounting boundary. **Job Object membership is a containment fact, not an exception-origin test.** Exception attribution uses the authenticated execution phase and open/closed candidate-execution boundary defined in §§3.1 and 5.4.

### 5.5 Candidate-budget breaches versus containment refusals (all resource classes)

For every resource class, the frozen profile must distinguish (a) the **candidate contract budget** whose verified breach is a candidate outcome, from (b) a higher host/guest/Job Object **containment ceiling** whose purpose is to contain the process. They may be numerically equal only when the profile explicitly says so. Before any attempt, freeze the measured quantity, units, scope (process/job/guest/output channel), sampling/event source, boundary convention, and whether a denied request itself counts as an over-budget attempt.

Apply these rules consistently to committed memory, active processes, handles, guest disk/temp, output bytes, and any adopted CPU/wall limit:

- **Verified candidate-budget crossing:** FAIL only when trusted telemetry identifies the candidate-owned process/resource and positively establishes the frozen candidate budget was exceeded (or a request was refused at that candidate budget where the profile explicitly defines the attempted request as the breach). Record the measured/attempted value, exact limit, source, sequence, and attribution.
- **Refusal only at a higher containment ceiling:** the refusal is evidence that containment operated, not automatically a candidate FAIL. If the candidate handles the refusal and returns a correct exact-int result, the refusal alone is not FAIL. PASS is allowed only when the detector for the lower candidate budget is proven complete for that attempt and no candidate-budget breach occurred.
- **Candidate does not recover:** an uncaught candidate exception/crash, invalid result, or wrong result is FAIL under its own verified return/exception cause; do not relabel it as a resource-budget breach unless the budget breach is separately established.
- **Unknown coverage or attribution:** a failed monitor, incomplete counter, unreported PID gap, lost output evidence, or inability to distinguish a candidate budget from a containment refusal is INFRASTRUCTURE_FAILURE/NOT OBSERVED. Never infer PASS from a missing event or manufacture FAIL from a containment action.

For disk/temp and output limits, freeze whether the measured quantity is allocated/committed storage or bytes offered to the trusted output channel; the host-side meter must count attempted and accepted bytes separately where refusal/truncation is possible. For process/handle limits, record both the observed active/open count and any trusted rejected-creation event, and state prospectively whether the rejected request itself exceeds the candidate budget. This event model is mandatory for all resource classes; the memory rules in §7 are a concrete instance.

## 6. Wall time and CPU time (R3)

For each exact input \(x\), measure a correct reference solution on the same pinned runtime, Sandbox build, VM configuration, and resource-isolation path **before any candidate execution**. The reference-run count, percentile/summary method, warm-up rule, and environment fingerprint must be frozen in the profile.

Let \(t_{\mathrm{ref}}(x)\) be the predeclared reference-runtime summary. Set:

\[
T_{\mathrm{wall}}(x)=\max\{T_{\min},\gamma_T\,t_{\mathrm{ref}}(x)\},
\]

where \(T_{\min}\) and \(\gamma_T>1\) are numerically fixed before any candidate is run. No candidate timing, timeout frequency, solver family, or observed result may be used to tune \(\gamma_T\), \(T_{\min}\), or \(T_{\mathrm{wall}}\).

The irreversible `candidate_release_committed` event is not the wall-clock start and does not prove that source delivery completed or candidate code began.

The trusted worker must receive the complete candidate source bytes, verify their hash against the immutable pre-release manifest, verify the exact input/profile and required runtime state, and confirm that trusted source-delivery and evidence-transport channels are healthy. It then emits `candidate_start_confirmed` from trusted worker code immediately before the first candidate-controlled operation, including import/module-level execution. The event carries a supervisor-correlated monotonic timestamp `t_start`. The candidate wall clock starts at `t_start`.

**The normal endpoint is one event: `candidate_execution_quiescent`.** The trusted supervisor may emit it only when all of the following predicates are true:

1. The candidate Job Object is signaled and its active-process count is zero. The supervisor has retained sufficient process/job evidence to verify termination of the initial worker and every descendant admitted to the candidate Job Object, using process-instance identity rather than PID alone.
2. Candidate stdout has reached EOF, all received bytes have been durably captured, and the stdout capture hash/length has been finalized.
3. Candidate stderr has reached EOF, all received bytes have been durably captured, and the stderr capture hash/length has been finalized.
4. A complete trusted handle audit affirmatively accounts for every candidate-side write-capable handle instance for the stdout and stderr pipe objects, including inherited and duplicated copies. For each handle instance, the audit identifies the pipe-object identity, handle identity, owning process instance, and observed acquisition/duplication/closure events. At every audited state, each live candidate-side writer handle must be owned by a process positively verified as a member of the exact candidate Job Object; any writer handle not held by such a member must be affirmatively proven closed. No live outside-job writer, unknown handle, inaccessible handle, or unenumerated duplicate is permitted. Absence of contrary evidence is not proof of ownership or closure.
5. The trusted drainers, supervisor monotonic timer, event monitor, process/handle monitors, and evidence sink remained healthy and their records remained complete and integrity-valid through completion.

The `candidate_execution_quiescent` event must preserve the trusted monotonic completion timestamp for each predicate. Its `t_stop` is the latest timestamp at which any required predicate actually became true, not the later time at which a supervisor callback dequeued the event or appended it to the ledger. Record the event-observation and ledger-append timestamps separately. The measured candidate wall time is:

`T_candidate = t_stop − t_start`.

The candidate entry-point return, exception, or result-envelope creation is a separate ledger event. **None of those events alone stops the candidate clock.** A candidate descendant that remains active continues to consume wall time even after the entry point returns.

The clock also includes finalization of candidate-generated stdout/stderr while trusted drainers and the evidence path remain healthy. If the candidate process tree has terminated but trusted drainers are still actively consuming captured candidate output, the clock continues until both streams reach EOF, the capture hashes/lengths are finalized, the writer-handle audit is complete, and the normal endpoint is established.

Record aggregate job CPU time for every attempt, whether it passes, fails, times out, or becomes infrastructure-invalid. Use Job Object accounting for total user-mode plus kernel-mode time across active and terminated job processes. Record the raw counters, conversion units, and final value. If a separate CPU ceiling \(T_{\mathrm{CPU}}\) is adopted, freeze it before the manifest and give it a separate cause code; do not infer CPU-time breach from wall time.

Define the absolute candidate deadline on the same trusted supervisor-correlated monotonic clock as `t_start`:

`t_deadline = t_start + T_wall(x)`.

Preserve `t_deadline`, the scheduled deadline instant, separately from `t_deadline_observed`, the actual monotonic time at which the trusted supervisor's deadline callback/check was observed and recorded. Record the event sequence and clock-validity state for both. The deadline callback's observation time must never be substituted for the scheduled deadline.

A quiescence completion is timely exactly when `t_stop <= t_deadline`; **equality is timely**. A `candidate_execution_quiescent` event may be observed or appended after the scheduled deadline and still be timely when its trusted predicate-completion timestamps establish `t_stop <= t_deadline`. Supervisor scheduling, queueing, callback, or ledger-write delay after the predicates actually became true does not extend `t_stop` and cannot create a candidate timeout.

Assign **FAIL — WALL_TIME_LIMIT** only when trusted evidence positively establishes that at least one required candidate-execution-quiescence predicate was still false at `t_deadline`, while the candidate clock, supervisor timer, event monitor, process/handle accounting, drainers, transport, and evidence path were all valid. This must be shown by either (a) a trusted predicate-completion timestamp strictly later than `t_deadline`, or (b) a trusted state record tied to the scheduled deadline that affirmatively records a specific predicate as false. The record must identify the predicate and the candidate-attributable activity that kept it false, such as an active candidate Job Object process, a live output-writer handle positively owned by a candidate Job Object process, or candidate-generated bytes still being received/drained over healthy capture channels. A missing or late `candidate_execution_quiescent` event, by itself, is not evidence of non-quiescence. A supervisor observation made after the deadline cannot be backdated to the scheduled deadline without independent trusted timestamps proving the predicate's state at that instant. If the predicates were already true by `t_deadline`, a later supervisor callback or ledger write is not a candidate breach.

When this deadline evidence establishes non-quiescence, record a separate `wall_time_limit_determined` event with the scheduled deadline, actual determination timestamp, specific false predicate, supporting trusted evidence references, and clock-validity state. A later supervisor termination request and whole-Job-Object exit verification are separate events. Supervisor termination/cleanup time after the deadline is recorded separately and is never added to `T_candidate`.

If the event monitor, timer, trusted drainer, evidence sink, transport, process-membership proof, or output-writer-handle audit becomes invalid before a valid quiescence or timeout determination, record `candidate_clock_invalidated` with the first trusted monotonic failure timestamp and reason. If clock invalidation occurs before the timeout determination is durably recorded, classify the attempt as infrastructure-invalid/NOT OBSERVED, unless an independent valid terminal candidate outcome is already established. **Do not assign WALL_TIME_LIMIT from a later deadline observation or supervisor delay after clock invalidation.** A deadline callback arriving after invalidation cannot create a timeout FAIL.

If the Job Object reaches active-process zero but stdout or stderr does not reach EOF, continue only while the trusted drainer and evidence sink remain healthy and candidate-generated bytes are still being captured. The handle audit must positively establish the ownership/closure status of every writer handle. An unknown, inaccessible, unenumerated, or live outside-job writer handle invalidates the attempt; it is not candidate `WALL_TIME_LIMIT`. A trusted transport stall, failed drainer, or host-side evidence delay is infrastructure-invalid, not candidate timeout.

A Sandbox startup timeout, trusted worker/bootstrap delay, incomplete source delivery, source-hash failure, pre-start transport stall, supervisor timer failure, or evidence-transport/drainer/handle-audit failure is infrastructure-invalid, not candidate wall-time FAIL.
## 7. Memory policy and R7 VM headroom

### 7.1 Two separate Job Object memory controls

Use both:

1. \(M_{\mathrm{notice}}\), set through JobObjectNotificationLimitInformation. Microsoft documents that notification-limit messages are generally guaranteed to arrive at the associated completion port, **except that `JOB_OBJECT_MSG_NOTIFICATION_LIMIT` is not sent when the process that triggered the notification has not yet reported its process identifier**. Microsoft also documents that ordinary job/process memory-limit messages may be absent in this PID-reporting condition. This is a substantive detector-coverage exception, not merely a missing PID annotation; v3 must not assume that every threshold crossing generates a completion-port message. This notification does not terminate the job automatically; the trusted supervisor must act.
2. \(M_{\mathrm{hard}}\), set through `JOB_OBJECT_LIMIT_JOB_MEMORY`, with \(M_{\mathrm{hard}}>M_{\mathrm{notice}}\). It is the independent job-wide committed-memory hard cap and backstop.

The completion-port listener and any independent trusted threshold detector must be initialized and proven healthy before candidate release. When a `JOB_OBJECT_MSG_NOTIFICATION_LIMIT` event is emitted, correlate it to the candidate Job Object, query its job-memory violation details, and immediately invoke `TerminateJobObject`. The frozen design must close the PID-reporting exception through one of two routes: (a) a proved architecture invariant that makes it impossible for a candidate-controlled descendant to cross M_notice before its PID is reported; or (b) an independent, reliable trusted detector that detects every such crossing and triggers the same termination response even when the completion-port notification is suppressed. A claimed invariant must be demonstrated against the actual descendant-creation path, not inferred from normal event ordering. Record the crossing measurement, detector source/coverage, notification and query details where emitted, timestamps, process/job identity, supervisor action, termination result, and proof that every candidate process exited. If complete crossing detection cannot be established, memory-budget PASS is unavailable.

The ordinary `JOB_OBJECT_MSG_JOB_MEMORY_LIMIT` message for the hard memory cap is positive evidence when received, but Microsoft does not guarantee delivery of ordinary Job Object completion-port messages. Its absence is not evidence that no hard-cap allocation was attempted or refused.

### 7.2 Memory outcome mapping and M_hard containment (M2)

| Observed event | Proposed status | Required handling |
|---|---|---|
| Verified committed-usage breach of M_notice with trusted detector evidence (completion-port notification where emitted, or an independently validated detector covering the PID-reporting suppression case) | FAIL — MEMORY_NOTICE_LIMIT | Terminate whole job; preserve the crossing measurement, notification/query evidence if emitted, detector coverage, timing, and whole-job exit evidence |
| Hard-cap allocation is refused; candidate catches the refusal and returns a correct exact-int result | The refusal alone is not FAIL. PASS is possible only if complete M_notice detector coverage for the entire attempt is independently established and no candidate-budget crossing or other breach occurred; if detector coverage is unproved, NOT OBSERVED | Record HARD_CAP_ALLOCATION_REFUSED_HANDLED; preserve job/guest accounting, detector-coverage proof, and terminal result |
| Candidate-attributable allocation refusal at M_hard is independently linked to the authenticated uncaught terminal MemoryError from the same candidate process/attempt | FAIL — UNCAUGHT_MEMORY_ERROR | Preserve positive Job Object refusal evidence, process/attempt linkage, causal allocation-to-exception evidence, and authenticated terminal exception/exit evidence |
| Authenticated uncaught candidate MemoryError without independently established M_hard refusal linked to that exception | FAIL — CANDIDATE_EXCEPTION under the general candidate-exception rule; do not use UNCAUGHT_MEMORY_ERROR as the special cause code | Preserve authenticated exception and process/attempt attribution; record UNCAUGHT_MEMORY_ERROR_NO_LIMIT_EVENT as the memory-evidence disposition |
| Candidate later returns a wrong or invalid result after handling allocation refusal | FAIL under actual result/return cause | Preserve allocation-refusal event and terminal result |
| Trusted supervisor/monitor/capture process raises MemoryError or fails | INFRASTRUCTURE_FAILURE with phase | Never classify as candidate memory FAIL |
| VM exhaustion or Sandbox reset occurs before a directly verified candidate-owned frozen-limit breach | POST_RELEASE INFRASTRUCTURE_FAILURE if after release | Preserve as potentially informative missingness; retry only on a frozen trusted trigger; recurrence/family/control results do not convert it to candidate FAIL |

Delta_candidate is the incremental candidate-job committed-memory budget above the measured no-op job baseline. M_notice is the absolute job-wide commit threshold, defined before execution as M_notice = B_job,0 + Delta_candidate. Configure that absolute threshold through JobObjectNotificationLimitInformation. M_hard is an absolute job-wide hard cap and must satisfy M_hard > M_notice. Its notification event is the signal requiring immediate supervisor termination. M_hard is an independent Job Object committed-memory containment cap; it prevents further job commit beyond the effective hard limit but is not a reliable event detector. Ordinary JOB_OBJECT_MSG_JOB_MEMORY_LIMIT delivery is not guaranteed; absence of that message proves nothing. Do not classify a candidate as FAIL merely because M_hard refused an allocation if the candidate handles the refusal and returns a correct exact-int result with no M_notice or other contract breach. An authenticated uncaught candidate MemoryError is FAIL under the general CANDIDATE_EXCEPTION rule. Use the special UNCAUGHT_MEMORY_ERROR cause code only when trusted evidence independently establishes an M_hard allocation refusal attributed to the candidate process and exact attempt and causally links that refusal to the authenticated uncaught terminal MemoryError from that same process/attempt.

The M_notice completion-port event is a valid candidate-budget breach signal only when the triggering process has reported its PID and the event is correlated to the correct job. Because Windows suppresses JOB_OBJECT_MSG_NOTIFICATION_LIMIT when the triggering process has not yet reported its PID, a missing completion-port message cannot establish that M_notice was not crossed. A separate reliable detector or a proved architecture invariant must cover this case. A later query of JobObjectLimitViolationInformation preserves JobMemory at the time a notification was sent; it does not cause a suppressed notification to be emitted retroactively.

The memory design is eligible for candidate PASS/FAIL classification only if M3/M6 evidence establishes detection coverage for every relevant candidate-job threshold crossing, including a newly created descendant crossing M_notice before its PID has been reported. The design must either (a) prove that the triggering state cannot occur under the frozen startup/descendant-creation architecture, (b) provide an independent reliable trusted detector covering it, or (c) declare the memory detector/profile ineligible. The proof under (a) must cover every candidate descendant-creation route and show that no child can execute candidate-controlled work before the job's trusted PID/process-instance record is secured. Under (b), detector coverage must include suppressed notifications and transient crossings. If neither (a) nor (b) is established, a missing notification cannot support PASS; where the candidate's memory-budget status is consequently unknown, classify the attempt NOT OBSERVED. Do not infer FAIL from the hard-cap refusal alone.

The hard-cap refusal is a containment event above the candidate budget, not itself a candidate-budget breach. If the candidate handles that refusal and returns a correct result, the refusal alone is not FAIL; however, a PASS requires complete M_notice coverage and affirmative evidence that the candidate budget was not crossed. A separately verified M_notice crossing is FAIL even if the candidate would later handle a higher M_hard refusal. An uncaught candidate MemoryError remains FAIL under the exact-int bounded-execution contract; a supervisor/monitor MemoryError remains infrastructure-invalid.

**Normative M2 fixture:** under the exact proposed worker/runtime/profile, measure the no-op Job Object baseline, consume committed memory to a predeclared point near M_hard, then request one allocation larger than the remaining M_hard allowance. The trusted test body must catch the refusal and return a predeclared correct exact-int result. Under the same guest headroom, a matched uncapped or higher-cap control must show that the requested allocation would otherwise be satisfiable. Verify the capped job remains alive long enough to return the correct result, no M_notice event is falsely inferred from refusal, guest/job commit remains within measured bounds, and evidence is complete. Repeat with uncaught refusal. Verify FAIL — UNCAUGHT_MEMORY_ERROR only when the M_hard refusal and its causal link to the authenticated terminal exception are independently established; otherwise use FAIL — CANDIDATE_EXCEPTION. Distinguish Job Object refusal from guest/VM exhaustion; a bare MemoryError is insufficient proof of M_hard containment.

**Normative M3/M6 notification-exception fixture:** close the PID-reporting exception through one of two mutually exclusive test paths. **Path A — architecture invariant:** inspect and test the exact process-creation/descendant-launch implementation to prove that a child cannot execute candidate-controlled work or cross M_notice until its PID/process-instance record has been secured by the trusted supervisor. Exercise every allowed creation path and hostile boundary case; if any path remains unproven, Path A fails. **Path B — independent detector:** deliberately cause a new candidate-job descendant to cross M_notice before its process-ID notification is available to the completion-port listener; establish whether Windows suppresses the notification in that state; and prove that the independent trusted detector still detects the crossing and triggers termination. For Path B, include transient crossings that fall below M_notice before later sampling. If neither path proves complete threshold-crossing detection, the memory candidate-budget detector is ineligible; no candidate PASS may be inferred from notification absence. This is a future policy/fixture requirement only and authorizes no test now.

### 7.3 R7/M5: measured guest commit headroom

MemoryInMB is retained as Sandbox configuration metadata, not as the headroom proof. Do not compare it to M_hard using an assumed conversion factor. Measure guest-wide commit in bytes using a documented guest OS counter/API (for example, GetPerformanceInfo CommitLimit and CommitTotal with the returned page size) under the exact Sandbox image/configuration and full trusted supervisor/worker/monitor stack.

Define:

- C_guest_limit: conservative minimum measured guest CommitLimit, converted from pages to bytes using the returned PageSize, across all predeclared baseline and same-profile stress-fixture samples. GetPerformanceInfo reports CommitLimit as the current maximum commit without paging-file extension; it may be a soft limit when the paging file can extend. Freeze the guest paging-file policy and record its configured minimum/maximum/automatic-growth settings. Either use a fixed non-growing capacity or establish and test an explicit upper bound on any allowed growth; unbounded automatic growth is not accepted as the capacity proof. Continue sampling CommitLimit during all fixtures and require it never to fall below the frozen C_guest_limit.
- C_guest_0: maximum measured guest committed bytes across those same no-candidate baseline trials, with production supervisor, trusted worker bootstrap, event monitor, output drainers, and evidence path active.
- B_job,0: measured no-op candidate Job Object commit baseline under the same runtime/worker/profile.
- J_increment = M_hard − B_job,0: additional candidate-job commit available between the no-op baseline and frozen Job Object hard cap.
- G_nonjob: predeclared upper bound on non-candidate guest commit growth above C_guest_0, measured with the exact supervisor/monitor/transport stack under its declared stress workload.
- S_guest: positive, numerically frozen guest-commit safety reserve.

Available guest commit headroom is H_guest = C_guest_limit − C_guest_0. Require: `H_guest >= J_increment + G_nonjob + S_guest`.

All terms use the same byte units and pinned measurement code, sample frequency, baseline repetition count, and summary rule. Record raw samples, CommitLimit, CommitTotal, PageSize, page-size conversion, paging-file configuration, process/job counters, and uncertainty. Re-query CommitLimit throughout each stress fixture; if the observed limit falls below the frozen lower bound or the paging-file policy changes, the guest-headroom gate fails. The baseline includes the suspended-to-assigned worker startup footprint in §5.4; that footprint is not silently treated as candidate-job memory if committed before assignment.

The M2/M3 same-profile stress tests must demonstrate the guest retains the declared reserve while the candidate Job Object reaches its hard cap and while notification/termination runs. Any paging-file expansion counted toward capacity must be bounded by the frozen maximum and observed in the raw CommitLimit series; a soft initial CommitLimit must not be treated as a hard ceiling or silently credited with unbounded future growth. MemoryInMB remains recorded and must be sufficient for measured guest commit capacity, but its nominal value alone is not proof. If guest commit capacity/headroom cannot be measured or reconciled, the Sandbox design is ineligible.

### 7.4 M3: notification race, transient crossings, and overshoot allowance

Define Delta_overshoot = M_hard − M_notice. Measure O_max as the maximum Job Object committed-usage excess above M_notice from threshold crossing through confirmed exit of every process in the candidate job, across predeclared race/burst fixture repetitions. Define U_race as an upper bound on sampling, counter, event-timestamp, and measurement uncertainty, and S_race as a positive safety reserve frozen before testing.

Require: `Delta_overshoot >= O_max + U_race + S_race`.

Freeze the number of repetitions, allocation sizes, burst concurrency, sampling interval, detector-to-TerminateJobObject latency ceiling, and TerminateJobObject-to-whole-job-exit ceiling before testing. Include: (a) a single large allocation crossing M_notice; (b) concurrent allocation bursts immediately after detection; (c) short-lived/transient threshold crossings where current usage falls below the threshold before closeout; (d) repeated crossings in fresh Job Objects; (e) predeclared worst-case supervisor scheduling/monitor load; and (f) a newly created descendant crossing M_notice before its PID has been reported. For the final case, establish whether the completion-port notification is suppressed and prove that the independent detector or architecture invariant still detects the crossing. Correlate every emitted notification or independent crossing event to the exact job, retain it even if current usage later falls below M_notice, and measure termination.

Record memory high-water, notification receipt, first supervisor action, termination request, final-process-exit time, latency distributions/maxima, and hard-cap allocation refusals. M_hard remains the containment boundary during the race; it is not a substitute for M_notice detection. If the overshoot inequality fails, a transient crossing is missed, or a latency ceiling is exceeded, the memory design is ineligible. Hitting M_hard before the declared termination sequence completes is a failed design test, not grounds to widen the profile after candidate outcomes.

## 8. R8: terminal closure for PeakJobMemoryUsed discrepancies

`PeakJobMemoryUsed` is a diagnostic high-water counter. Microsoft defines it as the peak memory usage of all processes currently associated with the Job Object and states that the system tracks it constantly. Microsoft separately defines `JobMemoryLimit` as the committed-memory limit for the job. The `JobMemory` field in `JOBOBJECT_LIMIT_VIOLATION_INFORMATION` records committed memory at the time a notification was sent.

The cited API documentation does not establish that a commit allocation refused by `M_hard` can increase `PeakJobMemoryUsed`. It also does not establish that a peak-counter reading, without additional evidence, identifies the process, time, or cause of a threshold crossing. **Do not assume either relationship.** Any asserted relationship must be supported by version-specific, independently reviewable evidence.

For every attempt with `memory_evidence_applicability=APPLICABLE_CANDIDATE_INTERVAL`, the trusted supervisor must perform the following deterministic closeout at terminal time. Attempts positively proven not to enter the candidate-execution boundary use the separate not-applicable closeout marker defined immediately below and do not receive one of the six dispositions.

1. Verify that the event-monitor thread and completion-port association remained healthy from before release through termination.
2. Drain and preserve all queued completion/notification messages for the candidate Job Object, with their timestamps, message identifiers, and job correlation.
3. Query and preserve Job Object limit-violation information and final accounting while the Job Object remains available.
4. Query and preserve `PeakJobMemoryUsed`, the applicable current-memory measurements, configured `M_notice` and `M_hard`, process/job membership evidence, and the exact candidate terminal event.
5. Verify the queried counter's source, job handle, units, scope, lifecycle/reset state, and relationship to the frozen threshold measurements. Do not compare values merely because they are both expressed in bytes.
6. Assign exactly one terminal memory-evidence disposition:
   - `VERIFIED_NOTICE_LIMIT`;
   - `VERIFIED_HARD_LIMIT`;
   - `UNCAUGHT_MEMORY_ERROR_NO_LIMIT_EVENT`;
   - `VERIFIED_NO_MEMORY_BUDGET_BREACH`;
   - `PEAK_COUNTER_DISCREPANCY_UNRESOLVED`; or
   - `MEMORY_TELEMETRY_INVALID`.

The six values above are primary memory-evidence dispositions, not candidate status labels. Candidate status and primary cause code are separate fields governed by §§2, 3, 7 and 10. The terminal closeout must include `memory_evidence_applicability` and `primary_memory_evidence_disposition` as separate fields. `memory_evidence_applicability` is `APPLICABLE_CANDIDATE_INTERVAL` only when the trusted append-only ledger contains an authenticated `candidate_start_confirmed` event that opens the boundary defined in §§3.1 and 5.4.

Where trusted release/worker/ledger evidence positively proves the candidate-execution boundary was never entered, set `memory_evidence_applicability=NOT_APPLICABLE_NO_CANDIDATE_START` and `primary_memory_evidence_disposition` to null. This is a closeout applicability marker, **not a seventh memory-evidence disposition**. This applies to PRE_RELEASE attempts and to POST_RELEASE attempts positively shown to have failed in trusted bootstrap/source delivery before candidate start. Preserve the PRE_RELEASE/POST_RELEASE phase and the actual infrastructure/bootstrap failure separately. Do not assign `MEMORY_TELEMETRY_INVALID` merely because no candidate memory interval existed.

A missing `candidate_start_confirmed` marker alone is not proof that the boundary was never entered. If the marker is absent and trusted evidence does not affirmatively prove that candidate-controlled loading/invocation never began, set `memory_evidence_applicability=START_BOUNDARY_UNPROVEN`, assign `MEMORY_TELEMETRY_INVALID` as the conservative primary disposition, and close the memory-budget question NOT OBSERVED. Do not use the not-applicable marker to conceal missing or broken start evidence.

Candidate execution that reaches `candidate_start_confirmed` is applicable even if candidate module parsing/import fails before entry-point entry. Such failures are adjudicated under §§3.1 and 8.G, not treated as pre-start attempts.

Assign exactly one primary disposition for each applicable candidate interval. Preserve all additional positive/negative evidence flags, concurrent events, counter anomalies, coverage results and evidence-integrity issues in `concurrent_memory_evidence_flags`, the append-only ledger and terminal closeout. A primary disposition must not discard a separately verified event or silently reconcile an unresolved discrepancy. A memory-evidence disposition does not by itself establish PASS or supersede an independently established candidate FAIL.

**A. Verified candidate-budget crossing**

Use `VERIFIED_NOTICE_LIMIT` only when trusted evidence establishes a candidate-owned crossing of the frozen `M_notice` budget, with the process/job attribution and measurement requirements in §§2.4 and 7 satisfied. A completion-port event is one possible evidence source. An independently validated detector covering the PID-reporting suppression case is another. Preserve transient crossings even where later usage falls below the threshold.

The resulting status is **FAIL — MEMORY_NOTICE_LIMIT**. This FAIL stands even if a concurrent `PeakJobMemoryUsed` discrepancy exists: the independently verified candidate-budget crossing is the controlling evidence.

**B. Higher containment-ceiling refusal**

A positively established allocation refusal at `M_hard` is a containment event. It is not, by itself, a candidate-budget breach. Preserve the refusal evidence and apply §7.2.

Whenever trusted evidence positively establishes a candidate-owned allocation refusal at the frozen `M_hard` ceiling, assign `VERIFIED_HARD_LIMIT` unless a separately verified `M_notice` crossing takes precedence under §8.A. This records the refusal whether or not the candidate handled it and whether or not complete `M_notice` detector coverage is available. It does not establish that `M_notice` was not crossed. A candidate that handles the refusal and returns the correct exact-int result is not FAIL solely because of that refusal. PASS remains possible only when the complete `M_notice` detector-coverage requirement in §7 is satisfied and affirmative evidence establishes that no candidate-budget breach or other contract breach occurred. If the refusal is verified but coverage/no-crossing evidence is incomplete, the memory-budget outcome is **NOT OBSERVED**, while the known refusal remains recorded as `VERIFIED_HARD_LIMIT`. If the refusal is causally linked to an authenticated uncaught terminal candidate `MemoryError` from the same process/attempt, apply §8.G and §7.2. Preserve any concurrent peak-counter discrepancy separately; `VERIFIED_HARD_LIMIT` does not reconcile it or authorize PASS.

Do not infer an `M_notice` event from an `M_hard` refusal.

**C. Verified clean memory outcome: no memory event and no budget breach**

Assign `VERIFIED_NO_MEMORY_BUDGET_BREACH` only when the attempt has no memory event, no unresolved counter discrepancy, and affirmative evidence establishes both complete detector coverage and no crossing of the frozen `M_notice` budget over the full candidate interval. For this disposition, “no memory event” explicitly means: no verified `M_notice` crossing; no `M_hard` allocation refusal; no uncaught candidate `MemoryError`; no VM/guest commit exhaustion or Sandbox reset attributable to memory; no other candidate memory-limit/refusal event; no unresolved `PeakJobMemoryUsed` discrepancy; and no invalid or incomplete memory telemetry.

The evidence packet must establish all six conditions:

1. The attempt used and satisfied one complete PID-reporting-exception closure route in §7: either Path A's proved architecture invariant, covering every allowed descendant-creation route and preventing candidate-controlled work before trusted PID/process-instance registration, or Path B's independently validated trusted detector covering suppressed notifications and transient crossings.
2. The completion-port listener and any required independent detector were initialized before candidate start and remained healthy, continuously active, correctly correlated to the candidate Job Object, and free of an unobserved interval through termination. Preserve positive monitor-health and continuity evidence, not only a final healthy-state flag.
3. The detector-coverage record positively attests that the full interval was covered. Under Path A, preserve the exact invariant proof together with healthy notification monitoring and the complete drained notification queue. Under Path B, preserve the independent detector's affirmative no-crossing result, its full-interval coverage/continuity evidence, and its samples or equivalent auditable record, including coverage of transient crossings.
4. All queued notifications are drained after candidate-job termination; final Job Object limit-violation queries and accounting, process membership, event correlation and evidence integrity are valid and correlated to the frozen profile.
5. `PeakJobMemoryUsed` and applicable current-memory measurements have valid source, exact Job Object/handle correlation, units, scope, lifecycle/reset state, timestamp/interval and comparability to the frozen thresholds. The peak measurement is explicitly retained and evaluated; a missing, invalid, incomparable or unexplained above-threshold measurement cannot be treated as a clean result.
6. The combined evidence affirmatively establishes no `M_notice` crossing and no other memory event listed above. The no-crossing conclusion must be positive and full-interval; no part of it may be inferred solely from event absence.

**Absence of a notification, an empty queue, a healthy monitor-thread flag, or a successful final query alone is not affirmative no-crossing evidence.** If any coverage predicate or positive no-crossing attestation is missing, do not assign this disposition and do not classify the memory component as PASS.

This disposition establishes only the memory component's verified no-breach result. Candidate PASS still requires a correct exact-int result and every other applicable PASS condition in §§2, 6, 7, and 9.

**D. Peak counter above M_notice, with no corresponding event**

If `PeakJobMemoryUsed` exceeds `M_notice` but no corresponding notification or independently detected crossing is available, record `PEAK_COUNTER_DISCREPANCY_UNRESOLVED` unless positive independent evidence resolves the discrepancy. If a higher-priority event disposition such as `VERIFIED_NOTICE_LIMIT` or `VERIFIED_HARD_LIMIT` is assigned, retain the peak discrepancy as a separate concurrent unresolved-evidence flag in the ledger and terminal closeout; do not discard it or use the primary event disposition to imply that no crossing occurred.

The attempt is **NOT OBSERVED** where this unresolved discrepancy leaves the memory-budget status unknown. A healthy monitor thread, drained queue, and successful query do not, by themselves, explain why the peak counter exceeds the configured threshold. The absence of a notification cannot resolve the discrepancy because §7 documents the PID-reporting suppression condition.

The discrepancy may be reconciled as non-candidate evidence only if a positive, independently reviewable record establishes the specific explanation—for example, that the measurement is not comparable to the frozen threshold, that the queried object is not the candidate Job Object, or that the measured peak belongs to a positively identified pre-candidate trusted operation. An assumed refused-allocation explanation is inadmissible.

A reconciled peak counter does not waive §7's complete detector-coverage requirement. It cannot independently authorize PASS.

**E. Invalid or incomplete telemetry**

If counter validity, job correlation, monitor health, queue draining, query validity, process attribution, measurement source/scope/units/lifecycle, or evidence integrity cannot be established, assign `MEMORY_TELEMETRY_INVALID` unless a higher-priority independently verified memory event has already been assigned. Preserve the exact failed predicate and its evidence. An invalid or incomplete telemetry state makes the affected memory-budget status NOT OBSERVED; it cannot authorize PASS. A separately established candidate FAIL remains governed by §8.G and is not erased by unrelated memory telemetry failure.

**F. No retrospective status manufacture**

Do not convert a counter discrepancy into candidate FAIL without the direct candidate-attributable breach evidence required by §2.4. Do not convert an unresolved discrepancy or incomplete detector coverage into PASS because the candidate returned a correct result. Do not use `UNCAUGHT_MEMORY_ERROR_NO_LIMIT_EVENT` as the special `UNCAUGHT_MEMORY_ERROR` cause code without the independent `M_hard` refusal and causal-link proof required by §§7.2 and 8.G. Preserve raw counter values, query results, event records, evidence-integrity results, concurrent evidence flags, and the reason for the disposition.

**G. Explicit precedence when a peak discrepancy coexists with candidate FAIL evidence**

The primary memory-evidence disposition, candidate status, and primary cause code are separate fields. Apply these rules:

1. A trusted `VERIFIED_NOTICE_LIMIT` finding establishes a candidate-budget breach and remains **FAIL — MEMORY_NOTICE_LIMIT**, regardless of a concurrent peak-counter discrepancy or higher-ceiling refusal.
2. Use **FAIL — UNCAUGHT_MEMORY_ERROR** only when all of the following are independently established for the same attempt: (a) a specific allocation was refused at the frozen `M_hard` ceiling rather than by VM/guest exhaustion; (b) trusted telemetry attributes that refusal to a uniquely identified process instance in the exact candidate Job Object and attempt; and (c) the authenticated `candidate_execution_exception` event, recorded while the candidate-execution boundary is open, establishes that this refused allocation caused the uncaught `MemoryError` in that same process instance. If the exception is authenticated and escapes candidate-controlled module/import or entry-point execution but any of these `M_hard` causal-proof elements is absent, classify it under the general **FAIL — CANDIDATE_EXCEPTION** rule in §3.1; do not use the special `UNCAUGHT_MEMORY_ERROR` cause code. Candidate-produced text alone is never sufficient.
3. An exception in trusted bootstrap before `candidate_start_confirmed`, in trusted worker result/oracle/envelope processing after `candidate_execution_returned`, or in the independent supervisor, monitor, drainer, capture, transport or evidence-writer operation outside the guarded candidate invocation is **INFRASTRUCTURE_FAILURE**, never candidate FAIL. The trusted worker's membership in the candidate Job Object does not convert its bootstrap/post-execution fault into candidate behaviour. Conversely, an exception escaping candidate-controlled module/import or entry-point execution while the boundary is open remains candidate `CANDIDATE_EXCEPTION`, even when the same worker process raises or observes it.
4. An unresolved `PeakJobMemoryUsed` discrepancy does not by itself erase or downgrade an independently established candidate exception FAIL. The candidate FAIL stands when the `candidate_execution_exception` event is authenticated, identifies the open execution boundary and candidate source hash/phase, is linked to the exact candidate process instance and attempt, is correctly sequenced in an integrity-valid event ledger, and is durably finalized through the trusted evidence path.
5. The candidate-exception evidence is considered invalidated only when trusted evidence positively establishes at least one of these closed predicates:
   - the authenticated terminal exception record or its integrity/authentication check is missing, invalid, or fails verification;
   - the process instance or executing thread recorded at the exception boundary cannot be uniquely identified or its retained process/thread identity evidence conflicts;
   - the recorded exception event cannot be linked to the authenticated candidate-execution boundary, candidate source hash, exact candidate Job Object and logical attempt;
   - the append-only event ledger has a broken integrity chain or a demonstrable ordering contradiction affecting `candidate_start_confirmed`, `candidate_execution_exception`, process-exit, boundary-close or attempt-linkage events; or
   - the trusted worker, terminal-envelope creation, evidence writer, or evidence transport failed before the terminal exception record was durably authenticated/finalized, making that record unreliable.
6. A peak discrepancy, a high `PeakJobMemoryUsed` value, incomplete `M_notice` detector coverage, or disagreement between memory measurements alone does not satisfy any invalidation predicate in item 5. If none of those five predicates is positively established, an independently authenticated and attributed candidate-exception FAIL stands; retain the unresolved memory discrepancy separately and do not let it alter the candidate outcome.
7. If one of the five invalidation predicates is positively established, the affected exception record is not an independently established candidate FAIL. Unless another independent valid candidate FAIL path exists, classify the affected outcome **NOT OBSERVED**, while retaining the memory-evidence disposition and invalidation reason. A separately verified candidate FAIL path continues to stand.
8. A raw or unattributed `MemoryError` must not be used to override unresolved memory evidence or manufacture candidate FAIL. No candidate-produced exception text is a substitute for trusted process/exit and authenticated exception evidence.


**H. Complete primary-disposition precedence and outcome table (B1)**

Apply this table only when `memory_evidence_applicability=APPLICABLE_CANDIDATE_INTERVAL`. First evaluate each condition using the positive-evidence criteria in §§8.A–G. Select the primary disposition from the **first matching row** in the order shown. This is a deterministic precedence rule across all combinations of the six dispositions, covering all 2^5 presence/absence combinations of the five non-clean evidence conditions, with the sixth clean disposition as the mutually exclusive residual: a lower-priority condition never replaces the first matching primary disposition, but every additional verified or unresolved condition is retained in `concurrent_memory_evidence_flags` and the raw event ledger. The table therefore covers all co-occurrences, including combinations of three or more conditions; no combination is resolved by discretion.

| Priority | Positive evidence condition | Primary memory-evidence disposition | Candidate outcome if no other independent candidate outcome applies | Memory-budget interpretation and mandatory concurrent evidence |
|---:|---|---|---|---|
| 1 | A candidate-owned `M_notice` crossing is independently verified under §8.A. | `VERIFIED_NOTICE_LIMIT` | **FAIL — MEMORY_NOTICE_LIMIT**. If another independently verified FAIL event occurred earlier, §10 determines primary cause; the `M_notice` FAIL remains recorded. | Retain verified `M_hard` refusal, authenticated candidate exception, peak discrepancy, telemetry/coverage invalidity and all other event flags. A peak discrepancy or unrelated telemetry defect cannot erase an independently verified crossing; if the defect actually invalidates the crossing evidence, the crossing is not a verified condition and row 1 does not apply. |
| 2 | No verified `M_notice` crossing; a candidate-owned allocation refusal at `M_hard` is independently verified under §8.B. | `VERIFIED_HARD_LIMIT` | If the refusal is causally linked to an authenticated `candidate_execution_exception` from the same candidate process/attempt, **FAIL — UNCAUGHT_MEMORY_ERROR**. If a candidate exception is authenticated but not causally linked to that refusal, **FAIL — CANDIDATE_EXCEPTION**. Without another independently established FAIL, PASS is possible only with complete `M_notice` coverage and affirmative no-crossing evidence; otherwise **NOT OBSERVED**. | Retain any `UNCAUGHT_MEMORY_ERROR_NO_LIMIT_EVENT` condition, peak discrepancy, incomplete/invalid telemetry, detector-coverage result, and other candidate FAIL events. A co-occurring valid peak discrepancy or relevant incomplete coverage makes the memory-budget/no-crossing question NOT OBSERVED even though the refusal remains VERIFIED_HARD_LIMIT. The refusal alone never proves no `M_notice` crossing or PASS. |
| 3 | No verified `M_notice` crossing or `M_hard` refusal; a valid/comparable `PeakJobMemoryUsed` measurement exceeds `M_notice` without a corresponding event and no positive reconciliation exists (§8.D). | `PEAK_COUNTER_DISCREPANCY_UNRESOLVED` | **NOT OBSERVED** unless an independent valid candidate FAIL exists; an authenticated candidate exception escaping the boundary remains **FAIL — CANDIDATE_EXCEPTION** under §3.1/§8.G. | Retain an authenticated candidate MemoryError without proven `M_hard` causal refusal as both a candidate-exception event and the non-primary `UNCAUGHT_MEMORY_ERROR_NO_LIMIT_EVENT` concurrent evidence flag, along with incomplete/invalid telemetry and any other concurrent event. The peak discrepancy leaves memory-budget status NOT OBSERVED; it does not erase an independent candidate exception FAIL. |
| 4 | No verified `M_notice` crossing, no verified `M_hard` refusal, and no valid unexplained peak discrepancy; required memory telemetry, counter validation, monitor/queue evidence or full-interval detector coverage is invalid/incomplete under §8.E. | `MEMORY_TELEMETRY_INVALID` | **NOT OBSERVED** unless an independent valid candidate FAIL exists. An authenticated exception event that remains valid under §8.G remains **FAIL — CANDIDATE_EXCEPTION** despite unrelated memory-telemetry invalidity. | Retain any authenticated candidate exception without proven `M_hard` causal refusal, including `UNCAUGHT_MEMORY_ERROR_NO_LIMIT_EVENT` as a non-primary concurrent evidence flag; preserve raw peak observation/invalidity, failed monitor/query/queue/detector predicates and other event flags. If the invalidity positively satisfies a §8.G exception-evidence invalidation predicate, the affected exception is not an independent FAIL and the outcome is NOT OBSERVED unless another valid FAIL exists. |
| 5 | No verified `M_notice` crossing, no verified `M_hard` refusal, no valid unexplained peak discrepancy, and no telemetry/coverage invalidity; an authenticated uncaught `MemoryError` escapes candidate module/import or entry-point execution, but no `M_hard` refusal is causally established. | `UNCAUGHT_MEMORY_ERROR_NO_LIMIT_EVENT` | **FAIL — CANDIDATE_EXCEPTION**. Do not use the special `UNCAUGHT_MEMORY_ERROR` cause code. | Retain the authenticated boundary exception, source/phase/process/thread evidence, and any non-memory candidate FAIL events. The absence of an `M_hard` refusal is not proof that a memory limit was breached; the exception is classified under the general candidate-exception rule. |
| 6 | None of rows 1–5 applies; all six affirmative clean-evidence conditions in §8.C are satisfied, and no memory event or unresolved discrepancy exists. | `VERIFIED_NO_MEMORY_BUDGET_BREACH` | The memory component has a verified no-breach result. Overall **PASS** is possible only if the exact-int result and every other PASS condition are satisfied; any independent candidate FAIL still controls. | Retain all non-memory candidate outcomes and any unrelated infrastructure events. This disposition does not itself assign overall PASS. |

**Required interpretation for overlapping conditions:**

- `VERIFIED_NOTICE_LIMIT` takes primary precedence over every other disposition. Preserve all other verified events/invalidity flags; candidate status remains FAIL.
- In the absence of a verified notice crossing, `VERIFIED_HARD_LIMIT` takes primary precedence over peak discrepancy, telemetry invalidity and an uncaught MemoryError disposition. Preserve those co-occurrences. The known refusal does not settle `M_notice` no-crossing; if a valid peak discrepancy or relevant incomplete coverage remains, the memory-budget question is NOT OBSERVED.
- In the absence of verified notice/hard refusals, a valid unexplained above-threshold peak discrepancy takes precedence over telemetry-invalid and `UNCAUGHT_MEMORY_ERROR_NO_LIMIT_EVENT` as the primary disposition. Thus an authenticated candidate MemoryError plus an unexplained valid peak above `M_notice` maps to primary `PEAK_COUNTER_DISCREPANCY_UNRESOLVED`, while the candidate outcome remains FAIL — `CANDIDATE_EXCEPTION` and the exception is retained as concurrent evidence.
- In the absence of verified notice/hard refusals and a valid peak discrepancy, invalid/incomplete telemetry takes precedence over `UNCAUGHT_MEMORY_ERROR_NO_LIMIT_EVENT`. An independently authenticated candidate exception still remains FAIL — `CANDIDATE_EXCEPTION`, unless one of the closed evidence-invalidation predicates in §8.G is positively established.
- `VERIFIED_NO_MEMORY_BUDGET_BREACH` is available only as the final row; it cannot coexist with any other one of the five event/uncertainty conditions because §8.C explicitly excludes them.
- A verified `M_notice` or other independently valid candidate FAIL is never downgraded by a lower-priority memory-evidence disposition. Where no independent candidate FAIL exists, a peak discrepancy, invalid/incomplete telemetry, or unresolved start boundary produces NOT OBSERVED rather than PASS.

There is no indefinite pending state. Unresolved memory evidence closes as **NOT OBSERVED**; it is not silently discarded or reconciled by assumption.
## 9. Output capture, process/storage limits, and R4 containment

### 9.1 Candidate output remains blocked pending a supervisor-only transport

No writable host-mapped folder may be visible to candidate code. Windows Sandbox documentation warns that writable mapped folders persist after Sandbox disposal and can be compromised or affect the host. The trusted-control fixture's temporary writable report mapping is not a candidate-output solution.

The accepted future design must keep the host evidence sink on the host side, inaccessible to candidate code, and return only a supervisor-authenticated record through a reviewed transport. Do not assume a named pipe, shared memory, mapping, clipboard, network endpoint, or other channel is safe without a threat analysis and hostile testing.

### 9.2 Raw stdout/stderr and output ceiling

The trusted host supervisor captures stdout and stderr concurrently from process start as separate raw byte streams. It must drain both streams to prevent pipe deadlock; preserve bytes without newline conversion, decoding/re-encoding, trimming, or normalization; and compute streaming hashes and byte counts.

At \(B_{\mathrm{output}}\), record the exact first-over-limit event, stream, cumulative bytes, monotonic timestamp, and termination action. Terminate the entire candidate job. If the capture path remains valid and proves the candidate crossed the frozen output ceiling, classify FAIL — `OUTPUT_BYTE_LIMIT`. Preserve the captured prefix, total byte count/hash accounting, and explicit truncation state. A truncated stream must never be represented as complete.

If the pipe reader, supervisor, host evidence sink, or transport fails before a candidate output-limit event is established, classify INFRASTRUCTURE_FAILURE with phase. A missing stream is not an empty stream and must not be interpreted as candidate success or failure.

### 9.3 Candidate process, guest disk/temp, and handle ceilings (R2)

- Enforce \(P_{\max}\) with the active-process Job Object limit; preserve denied child-creation and process-limit events.
- Place all candidate scratch and temporary files on a bounded guest-only filesystem/volume with \(D_{\mathrm{guest}}\) and \(D_{\mathrm{temp}}\) ceilings. Do not use a writable host mapping to implement these limits.
- Monitor aggregate candidate-process handles against \(H_{\max}\) using a trusted mechanism that covers every process in the Job Object. If the handle count cannot be reliably observed and enforced across the full process tree, execution is unavailable.
- Record each cap, enforcement event, attempted/observed value, monitor identity, and termination result. Verified candidate-attributable limit breaches are FAIL with a stable cause code; host-side storage failure, monitor failure, or loss of evidence transport is INFRASTRUCTURE_FAILURE.

Candidate code cannot enumerate, read, create, overwrite, truncate, rename, replace, or delete host evidence files or supervisor control objects. The trusted supervisor, event monitor, drainers, evidence writer, and oracle scorer remain outside the candidate Job Object. The Job Object handle is not inherited by or exposed to the candidate; it is created with `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`, and the trusted supervisor owns the last handle. If the supervisor dies, closing that last handle must terminate remaining candidate processes.

### 9.4 Required adversarial transport/resource fixtures

Use the exact candidate Sandbox configuration and test, at minimum: host-path discovery; attempted read/write/overwrite/delete/rename of evidence canaries; replayed/stale/mismatched nonces; simultaneous stdout/stderr floods; exact and one-byte-over output; candidate guest-disk and temp growth; active-process ceiling; handle growth; supervisor/monitor failure; disk full; closed pipes; partial writes; abrupt guest termination; and preservation of partial artifacts.

### 9.5 Win32_Process.Create and unassigned-child denial (M6)

Windows documents that children created through WMI Win32_Process.Create are not automatically associated with the caller's Job Object. No-breakaway settings do not close this distinct creation path. The candidate token must therefore be unable to invoke Win32_Process.Create or an equivalent WMI process-creation method. Apply and record restricted-token and WMI namespace/provider access controls; do not rely on candidate cooperation or PID polling to recover an escaped process after creation.

The hostile fixture must attempt Win32_Process.Create under the exact candidate token and demonstrate denial before any child executes. It must also test ordinary CreateProcess descendants, no-breakaway behaviour, and attempted child-job/breakaway behaviour. If WMI creation succeeds, any process is created outside the candidate Job Object, or denial cannot be proved for the production token/profile, the runner is ineligible and no candidate outcome may be coded.

### 9.6 PID and process-history reporting limits (M6)

Do not treat Job Object process-created/exit completion-port messages as a complete PID history. Microsoft does not guarantee ordinary completion-port messages generally; the notification-limit message guarantee does not extend to every process notification. A Job Object process-ID-list query is a current-process snapshot, not a historical inventory; short-lived descendants may exit between snapshots. PIDs may be reused, so every observed PID must be paired with process creation time and, where possible, a retained process handle or other stable process-instance identity.

Use Job Object membership and kernel-enforced active-process limits as containment controls; use aggregate Job Object accounting for total/active/terminated counts; use IsProcessInJob for each actually observed process identity; and retain process-list snapshots at predeclared points. PID-event records are supplementary observations. The evidence must state that an absent PID message or snapshot entry is not proof that no descendant existed. The M1 startup sequence prevents a descendant from running before the initial worker is assigned; the Win32_Process.Create denial gate closes the documented non-inheriting creation path. If another uncontained creation path is found, stop the design review rather than fill the PID gap with an unsupported completeness claim.

The threat model is ordinary-privilege user-mode behaviour. The tests must prove isolation of host evidence and full candidate-job resource accounting; they do not establish resistance to kernel exploitation.

## 10. R5 cause-code schema and stratum reporting

Every FAIL record must carry one immutable `primary_cause_code` and a list of any additional verified concurrent event codes. Cause-code values are closed and versioned before the manifest.

Proposed primary codes:

- `WRONG_RESULT`;
- `INVALID_RETURN_TYPE`;
- `CANDIDATE_INDUCED_SUBSTRATE_FAULT`;
- `CANDIDATE_EXCEPTION`;
- `CANDIDATE_CRASH`;
- `WALL_TIME_LIMIT`;
- `MEMORY_NOTICE_LIMIT`;
- `UNCAUGHT_MEMORY_ERROR` (only with independently verified `M_hard` refusal and causal-link evidence required by §§7.2 and 8.G; otherwise use `CANDIDATE_EXCEPTION`);
- `OUTPUT_BYTE_LIMIT`;
- `ACTIVE_PROCESS_LIMIT`;
- `GUEST_DISK_LIMIT`;
- `TEMP_GROWTH_LIMIT`;
- `HANDLE_LIMIT`;
- `CPU_TIME_LIMIT` only if a CPU ceiling is separately adopted.

Infrastructure failures use separate phase/reason fields and never receive a candidate FAIL cause code merely because a signature recurs, a failure-family ID matches, or controls pass. A distinct candidate-induced substrate FAIL requires trusted telemetry to establish a frozen candidate contract-limit breach and its causal link to the distinct substrate fault. Where the observed event is itself a specific resource-limit breach, use that specific cause code rather than CANDIDATE_INDUCED_SUBSTRATE_FAULT. A refusal at a containment ceiling above the candidate budget, handled with a correct result, is a non-failure evidence event, not a primary FAIL cause; it can support PASS only when the corresponding candidate-budget detector is proven complete and no budget crossing occurred. A refused operation at the candidate budget itself is a FAIL only when trusted telemetry establishes that the frozen contract defines the attempted request as an over-limit breach. If detector coverage or attribution is incomplete, use INFRASTRUCTURE_FAILURE/NOT OBSERVED, never an inferred FAIL or PASS. UNRESOLVED uses the single predeclared reason SUPERVISOR_ADJUDICATION_AMBIGUITY and is not a FAIL cause.

When more than one event occurs, the earliest verified event that independently satisfies the frozen FAIL definition is the primary cause; preserve all concurrent events. If the event ordering cannot be resolved, use `MULTIPLE_SIMULTANEOUS_CAUSES` as primary and retain the complete event set. Do not select a cause based on which produces a more favourable concentration or outcome result.

### 10.1 Mandatory cause composition

For each candidate/version, report:

- **Diagnostic bank:** D1–D8, the raw N=64 record-level basis, with counts by primary FAIL cause, UNRESOLVED, PRE_RELEASE infrastructure, POST_RELEASE infrastructure, permitted retries/recoveries, and complete/incomplete vector status.
- **Held-out bank:** H1–H8, raw-presentation status/cause counts and canonical-identity status counts, with POST_RELEASE infrastructure rates and retry/recovery rates.
- **Both:** report denominators, unique logical invocations, attempts, candidate-release counts, and cause-code composition. Attempts must not be counted as additional solver/input observations.

For the diagnostic vector, all cause-coded candidate FAILs enter \(f_j\); valid candidate UNRESOLVED outcomes enter \(u_j\); infrastructure failures enter neither. If any required diagnostic record remains infrastructure-invalid after the permitted retry policy, the diagnostic vector is incomplete and \(C_D\) is not computed for that version. Do not treat an infrastructure-invalid record as zero failures.

For cause composition, report mutually exclusive primary-cause counts and separate non-exclusive concurrent-event counts. This prevents a record with two simultaneous events from being counted twice in the primary-cause denominator.

## 11. Required per-attempt evidence records

The evidence chain has three distinct records. No record may contain values that do not yet exist at the time that record is written. The host-side evidence sink is outside candidate-writable storage and is not writable by the candidate or worker.

### 11.1 Immutable pre-release invocation/attempt manifest

Before any candidate source bytes are released to the worker, atomically write and durably finalize an immutable manifest containing only predeclared or already-known values:

- study/run ID, logical invocation ID, attempt ID/index, A_max, nonce, and initial phase PRE_RELEASE;
- candidate source bytes/hash and source-extraction disposition (the bytes may remain host-side until release); exact input bytes/hash, input ID, stratum, canonical ID or diagnostic record ID, and source presentation role;
- oracle ID/hash/version and trusted verification status; oracle value is never exposed to candidate code;
- runner/worker/evaluator/interpreter/runtime hashes and exact environment fingerprint;
- Sandbox configuration; the planned CREATE_SUSPENDED / AssignProcessToJobObject / ResumeThread sequence; pre-assignment worker-footprint measurement method; IsProcessInJob verification method; and the configured Job Object hierarchy/limit values, including parent/nested-job limits;
- all frozen profile values and measurement rules: T_wall(x), reference-solution timing records, CPU ceiling if adopted, B_job,0, M_notice, M_hard, C_guest_limit, C_guest_0, J_increment, G_nonjob, S_guest, O_max, U_race, S_race, Delta_overshoot, MemoryInMB configuration, B_output, P_max, D_guest, D_temp, H_max, and every other resource ceiling;
- predeclared matched-control IDs, control source/input/oracle hashes, control order, and control protocol (not their future results);
- failure-signature canonicalization version, failure-family taxonomy version/hash, retry-trigger taxonomy, and adjudication-policy version/hash.

The pre-release manifest records no POST_RELEASE state, release event, future control result, runtime counter, notification, candidate output, candidate result, exit/termination result, final status, or final artifact hash. Compute its immutable content hash before release.

### 11.2 Append-only ordered runtime event ledger

A separate host-owned event ledger begins before release and records every actual event in order, including:

- worker creation, CREATE_SUSPENDED state, pre-assignment footprint, Job Object assignment, IsProcessInJob proof, listener/drainer/monitor readiness, ResumeThread, and authenticated bootstrap readiness;
- the irreversible `candidate_release_committed` event, referencing the pre-release manifest hash, immediately before candidate source delivery is enabled;
- source-delivery start, byte count, completion, worker-side source-hash verification and transport health; authenticated `candidate_start_confirmed` timestamp/event sequence and unique `execution_boundary_id`; ordered `execution_phase` transitions (`TRUSTED_BOOTSTRAP`, `CANDIDATE_MODULE_LOAD`, `CANDIDATE_ENTRYPOINT`, `TRUSTED_POST_EXECUTION`); `candidate_module_load_completed` and `candidate_entrypoint_entered` events; exactly one `candidate_execution_returned` or `candidate_execution_exception` boundary-close event; for exceptions, preserve phase, candidate source hash, process/thread identity, traceback/frame provenance, exception authentication and wrapper call-boundary evidence; candidate Job Object signaled/active-process-zero timestamp; stdout/stderr EOF timestamps, captured byte counts, hashes, and finalization results;
- a complete append-only candidate stdout/stderr writer-handle audit: pipe-object identity; every observed writer-handle identity; owning process instance (PID plus creation identity/retained process handle); inheritance/duplication/acquisition/closure events and timestamps; exact candidate-Job-Object membership proof for every live owner; affirmative closure evidence for each writer handle not owned by a candidate-job process; and explicit audit completeness/unknown-handle status;
- matched-control start/finish events and raw results/evidence references;
- every completion-port/notification event, any PID/process-instance data supplied, message ID, completion key, QueryInformationJobObject result, monotonic receipt time, and supervisor action; also record independent detector samples/events and their coverage status;
- process creation/exit observations, retained handles, process-list snapshots, job membership checks, aggregate process counts, guest disk/temp/handle/output measurements, and every cap/refusal/limit event;
- stdout/stderr byte streams or explicitly capped prefixes, byte counts, hashes, full/truncated/capture-failed state, drainer health, and capture timestamps;
- memory-evidence applicability determination, the one primary memory-evidence disposition when applicable, every `concurrent_memory_evidence_flag`, and positive evidence supporting any not-applicable/no-start marker; CPU start/end counters and units; frozen `T_wall(x)`; `t_start`; computed scheduled `t_deadline`; actual `t_deadline_observed`; separate event-observation and ledger-append timestamps for `candidate_execution_quiescent`; predicate-completion timestamps and derived `t_stop`; `wall_deadline_reached` with scheduled/observed timestamps and clock-validity state; any `wall_time_limit_determined` event with the exact false predicate and trusted evidence references; `candidate_clock_invalidated` timestamp/reason when applicable; whole-job termination request and verified-exit timestamps; post-deadline supervisor cleanup interval; candidate return/exception envelope; oracle comparison; retry trigger/decision; signatures/family assignment; and every adjudication event.

Each ledger entry must have a monotonically increasing sequence number, a trusted monotonic timestamp, an event schema/version, and an integrity link to the preceding entry (for example, a chained hash). The host evidence writer must durably append/flush critical events before enabling the next irreversible action, especially the release event before source delivery. Candidate code cannot write, truncate, replace, or delete this ledger. The runtime ledger is append-only; a failed write or broken integrity chain makes the affected attempt infrastructure-invalid.

### 11.3 Terminal closeout/finalization record

Only after the worker and all candidate processes have terminated, stdout/stderr drainers have reached EOF or a trusted capture-failure disposition, completion-port queues and independent monitors have been drained/closed, final Job Object/CPU/resource counters have been queried, and all available evidence artifacts have been finalized may the host supervisor write a terminal closeout record.

The closeout record references the immutable pre-release manifest hash and final ledger sequence/hash, and contains the final raw status, PRE_RELEASE/POST_RELEASE phase, candidate-start and candidate-clock disposition, the `execution_boundary_id`, final `execution_phase`, and `candidate_execution_returned`/`candidate_execution_exception` boundary-close event when applicable; the measured `T_candidate` and its `t_start`/`t_stop` predicate-completion references when valid, scheduled `t_deadline` and separately observed `t_deadline_observed`, any `wall_deadline_reached`/`wall_time_limit_determined` or clock-invalidation event, the affirmative stdout/stderr writer-handle audit disposition and supporting ledger references, `memory_evidence_applicability` (`APPLICABLE_CANDIDATE_INTERVAL`, `NOT_APPLICABLE_NO_CANDIDATE_START`, or `START_BOUNDARY_UNPROVEN`), `primary_memory_evidence_disposition` (exactly one of the six §8 values when applicable, or null only for positively proven `NOT_APPLICABLE_NO_CANDIDATE_START`), all `concurrent_memory_evidence_flags`, primary/concurrent cause codes or infrastructure reason, retry/attempt disposition, stdout/stderr capture completeness, process/termination results, final counters, and hashes/byte lengths of every final evidence artifact. For `NOT_APPLICABLE_NO_CANDIDATE_START`, include the positive ledger/source-delivery/bootstrap evidence proving that the candidate-execution boundary was never entered. For `START_BOUNDARY_UNPROVEN`, assign `MEMORY_TELEMETRY_INVALID` and NOT OBSERVED; a missing start marker alone cannot produce the not-applicable marker. It records whether the closeout is complete or partial and why. The terminal closeout is a separate record and must not rewrite or amend runtime-ledger history. Hashes of the manifest, ledger, and artifacts belong here; the manifest must not be required to contain its own future hashes.

If the supervisor, evidence sink, or transport fails before closeout, preserve the durable manifest and partial ledger, record no fabricated terminal status or final hashes, and classify the attempt as infrastructure-invalid/NOT OBSERVED under the applicable policy. Recovery may append a separately identified recovery/adjudication event, but may not rewrite prior records or manufacture a complete closeout.

Candidate-produced stdout/stderr or JSON fields cannot establish worker start, Job Object membership, oracle verification, timeout, memory events, release state, evidence completion, or closeout validity.


## 12. Contingent acceptance requirements before any future Stage 2 work

The following are design requirements for a future reopening only. They are not instructions or authorization to run tests now. Under Claude's adopted population-build NO-GO, Stage 2 engineering, memory, output-transport, hostile-fixture, and candidate work remains parked until a separate proposal satisfies the adopted memorandum's §8 and Claude affirmatively reopens the work.

If reopened, the following must be completed and independently reviewed before any candidate execution:

1. Claude adopts exact final blobs for Stage 2 v3 and the aligned all-78 Y policy. The Y policy must preserve binary-only mapping, resource/candidate-induced FAIL to 0, narrow supervisor-only UNRESOLVED, H6 NOT OBSERVED precedence, and all-78 completeness.
2. Freeze the full numeric profile before any manifest: M_notice, M_hard, Delta_overshoot, O_max method, U_race, S_race, guest commit baseline/headroom variables, S_guest, output/process/disk/temp/handle caps, A_max (at least 2), reference timing method, notification/termination latency ceilings, and all rounding/sample-frequency rules.
3. Demonstrate M1 in the integrated runner: CREATE_SUSPENDED, assign to candidate Job Object, prove IsProcessInJob and effective limits, start monitors/drainers, then ResumeThread. Prove no candidate source is loaded before irreversible release. Preserve pre-assignment footprint and post-assignment Job Object baseline.
4. Demonstrate R1/§2.4 with fault-injected PRE_RELEASE and POST_RELEASE events: fresh environments, identical source/input/oracle/runtime/profile, complete attempt ledger, trusted telemetry proving (or not proving) a candidate-owned frozen-limit breach, exact-signature and family mapping as diagnostic-only, controls' stated scope, no retry triggered by candidate output, and the rule that a later PASS cannot erase an earlier unresolved candidate-attribution event.
5. Demonstrate M2 containment separately from complete M_notice budget detection: handled refusal at the higher M_hard containment ceiling followed by correct exact-int result; matched uncapped/higher-cap control; proof of Job Object refusal rather than VM exhaustion; detector-coverage proof and no candidate-budget crossing before PASS; then uncaught MemoryError and wrong/invalid-result controls.
6. Demonstrate M3/M6 detector completeness, not merely notification retention. Select and fully satisfy one closure path: (A) prove through exact source inspection and hostile boundary tests that every descendant is prevented from executing candidate-controlled work until its PID/process-instance record is secured; or (B) deliberately exercise a descendant crossing M_notice before its PID is reported, verify whether Windows suppresses the notification, and prove an independent trusted detector catches the crossing, including transient crossings. Include burst/race repetitions, measure detector-to-termination and whole-job-exit latency, compute O_max/U_race, and satisfy Delta_overshoot >= O_max + U_race + S_race without hitting M_hard before termination completes. If neither path demonstrates complete threshold-crossing detection, declare the memory detector/profile ineligible; notification absence cannot support PASS.
7. Demonstrate M4 per-resource nested-job inheritance, restrictive-parent job-memory fixture, reverse ordering, exact ancestor chain, effective memory/CPU/process limits, and no-breakaway behaviour. Include Win32_Process.Create; prove candidate-token denial. Any child outside the candidate Job Object invalidates the runner.
8. Demonstrate M5 guest commit headroom using same-profile C_guest_limit/C_guest_0/J_increment/G_nonjob/S_guest values. Pass candidate-free and memory stress tests without VM exhaustion, Sandbox reset, or guest commit exhaustion before Job Object enforcement.
9. Apply R8 PeakJobMemoryUsed closeout to every memory fixture that reaches an authenticated `candidate_start_confirmed` boundary. Preserve current/peak counters, monitor health, queue draining, violation queries, counter-source/scope comparability, the ordered six-disposition primary decision table, and all concurrent evidence flags. For PRE_RELEASE or POST_RELEASE attempts positively proven never to enter the candidate-execution boundary, close `memory_evidence_applicability=NOT_APPLICABLE_NO_CANDIDATE_START` with a null primary memory disposition; do not misclassify them as telemetry-invalid. A missing start marker without affirmative proof that the boundary was never entered is `START_BOUNDARY_UNPROVEN` / `MEMORY_TELEMETRY_INVALID`, not N/A. An unresolved peak-counter discrepancy must close as NOT OBSERVED and cannot produce PASS. No assumed refused-allocation explanation and no pending state.
10. Demonstrate supervisor-only output transport and full hostile suite. No writable host mapping visible to candidate code.
11. Demonstrate the complete R3 event path in the integrated runner. Prove `t_deadline = t_start + T_wall(x)` on the trusted monotonic clock; preserve scheduled and observed deadline timestamps separately; prove that `t_stop = t_deadline` is timely; and show that a delayed supervisor callback/ledger append after predicates became true by the deadline does not produce FAIL. Exercise a truly non-quiescent state at the deadline and prove that WALL_TIME_LIMIT is assigned only from affirmative trusted evidence identifying the predicate still false at the scheduled deadline and a durable `wall_time_limit_determined` record created before any clock invalidation. Exercise missing quiescence evidence and clock invalidation before determination; require NOT OBSERVED, not timeout FAIL. Audit every candidate-side stdout/stderr writer handle, including inherited and duplicated copies, and prove each live owner is in the exact candidate Job Object or each outside-job handle is affirmatively closed; unknown, inaccessible, unenumerated, or live outside-job writer handles must prevent quiescence and invalidate the attempt. Exercise descendant lifetime, EOF, output capture/hash finalization, and delayed event recording; reproduce `T_candidate` from predicate-completion `t_stop − t_start`, not event-arrival time. Prove post-deadline supervisor termination/cleanup is recorded separately and is not added to candidate elapsed time. Then integrate process, disk/temp, handle, output, memory, wall, CPU, timeout, release, retry, control, signature, and evidence paths in one runner. Preserve exact source/config hashes, commands, raw outputs, exit status, and reproducible verification.
12. Independently inspect exact committed runner, worker, tests, configuration, and raw evidence. Summary statements alone are insufficient. Verify the candidate-execution boundary with fault-injected trusted bootstrap exceptions before `candidate_start_confirmed`, candidate-source parse/compile/module-import exceptions, candidate entry-point exceptions, normal candidate return, and trusted post-execution result/envelope exceptions. Prove that candidate-boundary exceptions are recorded as candidate exceptions even though the worker process belongs to the candidate Job Object, while bootstrap/post-execution/supervisor/monitor/drainer/transport failures remain infrastructure failures. Verify the authenticated phase, boundary ID, source hash, process/thread identity, call-boundary and exception records in the append-only ledger.
13. Adopt all-78 Y mapping before outcome coding; no partial matrix or outcome collection is authorized while coding policy is open.
14. Obtain separate execution authorization after all policy and engineering gates. Neither this contingent policy, the adopted population-build NO-GO record, nor B1 v1.7 is execution GO.

If any future gate fails or cannot be demonstrated, Stage 2 candidate execution remains unavailable. Do not weaken the gate, silently switch to host-import, or expose a writable host evidence directory. If Windows Sandbox cannot pass the supervisor-only transport gate after one complete design-and-test cycle, Claude's direction is to change isolation architecture rather than relax the gate.

No step in this section is authorized now. No Luna task is assigned. No Stage 2 engineering, memory fixture, hostile fixture, output-transport test, manifest, candidate execution, Y coding, fitting, permutation, calibration, or simulation is authorized by this document.

## 13. Repository evidence and external documentation

### Repository records read

- `reviews/LC518_CoinChange_Preflight_Review_2026-12-01/README.md` — blob `8218a4020fa716418d77872f0748feea23c964aa`.
- `reviews/LC518_CoinChange_Preflight_Review_2026-12-01/ADDENDUM_STAGE1_FINAL_STATUS_2026-12-02.md` — blob `cd7777c5031ae3d7d850e6ecd850afabca0c2740`.
- `reviews/LC518_CoinChange_Preflight_Review_2026-12-01/execution_status.py` — blob `9e52bfb1256de981cb7b9842b657ef0dbf2e9d4f`.
- `reviews/LC518_CoinChange_Preflight_Review_2026-12-01/execution-status-policy.json`.
- `reviews/LC518_CoinChange_Preflight_Review_2026-12-01/output-transport-status.json`.
- `reviews/LC518_CoinChange_Preflight_Review_2026-12-01/sandbox-fixture-results.json`.
- `reviews/LC518_CoinChange_Preflight_Review_2026-12-01/sandbox-trusted-control-results.json`.
- `reviews/LC518_CoinChange_Preflight_Review_2026-12-01/sandbox-memory-only-results.json`.
- `sandbox-validation/SANDBOX_VALIDATION_RESULTS.md`.
- `sandbox-validation/FOLLOWUP_VALIDATION_RESULTS.md`.
- `sandbox-validation/guest_bounded_runner_harness.ps1`.

All above repository sources were inspected at master commit `95d1a7dd13c97045af01dead1bb548e2759f7b29`. The exact master harness sandbox-validation/guest_bounded_runner_harness.ps1, blob 2a35cef0434a6ca2f3cec07d638d3f4dfb8c1572, was also inspected. It starts the PowerShell worker through Start-Process and assigns it to the Job Object afterwards; the worker is already running its gate-wait loop before assignment. This observed code is why §5.4 requires CREATE_SUSPENDED assignment before ResumeThread. No harness modification or fixture execution is part of this policy change.

### Microsoft documentation

- Job Object assignment and CREATE_SUSPENDED sequencing: https://learn.microsoft.com/en-us/windows/win32/api/jobapi2/nf-jobapi2-assignprocesstojobobject
- Nested Job Objects and resource-specific limit inheritance: https://learn.microsoft.com/en-us/windows/win32/procthread/nested-jobs

- Windows Sandbox configuration, memory setting, and mapped-folder risk: https://learn.microsoft.com/en-us/windows/security/application-security/application-isolation/windows-sandbox/windows-sandbox-configure-using-wsb-file
- Job Objects: process membership, nested jobs, notifications, accounting, and kill-on-job-close: https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects
- Job Object active-process and kill-on-job-close flags: https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_basic_limit_information
- Job Object basic accounting, including user/kernel CPU time and active/terminated process counts: https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_basic_accounting_information
- Job memory notification limits: https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_notification_limit_information
- Job Object extended limit information, including `PeakJobMemoryUsed` (peak memory usage) and `JobMemoryLimit` (committed-memory limit): https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_extended_limit_information
- Job Object limit-violation information, including `JobMemory` (committed memory at notification time) and `JobMemoryLimit` (the notification limit in effect): https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_limit_violation_information
- Guest commit counters and page-size conversion: https://learn.microsoft.com/en-us/windows/win32/api/psapi/ns-psapi-performance_information
- Completion-port notification delivery, including suppression of JOB_OBJECT_MSG_NOTIFICATION_LIMIT when the triggering process has not yet reported its process identifier: https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_associate_completion_port
- Querying job limit violations: https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_limit_violation_information
- Terminating all processes in a job: https://learn.microsoft.com/en-us/windows/win32/api/jobapi2/nf-jobapi2-terminatejobobject

## 14. Decisions reserved for Claude

1. Adopt, revise, or reject bounded PRE_RELEASE/POST_RELEASE retry classes, minimum A_max of 2 when retries are enabled, matched-control design, canonical failure-signature and structured failure-family rules, and the direct trusted-telemetry candidate-breach criterion.
2. Confirm the narrow UNRESOLVED definition and that malformed, unrecognized, missing, or non-exact-int candidate results are FAIL rather than UNRESOLVED.
3. Confirm M1 suspended-create / assign / monitor / resume / release sequence and pre-assignment footprint accounting.
4. Confirm M_hard as containment rather than reliable detection; a handled higher-ceiling refusal is not itself FAIL, and a PASS requires proven complete candidate-budget detector coverage and no candidate-budget crossing.
5. Confirm M3 complete threshold-crossing detection, including the PID-reporting suppression case, measured overshoot inequality, transient/burst tests, and detector/termination-latency evidence.
6. Confirm M4 per-resource nested-job inheritance and restrictive-parent fixture.
7. Confirm M5 guest-commit-headroom equation and required measurements; MemoryInMB is configuration metadata, not proof.
8. Confirm M6 process/PID reporting limits and denial/testing of Win32_Process.Create from the candidate token.
9. Confirm revised cause-code schema, including CANDIDATE_INDUCED_SUBSTRATE_FAULT, and FAIL/Y=0 mapping.
10. Confirm all-78 Y policy remains contingent until exact Stage 2 v3 and Y-policy blobs are adopted together.

**End of GPT 1 v3 proposal. CONTINGENT POLICY RECORD ONLY — NOT ADOPTED OR OPERATIVE. No Stage 2 engineering, no Luna task, no manifest, no Y matrix, no outcome coding, no candidate execution, no population build, no fitting, no permutation, no calibration, no simulation, and no execution GO is authorized.**