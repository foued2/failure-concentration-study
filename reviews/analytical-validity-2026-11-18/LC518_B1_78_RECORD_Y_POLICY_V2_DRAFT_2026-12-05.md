# LC518 B1 78-record Y outcome-coding policy — v2

**Status: CONTINGENT POLICY RECORD — REVISED TO MATCH STAGE 2 v3. DRAFT FOR GPT 2 ADVERSARIAL REVIEW / CLAUDE DECISION. NOT ADOPTED. NO Y MATRIX OR OUTCOME CODING IS AUTHORIZED.**

**Scope:** Propose one complete outcome-coding rule for every version × canonical identity in the fixed 78-record B1 public development bank. This draft uses the accepted B1 identity source and the proposed H6 two-presentation mapping. The current H6 decision record is DRAFT FOR CLAUDE REVIEW — NOT ADOPTED; prior acceptance in substance does not adopt its revised bytes. It does not alter B1 v1.7, create a Y matrix, inspect any solver outcome, or authorize execution.

**Dependency:** This policy assumes that Stage 2 v3 is separately adopted and all engineering gates pass after a future reopening. Stage 2 v3 and this aligned Y-policy v2 are contingent records only. Claude's adopted present-design population-build NO-GO remains effective; no Stage 2 engineering, candidate work, population build, or Y coding is authorized unless a separate proposal satisfies the NO-GO memorandum's §8 and Claude affirmatively reopens the work.

## 1. Decision requested and proposed primary choice

B1 v1.7 fixes a binary response model with:

\[
Y_{v,r}\in\{0,1\},
\]

where \(Y_{v,r}\) is the binary **success-under-the-frozen-bounded-execution-contract** outcome for mutant version \(v\) on canonical held-out development identity \(r\). The model, scoring rule, and inferential procedure were accepted as a symbolic plan; the present gap is how raw execution events become a canonical status and then a binary response.

**GPT 1 proposal: retain the existing binary B1 outcome model as the sole primary model. Do not introduce a three-category model in this study.**

Proposed mapping:

- canonical PASS \(\rightarrow Y=1\);
- canonical FAIL \(\rightarrow Y=0\);
- canonical UNRESOLVED \(\rightarrow\) no binary Y value;
- infrastructure failure remaining after the permitted re-execution policy \(\rightarrow\) NOT OBSERVED, with no binary Y value.

A cause-coded bounded-resource FAIL (for example, a trusted-telemetry-verified wall-time, memory-budget, output-byte, process-count, guest-disk/temp, or handle limit breach attributable to the candidate) maps to \(Y=0\), just like a wrong answer or candidate exception. The cause code is retained and reported separately. The resulting estimand is **success under the single frozen bounded execution contract**, not pure semantic correctness and not a claim that the candidate's mathematical function would necessarily be wrong with unlimited resources. The same frozen contract, resource-profile values, and adjudication rules must apply to every raw presentation underlying all 78 canonical identities, including both presentations of each H6 pair; any input-specific threshold is determined only by the predeclared profile function and not tuned by candidate or outcome. This operational scope must not be described as unrestricted semantic correctness.

A three-category PASS/FAIL/UNRESOLVED response is not a relabelling of the binary model. It would require a new response likelihood, estimand, fitting/regularization rules, scoring rule, estimability and convergence policy, inferential reference procedure, and multiplicity treatment. It must not be introduced as an informal sensitivity or as a post-outcome substitution. No separate exploratory three-category model is proposed here.

**The critical fail-closed consequence:** unresolved and not-observed outcomes are not forced into 0 or 1, not imputed, and not deleted. If a required version lacks a resolved binary value for any one of the 78 canonical identities, its 78-row Y vector is incomplete. Under the existing fixed-78/common-scored-set requirement, the B1 primary predictive analysis is unavailable unless a separate, prospective amendment changes the target and is reviewed before outcomes are inspected.

## 2. Accepted 78-identity source and row key

The 78 identities are already source-recovered and owner-accepted. This is an identity attribution, not an outcome result.

### 2.1 Canonical roster

The controlling identity source is the v3 canonical identity manifest:

- JSON: `reviews/analytical-validity-2026-11-18/B1_78_CANONICAL_ID_MANIFEST_2026-11-21_v3.json`
  - Git blob: `4d2dfe3cf103f210c63b1e9476edf9b9fecfd131`
  - SHA-256 recorded by the v3 identity audit: `f3289fec5749b76ec4abc743e23f61b889d8831fc055590b034656f4d6bd1989`
