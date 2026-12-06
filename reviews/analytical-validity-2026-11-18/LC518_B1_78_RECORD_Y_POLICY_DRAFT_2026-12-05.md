# LC518 B1 78-record Y outcome-coding policy

**Status: DRAFT FOR CLAUDE REVIEW — NOT ADOPTED. NO Y MATRIX OR OUTCOME CODING IS AUTHORIZED.**

**Scope:** Propose one complete outcome-coding rule for every version × canonical identity in the fixed 78-record B1 public development bank. This draft uses the accepted B1 identity source and adopted H6 two-presentation mapping. It does not alter B1 v1.7, create a Y matrix, inspect any solver outcome, or authorize execution.

**Dependency:** This policy assumes that a future Stage 2 execution/status policy is separately adopted and all engineering gates pass. Stage 2 v2 is currently a draft, not an operative policy. This Y proposal is also non-operative until Claude explicitly adopts it.

## 1. Decision requested and proposed primary choice

B1 v1.7 fixes a binary response model with:

\[
Y_{v,r}\in\{0,1\},
\]

where \(Y_{v,r}\) is the correctness outcome for mutant version \(v\) on canonical held-out development identity \(r\). The model, scoring rule, and inferential procedure were accepted as a symbolic plan; the present gap is how raw execution events become a canonical status and then a binary response.

**GPT 1 proposal: retain the existing binary B1 outcome model as the sole primary model. Do not introduce a three-category model in this study.**

Proposed mapping:

- canonical PASS \(\rightarrow Y=1\);
- canonical FAIL \(\rightarrow Y=0\);
- canonical UNRESOLVED \(\rightarrow\) no binary Y value;
- infrastructure failure remaining after the permitted re-execution policy \(\rightarrow\) NOT OBSERVED, with no binary Y value.

A cause-coded bounded-resource FAIL (for example, verified wall-time, memory-budget, output-byte, process-count, guest-disk/temp, or handle limit breach) maps to \(Y=0\) under this proposal, just like a wrong answer or candidate exception. The cause code is retained and reported separately. The resulting estimand is **correctness under the single frozen execution/resource profile**, not a claim that the candidate's mathematical function would necessarily be wrong with unlimited resources. This operational scope must be accepted explicitly; it must not be implied by a generic label such as “semantic incorrectness”.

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

This section assumes the future adoption of the Stage 2 v2 policy or a Claude-approved successor. It does not independently authorize a retry or candidate execution.

For each candidate/version and each raw held-out presentation, preserve every attempt with its unique attempt ID, input/source/profile hashes, release phase, terminal events, raw streams, and retry decision.

### 3.1 Valid terminal candidate outcomes

A final valid attempt may have one of three candidate outcomes:

- PASS;
- FAIL, including a cause-coded resource-budget FAIL under the frozen bounded execution contract;
- UNRESOLVED.

Once one of these valid outcomes is recorded, it is terminal for that logical invocation. Never re-execute a valid PASS, FAIL, or UNRESOLVED result.

### 3.2 Infrastructure-invalid attempts and retries

INFRASTRUCTURE_FAILURE is not a candidate outcome and never enters the H6 tri-state aggregation directly.

A PRE_RELEASE infrastructure failure or a qualifying POST_RELEASE external-substrate failure may be re-executed only under the adopted Stage 2 policy: fresh environment, identical candidate source, exact same input, same oracle identity, identical frozen profile, a predeclared bounded attempt count, and a trigger based solely on independent substrate evidence. Candidate output, candidate result, oracle mismatch, or an outcome score cannot trigger a retry.

If a permitted re-execution produces a valid PASS, FAIL, or UNRESOLVED result, use that resolved candidate outcome for canonical mapping and retain all earlier failed attempts. Re-execution does not erase or decrement the PRE_RELEASE/POST_RELEASE infrastructure event counts.

If the permitted attempts are exhausted without a valid candidate outcome, the raw presentation remains NOT OBSERVED with its infrastructure phase/reason. Do not convert it to FAIL or UNRESOLVED.

### 3.3 POST_RELEASE infrastructure failure

A POST_RELEASE infrastructure event is potentially informative missingness. Candidate code may cause or materially induce output-storage pressure, guest-disk/temp exhaustion, process/handle growth, CPU starvation, or disruption of the candidate-side execution/capture path.

Therefore:

- A verified breach of an adopted candidate resource limit is a cause-coded FAIL, not infrastructure missingness.
- A POST_RELEASE infrastructure failure without sufficient evidence to attribute a frozen candidate resource-limit breach remains NOT OBSERVED.
- Such an event is never assumed missing-completely-at-random or ignorable by default.
- Report its frequency by candidate/version and held-out stratum, including whether an allowed external-substrate retry recovered a valid outcome.
- Do not silently drop the affected row, use resolved-only complete cases, or code it as 0.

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