- CSV: `reviews/analytical-validity-2026-11-18/B1_78_CANONICAL_ID_MANIFEST_2026-11-21_v3.csv`
  - Git blob: `d9d85a6672bdb125469fe838614c94157616f7d7`
  - SHA-256 recorded by the v3 identity audit: `af9c0d5adc2977cc8f3c0dc5053ab80c808bdb38bccf388416362fa6ac2bf95f`
- Sorted canonical-ID set digest, LF-terminated: `01bb0e4c8edb2c4a0678d1b6c65c4295bdaf59c9baf2436d793f25c740c3cccd`
- Source archive: GitHub Actions workflow run `41591572358`, artifact `13210063805`, 75,523 bytes, SHA-256 `6e6d60c1cb703ed80c1d4fc8191ad764a81b3c06517caeff9db15bf52db2bbe2`.

The accepted source contains 80 raw held-out presentations and 78 unique canonical identities. The corresponding oracle attachment contains 78 oracle objects with exactly the same canonical-ID key set. The two-row difference is exactly the two H6 duplicate-presentation pairs; it is not a reason to use 80 Y rows.

The owner-acceptance record is `reviews/analytical-validity-2026-11-18/B1_IDENTITY_ACCEPTANCE_ADDENDUM_2026-11-22.md`, Git blob `b5d8f03dfcb4120c534cbac2ed13de1dee145986`. It accepts the documentary identity and attribution of the fixed 78 canonical identities; it does not adopt outcome coding or authorize execution.

### 2.2 Join key and reporting order

- `canonical_id` is the only authoritative join key between the 78-row identity roster, the oracle attachment, raw held-out presentations, and any future outcome table.
- `B1_identity_reporting_index` is a lexicographic reporting index from 1 to 78. It is not recovered historical B1 row numbering and must never be described as the historical \(r=1,\ldots,78\) order.
- `input_id` (for example, H057) identifies a raw presentation, not a canonical Y row.
- Amount/coin payloads are useful integrity fields, not join substitutes.
- The oracle's integer answer is the expected solver output, **not** a binary correctness label. The manifest explicitly marks `oracle_answer_is_binary_label` false. Do not copy `oracle_answer_integer` into \(Y\).

### 2.3 Stratum counts and H6 construction

| Held-out stratum | Raw presentations | Canonical identities | Y rows |
|---|---:|---:|---:|
| H1 | 12 | 12 | 12 |
| H2 | 12 | 12 | 12 |
| H3 | 8 | 8 | 8 |
| H4 | 8 | 8 | 8 |
| H5 | 10 | 10 | 10 |
| H6 | 10 | 8 | 8 |
| H7 | 8 | 8 | 8 |
| H8 | 12 | 12 | 12 |
| **Total** | **80** | **78** | **78** |

The two H6 pairs are:

| Pair | Original presentation | Permutation presentation | One canonical Y row |
|---|---|---|---|
| H6-P01 | H057 | H058 | `C-22b6be364c68bfb475d20ac4e6111547c34188805fbee30ef94405471526fc9c` |
| H6-P02 | H059 | H060 | `C-188a2a3c0b6404b5f4b11943eb68e1a6355f45a8d35cbb987f4cca6f3af61a92` |

These are two canonical identities, not four Y rows. Both raw statuses must remain in the evidence store. Neither presentation is privileged.

## 3. Raw attempt resolution: prerequisite to canonical status

This section assumes future adoption of the exact Stage 2 v3 policy and completion of its engineering gates following a separate reopening. It does not independently authorize a retry or candidate execution.

For each candidate/version and each raw held-out presentation, preserve every attempt with its unique attempt ID, source/input/profile hashes, release phase, terminal events, raw streams, control records, failure-signature record (where applicable), and retry decision.

### 3.1 Valid terminal candidate outcomes and exact-int contract

The candidate-child adapter checks the returned object’s exact runtime type against the pinned interpreter’s built-in integer type identity before encoding the bounded result receipt; bool is rejected even though it is a subclass of int. The trusted worker does not inspect a live candidate object: only after candidate-child termination does it validate the authenticated receipt, including its source, process-instance, attempt, boundary, and runtime bindings, before constructing the trusted result envelope. Candidate stdout/stderr is not the return-value channel.

- A wrong integer value is FAIL — WRONG_RESULT.
- A non-integer, bool, None, missing return, or otherwise non-exact-int candidate return is FAIL — INVALID_RETURN_TYPE. A malformed or unauthenticated trusted worker result envelope is an infrastructure/evidence failure, not a candidate FAIL.
- A candidate exception or crash is FAIL under its corresponding cause code.
- A verified bounded-resource breach is FAIL with its frozen resource cause.
- A valid PASS, FAIL, or UNRESOLVED status is terminal for that logical invocation. Never re-execute it.

Malformed, missing, or unrecognized candidate output is never UNRESOLVED. If the trusted worker, authenticated envelope, transport, monitor, oracle artifact, or evidence path fails before a candidate return can be reliably observed, classify INFRASTRUCTURE_FAILURE with PRE_RELEASE or POST_RELEASE phase instead.

### 3.2 Narrow supervisor-only UNRESOLVED

UNRESOLVED is reserved for a genuine adjudication conflict attributable to the trusted supervisor/oracle layer after candidate execution and evidence capture are otherwise valid. An admissible example is that two independently integrity-verified, pre-pinned authoritative oracle records for the same canonical identity disagree and no predeclared precedence/adjudication rule resolves the conflict.

The candidate must have returned a valid exact-int value; runtime and evidence path must be valid; and the conflict must be recorded entirely from trusted sources. The only UNRESOLVED reason code is SUPERVISOR_ADJUDICATION_AMBIGUITY.

An oracle hash mismatch, missing oracle artifact, invalid worker envelope, missing candidate result, failed monitor, failed transport, or incomplete evidence is INFRASTRUCTURE_FAILURE, not UNRESOLVED. Candidate-controlled malformed/unrecognized results are FAIL, not UNRESOLVED. No free-form UNRESOLVED reason may be added after outcomes are observed.

### 3.3 Infrastructure-invalid attempts and bounded retries

INFRASTRUCTURE_FAILURE is not a candidate outcome and never enters H6 aggregation directly. Each failure carries PRE_RELEASE or POST_RELEASE phase and its trusted substrate reason, exact failure signature, and failure-family ID where available.

A retry is permitted only under Stage 2 v3: a predeclared trusted substrate trigger; no use of candidate output, candidate return text, oracle mismatch, candidate exception text, fitted score, or other candidate-produced content as the trigger; a fresh Sandbox/VM, Job Object, temporary workspace, evidence directory, and transport session; identical source/input/oracle/runtime/runner/profile; and an attempt count below the single predeclared A_max. A_max counts the initial attempt and all retries; if retries are enabled, A_max is at least 2. Every failed attempt, raw event, partial evidence, control result, exact signature, failure-family classification, and retry decision remains in the ledger.

A valid FAIL obtained on a permitted retry is terminal FAIL because that attempt independently establishes a frozen-contract violation; preserve all earlier attempts and do not use them to infer an unproven substrate cause. A retry PASS resolves the logical invocation only if every earlier potentially candidate-induced infrastructure-invalid attempt has independently been adjudicated substrate-only. If any such earlier attribution remains unresolved, the logical invocation is NOT OBSERVED, not PASS. A retry UNRESOLVED does not resolve an earlier potentially candidate-induced event; if that attribution remains unresolved, the raw presentation is NOT OBSERVED. A directly verified candidate-attributable frozen-contract limit breach is immediate FAIL and is not retried.

### 3.4 POST_RELEASE attribution and diagnostic grouping

A POST_RELEASE failure that may have been induced by candidate behaviour is initially infrastructure-invalid unless trusted supervisor telemetry directly verifies a breach of a frozen candidate contract/resource limit attributable to the candidate-owned process or resource. The telemetry must identify the process/resource, frozen limit, measured value and units, trusted event source, and ordered evidence establishing the breach. Candidate stdout/stderr text, candidate return text, candidate exception text, and free-text error messages are never evidence of candidate-induced substrate causation. For an output-byte limit, only a trusted byte counter—not output content—can establish the limit breach.

An exact versioned failure signature is built from trusted structured telemetry (component, operation/API or transport stage, stable event/error/provider code, affected resource/channel, phase, observed state transition, and relevant measured values). A frozen structured failure-family taxonomy groups related but non-identical trusted events for reporting. The signature and family ID are retained in the attempt ledger; neither exact recurrence nor family recurrence establishes causation or converts INFRASTRUCTURE_FAILURE to FAIL.

Matched trusted controls are fixed, versioned control bodies that do not load or execute candidate code and return a predeclared exact result. They run before and after the candidate attempt in the same fresh environment with the same Sandbox image, runtime, runner/worker hashes, Job Object/resource profile, output-drain path, and evidence transport; their inputs and expected results are pinned. Passing controls show that the substrate/evidence path worked for the control workload at those checks. They do not show that candidate activity caused the intervening event. Controls remain validation records, not candidate attempts, solver observations, or Y rows.