The adopted H6 record is:

`reviews/analytical-validity-2026-11-18/LC518_B1_H6_CANONICAL_OUTCOME_DECISION_2026-12-05.md`

Git blob: `f72e440289796a5c928afa8fe18fcd0d2cd7feaa`; SHA-256: `366fdf529888e01b308085cd54085f10a5ae49d7abcfe98afc0f75eb0fb648ad`.

Its tri-state aggregator accepts only two raw statuses in \(\{PASS,FAIL,UNRESOLVED\}\):

- canonical FAIL if either presentation is a definite FAIL;
- canonical PASS only if both presentations are PASS;
- canonical UNRESOLVED otherwise.

**R6 infrastructure interface:** if either raw H6 presentation remains INFRASTRUCTURE_FAILURE/NOT OBSERVED after the permitted retry policy, the H6 canonical identity is **NOT OBSERVED**, not PASS, FAIL, or UNRESOLVED, until a valid re-execution resolves that presentation. This NOT OBSERVED rule takes precedence over the tri-state aggregation. In particular, a FAIL on one presentation does not permit the other, infrastructure-invalid presentation to be ignored.

Only when both raw H6 presentations have valid candidate outcomes is the adopted H6 tri-state map applied. Preserve both raw states and the direction of PASS/FAIL discordance. Do not select one ordering, average binary values, or use a single presentation as the primary result.

The adopted H6 map is not a general permission to collapse repeated inputs or other order variants; it applies only to H6-P01 and H6-P02.

## 5. Binary Y mapping and resource-cause failures

After canonical status is resolved:

| Canonical status | Proposed \(Y_{v,r}\) | Handling |
|---|---:|---|
| PASS | 1 | Correct result under the frozen execution profile |
| FAIL — semantic/result cause | 0 | Wrong/invalid result, candidate exception, or candidate crash |
| FAIL — bounded-resource cause | 0 | Verified wall-time, memory-budget, output, process, guest-disk/temp, handle, or adopted CPU-budget breach |
| UNRESOLVED | No binary value | Preserve as a candidate outcome; do not coerce or impute |
| NOT OBSERVED — PRE_RELEASE infrastructure | No binary value | Candidate outcome not observed; retain attempts/retries and phase |
| NOT OBSERVED — POST_RELEASE infrastructure | No binary value | Potentially informative missingness; never ignorable by default |

### 5.1 What resource-cause FAIL means

Under this proposal, every accepted Stage 2 cause-coded FAIL maps to zero in the primary binary model. Thus a timeout or memory/output-budget failure is not treated as a second kind of missing value. It is a failure to produce the required correct result within the single frozen execution contract.

This does **not** claim a semantic bug. Cause-specific reporting is mandatory, and interpretation must distinguish:

- semantic/result failures;
- candidate exceptions/crashes;
- wall-time failures;
- memory-budget failures;
- output-budget failures;
- process/disk/temp/handle failures; and
- other separately adopted resource causes.

The resource profile is part of the operational definition. Changing it changes which invocations are PASS/FAIL and can change \(Y\), the failure counts, \(C_D\), and the scientific target. The profile therefore must be fixed before any manifest, applied identically to comparable candidates/inputs, and never tuned using candidate outcomes.

If Claude does not accept resource-cause FAIL \(\rightarrow 0\) for the B1 primary endpoint, no outcome matrix may be built until an alternative response rule and its target/model implications are separately adopted.

### 5.2 UNRESOLVED is not a third binary value

UNRESOLVED is not 0, not 1, and not an integer category to pass into the existing binary likelihood. The existing v1.7 model has no general UNRESOLVED likelihood or response rule.

This proposal does not adopt a three-category model. A future three-category proposal would require a complete new model and review chain before outcomes are inspected. It cannot be added after seeing how many UNRESOLVED cases arise.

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
9. Verify all permitted retries and their external-substrate triggers; no retry after a valid candidate outcome.
10. Verify every H6 canonical outcome was computed only after both raw presentations resolved to valid candidate outcomes; otherwise mark NOT OBSERVED.
11. Verify the binary mapping: PASS=1, FAIL=0 (including cause-coded resource FAIL under the adopted rule); UNRESOLVED/NOT OBSERVED have no Y value.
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

This policy does not alter those model equations, the fixed 78-record target, the primary N=64 exposure basis, or the inferential procedure. It proposes only the missing conversion from valid raw execution evidence to a complete binary canonical outcome.

The interpretation is conditional on the adopted execution profile. A positive/negative outcome under this policy means pass/fail under those fixed limits; a memory/time/output FAIL must not be described as a proven semantic wrong answer. Report the cause composition with any predictive result.