A direct, independently reviewable telemetry-proven frozen-contract breach attributable to the candidate is terminal FAIL and maps to Y=0 using the most specific frozen cause code for the limit breached. CANDIDATE_INDUCED_SUBSTRATE_FAULT is reserved for a distinct downstream substrate fault only when the telemetry separately establishes both the candidate-attributable breach and the causal link to that distinct fault; it must not replace a more specific resource-limit cause code. Every other unattributed POST_RELEASE failure remains INFRASTRUCTURE_FAILURE and may be retried only on a frozen trusted trigger. If retries are exhausted, or any earlier potentially candidate-induced event remains causally ambiguous after a later valid PASS, the raw presentation is NOT OBSERVED. Do not use recurrence, family grouping, or passing controls to manufacture candidate FAIL.

## 4. Canonical status for all 78 identities

Every one of the 78 canonical identities receives exactly one derived canonical state for each version. Raw attempts and raw presentation statuses remain retained separately.

### 4.1 The 76 singleton identities

For each of the 76 identities with one raw presentation:

- canonical PASS if the final raw candidate outcome is PASS;
- canonical FAIL if the final raw candidate outcome is FAIL;
- canonical UNRESOLVED if the final valid raw candidate outcome is UNRESOLVED;
- NOT OBSERVED if the raw presentation remains an infrastructure failure after the permitted retry policy.

No singleton identity may be omitted because its candidate execution was difficult, slow, resource-intensive, or unresolved.

### 4.2 The two H6 paired identities — R6

The proposed H6 decision record (current exact bytes not adopted) is:

`reviews/analytical-validity-2026-11-18/LC518_B1_H6_CANONICAL_OUTCOME_DECISION_2026-12-05.md`

Git blob: `f72e440289796a5c928afa8fe18fcd0d2cd7feaa`; SHA-256: `366fdf529888e01b308085cd54085f10a5ae49d7abcfe98afc0f75eb0fb648ad`.

Its tri-state aggregator accepts only two raw statuses in \(\{PASS,FAIL,UNRESOLVED\}\):

- canonical FAIL if either presentation is a definite FAIL;
- canonical PASS only if both presentations are PASS;
- canonical UNRESOLVED otherwise.

**R6 infrastructure interface:** if either raw H6 presentation remains INFRASTRUCTURE_FAILURE/NOT OBSERVED after the full Stage 2 v3 bounded retry and attribution procedure, the H6 canonical identity is **NOT OBSERVED**, not PASS, FAIL, or UNRESOLVED, until that presentation is resolved. This NOT OBSERVED rule takes precedence over the tri-state aggregation. A raw presentation enters the proposed H6 mapping as FAIL only when a directly telemetry-verified candidate-attributable frozen-contract breach satisfies Stage 2 v3 §2.4. Recurrence, a failure-family match, or passing controls do not resolve an infrastructure failure as FAIL. A FAIL on one presentation does not permit the other, still-infrastructure-invalid presentation to be ignored.

Only when both raw H6 presentations have valid terminal PASS, FAIL, or UNRESOLVED statuses under Stage 2 v3 is the proposed H6 tri-state map applied. Preserve both raw states and the direction of PASS/FAIL discordance. Do not select one ordering, average binary values, or use a single presentation as the primary result.

The proposed H6 map is not a general permission to collapse repeated inputs or other order variants; it applies only to H6-P01 and H6-P02.

## 5. Binary Y mapping and resource-cause failures

After canonical status is resolved under the adopted Stage 2 v3 rules:

| Canonical status | Proposed Y value | Handling |
|---|---:|---|
| PASS | 1 | Correct result under the frozen execution profile |
| FAIL — semantic/result cause | 0 | Wrong/invalid result, candidate exception, or candidate crash |
| FAIL — bounded-resource cause | 0 | Trusted telemetry directly verifies that a candidate-owned resource breached the frozen wall-time, memory, output-byte, process, guest-disk/temp, handle, or separately adopted CPU budget; use the specific limit cause code |
| FAIL — candidate-induced substrate fault | 0 | Distinct downstream substrate fault only when trusted telemetry links it to a separately verified candidate-attributable frozen-limit breach; never substitute for a more specific resource-limit cause code |
| UNRESOLVED | No binary value | Supervisor/oracle adjudication ambiguity only; never coerce or impute |
| NOT OBSERVED — PRE_RELEASE infrastructure | No binary value | Candidate result not observed; retain attempts/retries and phase |
| NOT OBSERVED — POST_RELEASE infrastructure | No binary value | Exhausted retries or unresolved attribution after an earlier potentially candidate-induced fault; recurrence/family/control evidence alone does not create FAIL |

A directly verified candidate-attributable frozen-contract limit breach is immediate and terminal. A repeated POST_RELEASE failure signature, related failure-family match, or passing matched controls never converts an infrastructure event to FAIL. If attribution is not independently established, the event remains INFRASTRUCTURE_FAILURE and, after exhausted retries or unresolved prior attribution, NOT OBSERVED.

### 5.1 Meaning of resource- and substrate-cause FAIL

Every Stage 2 v3 cause-coded FAIL maps to zero in the primary binary model only when the frozen exact-int/bounded-execution contract violation is directly established. A timeout or memory/output-budget failure means the candidate failed to produce the required result within the single frozen bounded execution contract, provided trusted telemetry establishes the candidate-attributable breach. A candidate-induced substrate FAIL maps to zero only under the direct telemetry criterion in §3.4; recurrence and controls are not attribution rules.

This does not claim a semantic bug. Cause-specific reporting is mandatory and must distinguish semantic/result failure, candidate exception/crash, wall-time failure, memory-budget failure, output-budget failure, process/disk/temp/handle failure, CPU-budget failure if adopted, and any distinct CANDIDATE_INDUCED_SUBSTRATE_FAULT. Use the most specific cause for the directly verified event; the generic substrate code requires separate telemetry for the additional causal link. Resource-cause FAIL and candidate-induced substrate FAIL are not interchangeable in reporting.

The frozen bounded execution contract is part of the operational definition of Y. The same versioned runner, oracle, sandbox/job configuration, evidence path, cause taxonomy, and predeclared resource-profile functions/rules must apply to every raw presentation for every one of the 78 canonical identities (including both H6 presentations); any input-specific threshold is computed only by its frozen function. Changing the contract changes which invocations are PASS/FAIL and can change Y, failure counts, C_D, and the scientific target. It must be frozen before any manifest and may not be tuned using candidate outcomes.

### 5.2 UNRESOLVED is not a third binary value

UNRESOLVED has no binary value. It is reserved for SUPERVISOR_ADJUDICATION_AMBIGUITY under §3.2 after a valid exact-int candidate return, complete execution evidence, and a genuine unresolved trusted oracle/adjudication conflict.

It is not 0, not 1, and not an integer category in the existing binary likelihood. Malformed, unrecognized, missing, or non-exact-int candidate results are FAIL; invalid or missing trusted execution/oracle evidence is INFRASTRUCTURE_FAILURE. No three-category model is adopted or proposed as a sensitivity.

## 6. All-78 completeness and common-scored-set rule

Before constructing any \(Y\) matrix, the policy requires a complete mapping for every version \(v\) and every one of the 78 canonical IDs:

\[
\{r:\,Y_{v,r}\text{ is defined}\}=R_{78}
\quad\text{for every scored version }v.
\]

For each version:

- exactly 78 canonical rows must exist;
- each accepted canonical ID must occur exactly once;
- no extra ID may appear;
- each row must have a resolved canonical PASS or FAIL;
- the H6 rows must have both valid raw presentation outcomes;
- the row's raw attempt ledger, canonical status, \(Y\) value, cause code(s), and oracle join must be reproducible.

A single UNRESOLVED or NOT OBSERVED identity makes that version's binary 78-row vector incomplete. A missing row must not be removed to obtain a fit. If any version required for the B1 primary comparison lacks a complete 78-row vector, the common-scored-set requirement is not met and the primary B1 fit/score/test is unavailable under the current v1.7 plan. Report descriptive resolved-outcome counts only under separate authorization; do not quietly switch to a smaller record set.

No resolved-only complete-case analysis, row deletion, outcome imputation, or post hoc inverse-probability weighting is authorized by this proposal. Such a method would change the analyzed population and require a prospective amendment, a justified missingness model, a new target interpretation, and a separate review.

## 7. R2/R5 missingness and cause-code reporting

For each version/candidate, report outcome and infrastructure accounting by held-out stratum H1–H8:

| Required table | Unit | Required breakdown |
|---|---|---|
| Raw presentation outcomes | Unique raw input presentation | PASS, FAIL by primary cause, UNRESOLVED, PRE_RELEASE infrastructure, POST_RELEASE infrastructure |
| Canonical outcome states | Unique canonical ID | PASS, FAIL by primary cause, UNRESOLVED, NOT OBSERVED_PRE_RELEASE, NOT OBSERVED_POST_RELEASE |
| Re-execution accounting | Attempt and logical invocation | Attempt count, trigger, phase, recovered/not recovered, \(A_{\max}\) exhaustion |
| POST_RELEASE missingness | Candidate/version × H stratum | Count/rate, substrate/candidate-associated/unknown attribution, recovery status |
| Cause composition | Unique resolved FAIL | Mutually exclusive primary-cause counts plus separate concurrent-event incidences |