The held-out bank is public development data, never sealed. This outcome policy does not establish a protected confirmatory set, solve the separate exchangeability/Branch P question, or create any empirical result.

## 11. Explicit open decisions for Claude

1. **Binary vs three-category:** adopt the existing v1.7 binary model as the sole primary outcome model, with no three-category alternative in this study, or specify a replacement before any outcome inspection.
2. **Resource-cause FAIL coding:** accept all valid cause-coded bounded-resource FAILs as \(Y=0\), with primary-cause and concurrent-event composition reported, or specify a different prospective target/response rule.
3. **UNRESOLVED:** confirm that it has no binary Y value, is never coerced/imputed/dropped, and makes the 78-row vector incomplete under the current v1.7 common-scored-set rule.
4. **Infrastructure and retries:** accept the PRE_RELEASE/POST_RELEASE separation, bounded substrate-only re-execution, NOT OBSERVED terminal state, and the rule that POST_RELEASE failures are potentially informative missingness.
5. **H6 R6 interface:** confirm that if either raw H6 presentation remains infrastructure-invalid after permitted re-execution, the canonical identity is NOT OBSERVED until that presentation is resolved; only two valid PASS/FAIL/UNRESOLVED statuses enter the adopted H6 tri-state aggregator.
6. **Cause reporting:** accept separate reporting by D1–D8 for diagnostic exposure and H1–H8 for held-out outcomes, with attempts separate from unique observations.
7. **All-78 rule:** accept that any unresolved/not-observed required row prevents a complete binary Y vector and that no resolved-only analysis is implicit.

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
- B1 v1.7 plan, recovery/identity records, owner identity acceptance, v3 manifests/audit, and adopted H6/D6 records were read from master commit `95d1a7dd13c97045af01dead1bb548e2759f7b29`.
- The v1.7 acceptance record was read from branch `gpt/b1-m1-rev1.2-review-chain-2026-11-14`, blob `ea51d72f4f85c5d832d72add561b4c93472c364a`.
- The Stage 2 v2 proposal was read from branch `gpt/stage2-execution-status-policy-draft-2026-12-05`; it remains a draft and is not an adopted source policy.

- B1 v1.7 symbolic analysis plan — `lc518-150/review-v1.2/b1-m1-joint-incidence-feasibility/B1_ANALYSIS_PLAN_2026-11-14_v1.7.md`, blob `8c666e501a31726c728447d155045c0b20adc178`.
- v1.7 acceptance record — `lc518-150/review-v1.2/b1-m1-joint-incidence-feasibility/GPT_ACCEPTANCE_RECORD_B1_ANALYSIS_PLAN_V1.7_2026-11-14.md`, blob `ea51d72f4f85c5d832d72add561b4c93472c364a`.
- 78-row recovery record — `reviews/analytical-validity-2026-11-18/B1_78_ROW_IDENTITY_RECOVERY_2026-11-21.md`, blob `b35de072adf02fe0539629eba7f6ec7ed6656e62`.
- Owner identity-acceptance addendum — `reviews/analytical-validity-2026-11-18/B1_IDENTITY_ACCEPTANCE_ADDENDUM_2026-11-22.md`, blob `b5d8f03dfcb4120c534cbac2ed13de1dee145986`.
- v3 78-ID JSON manifest — `reviews/analytical-validity-2026-11-18/B1_78_CANONICAL_ID_MANIFEST_2026-11-21_v3.json`, blob `4d2dfe3cf103f210c63b1e9476edf9b9fecfd131`.
- v3 78-ID CSV manifest — `reviews/analytical-validity-2026-11-18/B1_78_CANONICAL_ID_MANIFEST_2026-11-21_v3.csv`, blob `d9d85a6672bdb125469fe838614c94157616f7d7`.
- v3 78-ID audit — `reviews/analytical-validity-2026-11-18/B1_78_IDENTITY_AUDIT_2026-11-21_v3.md`, blob `87e1fba0d0a2528caa766aa9785bfed41a9119cf`.
- Adopted H6 canonical-outcome record — `reviews/analytical-validity-2026-11-18/LC518_B1_H6_CANONICAL_OUTCOME_DECISION_2026-12-05.md`, blob `f72e440289796a5c928afa8fe18fcd0d2cd7feaa`.
- Adopted measurement/D6 addendum — `reviews/analytical-validity-2026-11-18/LC518_B1_MEASUREMENT_AND_D6_ADDENDUM_2026-12-05.md`, blob `e65b2991e0d1d94bb4cd9a2e341cbeb850371cf3`.
- Stage 2 v2 proposal — `reviews/LC518_CoinChange_Preflight_Review_2026-12-01/STAGE2_EXECUTION_AND_STATUS_POLICY_V2_DRAFT_2026-12-05.md`, created on the separate Stage 2 review branch; not adopted.