Do not count retries as extra canonical observations. Preserve every attempt, but the canonical outcome denominator remains 78 identities per version and the raw-presentation denominator remains 80.

### 7.1 Diagnostic D1–D8 is a separate bank and separate report

Do not conflate the held-out H1–H8 bank with the diagnostic D1–D8 bank. The 78 canonical held-out identities define Y; the diagnostic bank defines the failure-exposure vector used in \(C_D\).

For each candidate/version, the diagnostic report must separately provide cause composition by D1–D8 on the record-primary N=64 basis. All cause-coded candidate FAILs enter \(f_{v,j}\); valid candidate UNRESOLVED outcomes enter \(u_{v,j}\); INFRASTRUCTURE_FAILURE enters neither. If any required diagnostic record remains infrastructure-invalid after the permitted retry policy, the diagnostic vector is incomplete and \(C_D\) is not computed. An infrastructure-invalid record is not a zero failure.

The accepted Measurement/D6 addendum fixes record-level N=64 as primary and N=60 as measurement/support sensitivity only. This Y policy does not create a second predictive model from N=60.

## 8. No outcome leakage, selection, or row-order inference

The following are prohibited:

- using oracle answer integers as binary labels without comparing a candidate result to the pinned oracle;
- joining by input ID, bank array position, or reporting index instead of canonical ID;
- selecting the original or permutation H6 presentation after observing outcomes;
- choosing retry status, missingness handling, resource limits, or cause-code grouping after observing candidate outputs;
- dropping a row/version because it is unresolved, infrastructure-invalid, difficult to execute, or harmful to a fit;
- selecting a model representation based on which coding yields a favourable score or p-value;
- reporting the lexicographic reporting index as historical B1 row order;
- treating the 80 raw presentations as 80 canonical Y rows;
- importing the diagnostic N=64/N=60 exposure vector as a substitute for the 78 held-out outcome population.

All rules must be adopted before any Y labels are generated or inspected.

## 9. Deterministic pre-Y validation checklist

A future authorized outcome-coding procedure must refuse to create Y unless every check below passes:

1. Verify the v3 identity manifest's recorded SHA-256 and Git blob against the pinned repository source.
2. Reconstruct the canonical-ID set from the accepted source archive and verify its exact digest `01bb0e4c8edb2c4a0678d1b6c65c4295bdaf59c9baf2436d793f25c740c3cccd`.
3. Verify 80 raw presentations, 78 unique canonical IDs, 78 oracle objects, and exact canonical-ID set equality between bank and oracle.
4. Verify the only duplicate groups are H6-P01 (H057/H058) and H6-P02 (H059/H060).
5. Verify H1–H8 raw/canonical counts equal §2.3.
6. Join all records by `canonical_id`; verify exactly one canonical row per ID per version and no missing/extra IDs.
7. Verify each raw presentation's source ID, pair role, canonical ID, source bytes/hash, and attempt ledger.
8. Verify raw statuses under the adopted Stage 2 policy; no status may be inferred from candidate-produced text or missing files.
9. Verify all permitted PRE_RELEASE/POST_RELEASE retries, fresh-environment identities, trusted failure signatures and structured family IDs, matched pre/post controls and their limited interpretation, A_max accounting, candidate-output independence, direct telemetry proof for any candidate-induced FAIL, preservation of earlier attempts, and NOT OBSERVED when a later PASS cannot resolve an earlier potentially candidate-induced fault.
10. Verify every H6 canonical outcome was computed only after both raw presentations resolved to valid terminal PASS/FAIL/UNRESOLVED statuses under Stage 2 v3, including a cause-coded candidate-induced FAIL; otherwise mark NOT OBSERVED.
11. Verify the binary mapping: PASS=1, FAIL=0 (including cause-coded resource FAIL and CANDIDATE_INDUCED_SUBSTRATE_FAULT under the adopted rule); UNRESOLVED/NOT OBSERVED have no Y value.
12. Verify complete 78-row coverage for every scored version and identical scored record set across versions.
13. Verify cause-code composition and PRE_RELEASE/POST_RELEASE missingness reports by candidate/version and H stratum.
14. Write a source-pinned audit report separately from Y; preserve inputs, source manifests, raw records, derived statuses, and all hashes. The audit report must not silently repair missing values or mutate source records.

A failed check means **Y NOT BUILT**. The failure is recorded with its reason; there is no row deletion, imputation, substitute identity set, or reduced denominator.

## 10. Relationship to B1 v1.7 and scientific interpretation

The existing v1.7 binary model is:

\[
\operatorname{logit}\Pr(Y_{v,r}=1)
=\alpha_{c(v)}+\omega_r
\]

for the baseline and:

\[
\operatorname{logit}\Pr(Y_{v,r}=1)
=\alpha_{c(v)}+\omega_r+\beta_C C_D(v)
\]

for the enriched model, with the fixed record effect, constraints, common-scored-set rule, LOPO scheme, and reference procedure specified in the accepted symbolic plan.

This policy retains the **binary model architecture, likelihood form, canonical-record structure, fixed 78-record target, primary N=64 exposure basis, and symbolic inferential procedure** in B1 v1.7. It does **not** preserve the original response construct unchanged. Prospectively, it redefines the measured response as **success under the single frozen bounded execution contract**: Y=1 denotes a valid PASS under that contract and Y=0 denotes a valid FAIL under the same contract, including a directly verified resource-cause FAIL. The model structure is retained while the operational meaning of its response is redefined.

This is not merely the completion of a previously missing raw-event conversion while leaving the semantic target unchanged. Mapping trusted resource-limit failures to Y=0 makes the measured outcome include time-, memory-, output-, process-, disk/temp-, and handle-constrained execution success/failure. A resource-cause FAIL must not be described as a proven semantic wrong answer or as evidence that the underlying mathematical function would fail with unlimited resources. The exact frozen profile and identical adjudication rules must apply across all 78 canonical identities.

The original semantic-only N-control proposal concerns the original Rev 1.4/v1.7 synthetic DGP and does not include Stage 2 resource-failure events. It therefore cannot validate this prospectively redefined operational Y estimand. An operational synthetic validation would require a separate proposal and new DGP, not a silent extension of the semantic-only route.

The held-out bank is public development data, never sealed. This outcome policy does not establish a protected confirmatory set, solve the separate exchangeability/Branch P question, or create any empirical result.

## 11. Claude's accepted-in-substance policy choices and formal adoption

Claude's 2026-12-05 review accepts the following Y-policy choices in substance:

1. The existing B1 v1.7 binary response model is the sole primary model. No three-category alternative is introduced.
2. PASS maps to Y=1; every valid FAIL, including trusted-telemetry-verified bounded-resource FAIL and a distinct downstream CANDIDATE_INDUCED_SUBSTRATE_FAULT satisfying the separate causal-link requirement, maps to Y=0 with cause reporting.
3. UNRESOLVED has no binary value, is restricted to supervisor/oracle adjudication ambiguity, and is never coerced, imputed, or dropped.
4. PRE_RELEASE/POST_RELEASE are distinct. Retries are bounded, triggered only by trusted substrate evidence, and use fresh environments and identical frozen inputs/profile. A retry PASS resolves the invocation only when every earlier infrastructure-invalid attempt is independently adjudicated substrate-only; otherwise the final state is NOT OBSERVED. Candidate-induced FAIL requires direct trusted telemetry of a frozen-contract breach attributable to the candidate; recurrence, failure-family grouping, and passing controls never establish causation.
5. If either H6 presentation remains NOT OBSERVED after the permitted retry/attribution procedure, the canonical H6 identity is NOT OBSERVED until resolved; only two valid PASS/FAIL/UNRESOLVED statuses enter the proposed H6 mapping.
6. Cause reporting remains separate for D1–D8 diagnostic exposures and H1–H8 held-out outcomes, with retries counted as attempts, not additional observations.
7. The all-78 rule remains binding: any UNRESOLVED or NOT OBSERVED required identity makes the primary 78-row vector incomplete. No complete-case deletion, imputation, or reduced-row primary fit is allowed.

These positions are accepted in substance, not yet formally adopted as a written outcome-coding policy. Formal adoption is reserved until GPT 2 has adversarially reviewed the exact Stage 2 v3 policy and Claude adopts the exact Stage 2 v3 and Y-policy v2 blobs together. This document remains contingent and authorizes no outcome coding.

## 12. Execution boundary

This is a policy draft only. It does not authorize:

- building or writing any Y matrix;
- assigning PASS/FAIL/UNRESOLVED labels to any actual solver output;
- running or re-running candidate solvers;
- collecting outcomes or constructing a manifest;
- acquiring parents, allocating mutations, generating variants, or building a population;
- fitting either model, scoring, permuting, calibrating, or simulating;
- treating the Stage 1 partial generation run as correctness evidence.

The 15 Stage 1 valid candidate source texts were reported as having identical normalized ASTs. That fact is relevant to the later population-build go/no-go assessment; it does not provide Y labels and is not evidence for or against the concentration hypothesis. The separate go/no-go memo must assess this lack of candidate-source diversity before any proposed population build.

**End of GPT 1 proposal. NOT ADOPTED. No Y matrix, outcome coding, fitting, population build, candidate execution, permutation, calibration, simulation, or execution GO is authorized.**

## 13. Source records

Source provenance for the records listed below:
- B1 v1.7 plan, recovery/identity records, owner identity acceptance, v3 manifests/audit, and the current H6/D6 draft records were read from master commit `95d1a7dd13c97045af01dead1bb548e2759f7b29`.
- The v1.7 acceptance record was read from branch `gpt/b1-m1-rev1.2-review-chain-2026-11-14`, blob `ea51d72f4f85c5d832d72add561b4c93472c364a`.
- The current Stage 2 v3 proposal (Git blob `843fd47c7e4ea4cdbb84f2d35dad878b7962b0e7`, PR #26 head `a76eefc4e95db60fe87798e53a37f406c0ef4171`) is recorded on branch `gpt/stage2-execution-status-policy-draft-2026-12-05`; it remains contingent, awaits fresh exact-blob GPT 2 review and Claude's decision, and is not an adopted source policy.

- B1 v1.7 symbolic analysis plan — `lc518-150/review-v1.2/b1-m1-joint-incidence-feasibility/B1_ANALYSIS_PLAN_2026-11-14_v1.7.md`, blob `8c666e501a31726c728447d155045c0b20adc178`.
- v1.7 acceptance record — `lc518-150/review-v1.2/b1-m1-joint-incidence-feasibility/GPT_ACCEPTANCE_RECORD_B1_ANALYSIS_PLAN_V1.7_2026-11-14.md`, blob `ea51d72f4f85c5d832d72add561b4c93472c364a`.
- 78-row recovery record — `reviews/analytical-validity-2026-11-18/B1_78_ROW_IDENTITY_RECOVERY_2026-11-21.md`, blob `b35de072adf02fe0539629eba7f6ec7ed6656e62`.
- Owner identity-acceptance addendum — `reviews/analytical-validity-2026-11-18/B1_IDENTITY_ACCEPTANCE_ADDENDUM_2026-11-22.md`, blob `b5d8f03dfcb4120c534cbac2ed13de1dee145986`.
- v3 78-ID JSON manifest — `reviews/analytical-validity-2026-11-18/B1_78_CANONICAL_ID_MANIFEST_2026-11-21_v3.json`, blob `4d2dfe3cf103f210c63b1e9476edf9b9fecfd131`.
- v3 78-ID CSV manifest — `reviews/analytical-validity-2026-11-18/B1_78_CANONICAL_ID_MANIFEST_2026-11-21_v3.csv`, blob `d9d85a6672bdb125469fe838614c94157616f7d7`.
- v3 78-ID audit — `reviews/analytical-validity-2026-11-18/B1_78_IDENTITY_AUDIT_2026-11-21_v3.md`, blob `87e1fba0d0a2528caa766aa9785bfed41a9119cf`.
- Proposed H6 canonical-outcome decision (DRAFT FOR CLAUDE REVIEW — NOT ADOPTED) — `reviews/analytical-validity-2026-11-18/LC518_B1_H6_CANONICAL_OUTCOME_DECISION_2026-12-05.md`, blob `f72e440289796a5c928afa8fe18fcd0d2cd7feaa`.
- Proposed measurement/D6 addendum (DRAFT FOR CLAUDE REVIEW — NOT ADOPTED) — `reviews/analytical-validity-2026-11-18/LC518_B1_MEASUREMENT_AND_D6_ADDENDUM_2026-12-05.md`, blob `e65b2991e0d1d94bb4cd9a2e341cbeb850371cf3`.
- Stage 2 v3 proposal — `reviews/LC518_CoinChange_Preflight_Review_2026-12-01/STAGE2_EXECUTION_AND_STATUS_POLICY_V3_DRAFT_2026-12-05.md`, current Git blob `843fd47c7e4ea4cdbb84f2d35dad878b7962b0e7` at PR #26 head `a76eefc4e95db60fe87798e53a37f406c0ef4171`; contingent, awaits fresh exact-blob GPT 2 review and Claude's decision, and is not adopted. Stage 2 v2 is retained as its historical predecessor.
