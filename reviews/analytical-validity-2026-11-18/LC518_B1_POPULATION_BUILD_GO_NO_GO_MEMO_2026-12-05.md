# LC518 B1 population-build GO/NO-GO memorandum

**Decision status: CLAUDE-ADOPTED NO-GO — effective 2026-12-05. This memorandum records the adopted present-design population-build NO-GO and the Branch G ruling; the two requested editorial corrections are included in this revision, which remains subject to final review. NO POPULATION BUILD OR EXECUTION IS AUTHORIZED.**

**Decision question:** Does the currently available evidence and the currently specified B1 design justify building a new real-solver population now?

**Claude's adopted decision:** **NO-GO on a population build from the present Stage 1 natural-solver output set or under the current incomplete Branch P proposal.** This is a no-go for the present evidence/design state, not a claim that every future population-construction design is impossible. A future proposal would be a new, prospectively specified design and would require a separate affirmative Claude decision.

**Decision boundary:** B1 v1.7 remains an accepted symbolic analysis plan, not an execution GO. Stage 2 v3 is a contingent policy draft, not adopted; Claude has accepted the 78-record Y policy in substance, but its aligned final text is not yet adopted with Stage 2 v3. Memory enforcement remains NOT VERIFIED and output transport remains BLOCKED. Stage 2 engineering and hostile-fixture work are parked under the adopted NO-GO unless a separate reopening proposal meets §8 and Claude affirmatively reopens the work. This memorandum creates no manifest, parent roster, mutation allocation, candidate variant, diagnostic vector, Y matrix, or inferential result.

## 1. Decision summary

The current evidence does not justify building a population for confirmatory B1 analysis.

The core problem is not simply that Stage 1 stopped early. The 15 valid candidate source texts extracted before the stop were all byte-identical and had identical normalized ASTs. Thus the partial generation run supplied **one unique solver source body**, not 15 distinct bodies. It supplied no observed solver correctness outcomes, no diagnostic failure vectors, no \(C_D\) variation, no version-level \(q/Z\) assignments, no parent-family structure, and no evidence that the frozen B1 support conditions can be met.

The formal 30-request diversity screen was **not evaluated**, because the run terminated before 30 requests. The evidence must not be described as a completed screen failure or a completed screen pass. The 15/15 identity finding is narrower but decisive for the current proposal: the 15 valid outputs do not constitute a diverse population from which the B1 parent/version/cell support could be established.

The inferential design also has unresolved structural choices:

- Claude's current ruling makes Branch G unavailable for targets consisting of existing LC518 solver bodies; the Rev 1.1 stratum loadings are properties of the code, not a design feature that can be made constant by choosing an allocation.
- Branch P is not an equivalent repair of Branch G. It conditions on each parent-cell's within-cell concentration multiset and tests a narrower within-parent assignment question, not the original global B1 hypothesis.
- Branch P's target, model, refitting/scoring rule, finite multiplicity table, active-block support, fold-level estimability, and admissible reference-set resolution have not been fully fixed for a real population.
- Until those are fixed before a manifest, Branch D is the only defensible inferential disposition: descriptive reporting, with no confirmatory permutation test or p-value.

**Adopted action:** do not construct/acquire parents, allocate mutations, generate variants, or build a candidate population under the present design. Do not try to repair the terminal Stage 1 run. Reconsider only after a fully specified alternative target and population-generation design has independently demonstrated its pre-outcome support and resolution feasibility and after the Stage 2 and Y-policy gates are adopted and technically passed.

## 2. Verified Stage 1 evidence and its meaning

### 2.1 What the committed status record says

The operative Stage 1 final-status addendum is:

`reviews/LC518_CoinChange_Preflight_Review_2026-12-01/ADDENDUM_STAGE1_FINAL_STATUS_2026-12-02.md`

Git blob: `cd7777c5031ae3d7d850e6ecd850afabca0c2740`, read from master at commit `95d1a7dd13c97045af01dead1bb548e2759f7b29`.

It records:

- 30 requests were planned and 17 were started.
- 15 responses met the frozen valid-completion rule.
- Attempt 16 was rejected as invalid candidate content because it had two nonempty visible non-thought text parts and did not meet the one-admissible-text-part collector rule.
- Attempt 17 ended with HTTP 429 `RESOURCE_EXHAUSTED`; collection stopped.
- There were no retries or replacements; the run is terminal and no restart/replacement is permitted.
- Stage 1 is closed as a terminal partial exploratory generation run.
- The formal state is `NOT_EVALUATED_COLLECTION_STOPPED`, not a pass/fail decision on the diversity screen.
- No candidate execution, Sandbox candidate run, correctness scoring, Y matrix, fitting, or scientific inference occurred.

### 2.2 The 15 valid outputs provide one source body

The same addendum distinguishes raw response bytes from extracted candidate source:

| Quantity | Recorded result |
|---|---|
| Raw response files | 15 distinct SHA-256 values |
| Valid extracted candidate source texts | 15 |
| Distinct extracted source texts | 1 |
| Common extracted-source SHA-256 | `aa60245556890df1e96f2b0cdcc4f9c262b44f71a7f8692ccb17cbcf7859eac2` |
| Distinct normalized ASTs | 1 |
| Common normalized-AST SHA-256 | `2ac2798fbcbfb1698f3d12be000a136c7771ca6c6373efada5efb3d31d20b3f9` |

The source texts were byte-identical, and their location-free normalized ASTs were also identical. Different raw model response hashes do not create distinct solver bodies when the extracted candidate source is the same.

The Stage 1 evidence therefore supports this narrow statement:

**Among the 15 valid outputs from the terminal partial generation run, there was no source-level or normalized-AST diversity.**

It does **not** show:
- that the 15 bodies were correct or incorrect;
- that the bodies were executed;
- that they generated distinct diagnostic failure vectors or distinct \(C_D\) values;
- that they instantiate 15 independent parent implementations;
- that a mutation identity \(q\), family \(Z\), or parent grouping can be assigned from response-attempt identity;
- that a future, differently designed generator or source-acquisition mechanism could never yield distinct bodies.

Do not count the 15 generation attempts as 15 independent parents or solver implementations. Attempt IDs are not parent identities, and identical source is not independent implementation diversity.

### 2.3 Why this matters to the B1 estimand

B1's target is version-level correctness across 78 canonical held-out identities, predicted by the distribution of diagnostic failures through \(C_D\), under exact cell, parent, and LOPO support constraints. It requires actual version-level diagnostic outcomes and held-out correctness outcomes. The Stage 1 run produced neither.

Without distinct solver bodies and a prospectively defined parent/mutation structure, the 15 source responses cannot establish:
- multiple eligible parents;
- mutation identities and parent-family strata;
- exact cells \((q,Z,k_{\mathrm{fail}},k_{\mathrm{unresolved}})\);
- within-cell or within-parent \(C_D\) variation;
- the held-out binary outcome vectors \(Y_{v,r}\);
- any support or resolution condition for the confirmatory reference procedure.

The Stage 1 result is therefore not merely a small sample of a measured concentration/correctness relationship. It has no measured relationship at all.

## 3. Frozen B1 requirements the proposed population would have to satisfy

The accepted B1 v1.7 plan is a symbolic analysis plan. Its primary unit is version \(\times\) canonical held-out identity \(Y_{v,r}\), where \(r\) indexes the fixed 78-identity public development bank. It does not imply that 15 repeated source texts become 15 independent version/parent units.

For every eligible exact cell, the design must respect the accepted B1 structure and support rules, including:
- exact cell \((q,Z,k_{\mathrm{fail}},k_{\mathrm{unresolved}})\), with \(q\) an individual mutation identity and \(Z\) its parent family;
- \(k_{\mathrm{fail}}\ge2\) for primary eligible cells;
- at least three parent groups and at least two distinct record-primary \(C_D\) values in the eligible support;
- each LOPO training fold must satisfy the frozen \(G_{\mathrm{train}}\ge2\), \(D_{\mathrm{train}}\ge2\), and \(W_{C,\mathrm{train}}>0\) conditions;
- fixed, identical scored rows and the frozen v1.7 baseline/enriched fitting and scoring procedures;
- no pooling, fallback, result-driven support relaxation, or post-outcome changes.

These are not administrative targets that can be filled by copying one source body into multiple attempt IDs. The population generator must genuinely instantiate the relevant distinct parent/version/mutation and outcome structure.

The exposure measurement basis also must remain correct:
- record-level \(N=64\) is the B1 primary diagnostic exposure basis;
- canonical-level \(N=60\) is a measurement/support sensitivity only, not a second predictive model or confirmatory test;
- when \(k_{\mathrm{fail}}=0\), \(C_D\) is undefined, not numeric zero.

The held-out 78 canonical identities are the outcome rows. The diagnostic N=64/N=60 records are the exposure measurements. These are distinct banks and must not be conflated.

## 4. Branch G: unavailable for the existing real-solver target

The adopted V1 design note is a decision framework only; it does not validate or authorize Branch G.

Branch G requires a construction-level argument that the joint cross-parent label assignment is uniform over the declared distinct rearrangements under the required conditional law. The proof burden includes the inherited Rev 1.1 parent effects and stratum-varying loadings, mutation response, shared lineage/random streams, and screening/replacement. Iid draws from a generator alone do not establish the required joint conditional assignment law.

**Claude's Branch G ruling, recorded by adoption of this memorandum:** Branch G is unavailable for any target made of existing LC518 solver bodies. The Rev 1.1 stratum loadings are properties of the code, and a design cannot entail them being constant. Branch G remains meaningful only for synthetic datasets such as the N-controls, each of which still requires a separately specified and reviewed synthetic target and assignment mechanism.

This ruling is consistent with the adopted V1 note's requirement that, for existing or uncontrolled LC518 parent implementations, Branch G is unavailable when the construction-level proof cannot be made. The ruling does not imply that every synthetic design is valid; the synthetic target and its assignment mechanism still require a separate prospective specification and review.

Consequently, a new population built from existing real solver bodies cannot proceed under Branch G merely by relabeling, resampling, or assigning new parent IDs. That would not repair the missing exchangeability argument.

## 5. Branch P: different question; current specification does not justify a build

Branch P restricts rearrangements to within-parent/exact-cell blocks. It preserves each parent-cell block's \(C_D\) multiset and randomizes which version within that parent-cell receives a value.

This is not a computational variant of Branch G. It conditions on within-parent concentration multisets and preserves between-parent concentration differences and their association with outcomes. It therefore cannot test the original global B1 null of no incremental predictive content through any channel.

At most, Branch P can answer a separately declared **within-parent assignment** question. That question would need to distinguish within-parent deviations from between-parent summaries, define exactly what the model conditions on or predicts with, and specify how the held-out parent's predictor values are obtained without using its correctness outcomes.

### 5.1 What remains to be specified before a Branch P build

A build is not justified until a single reviewed design contains all of the following before any manifest:

1. **Target and estimand:** an explicit within-parent question and an explicit statement that it is not the original global B1 target.
2. **Model:** exact baseline and enriched model matrices, the treatment of between-parent parent-cell means, within-parent-centered predictors, contrast coding, and the held-out parent prediction rule.
3. **Refitting/scoring:** exact LOPO construction, identical scored rows, fitting/convergence/separation rules, score, statistic, and handling of any unavailable fold.
4. **Population mechanism:** investigator-controlled parent-generation and version/identity assignment, including source lineage, random-stream, mutation-response, and screening/replacement rules.
5. **Finite multiplicity table:** fixed per-parent version counts and per-identity multiplicities, from which the maximum parent-cell block sizes can be derived. The current frozen design gives no finite numerical maximum block size; it must not be guessed from a retired five-version structure.
6. **Outcome-blind support rule:** parent-cell active-block criteria, per-fold training support, and positive within-parent variation, all frozen before the manifest and independent of \(Y\).
7. **Fold-level estimability:** full baseline rank and the predeclared within-parent term adding exactly its required rank in every LOPO training fold; no relying on Firth correction to repair exact rank deficiency.
8. **Reference law and selection event:** affirmative proof that the within-parent/cell assignment law is uniform over its own distinct admissible rearrangements, with complete audit-equality conditions and no result-driven branch selection.
9. **Resolution:** compute or rigorously lower-bound the distinct admissible reference-set size under Branch P's own \(\Omega_P\). The adopted v1.7 two-sided \(\alpha=0.05\) rule requires at least 40 distinct admissible joint arrangements for any rejection to be possible. Forty is necessary, not sufficient. Monte Carlo repetitions do not create additional distinct arrangements.
10. **Mode and feasibility:** apply the v1.7 exact/Monte Carlo mode threshold to Branch P's own \(|\Omega_P|\), not Branch G's global \(|\Omega|\); pin the computational feasibility decision before any outcomes.

None of these conditions is established by the 15 identical Stage 1 source texts. None is established by the fact that the 78 held-out canonical identities are available. The existence of a fixed outcome bank is not evidence that a proposed solver population has the parent, mutation, concentration, and outcome support required by Branch P.

### 5.2 Present Branch P disposition

The adopted V1 note records Branch P's support and estimability gates as a decision framework. It explicitly leaves Branch P neither proved empty nor proved non-vacuous under the current symbolic counts and requires a finite multiplicity table before a build.

No real population has been constructed to test those gates. There is no admissible \(\Omega_P\) or \(\Omega_{P,\mathrm{adm}}\) count to report, no 40-arrangement certificate, and no fold-level real-population design matrix to evaluate.

**Branch P therefore does not presently justify a population build.** It could be reconsidered only as a distinct, prospectively specified within-parent project after the above requirements are fully resolved and independently reviewed. That is a new target decision, not approval to proceed under B1 as written.

## 6. Branch D: descriptive only

If Branch G cannot be justified for the intended target and Branch P's separate validity/support conditions are not both met, the V1 design ladder leaves Branch D: descriptive reporting only.

Branch D does not produce a confirmatory permutation p-value. It does not establish predictive content, a concentration mechanism, or the B1 hypothesis. It does not authorize new candidate execution by itself; execution still depends on the separate Stage 2 policy, engineering gates, Y policy, and any required GO.

For the current evidence state, even a new source-only structural review of the 15 Stage 1 bodies would be exploratory and would have only one distinct extracted source body to inspect. The Stage 1 README separately requires that any such structural review be preregistered before Stage 2, and that it must not execute candidates or assign correctness labels. This does not provide a reason to construct a population.

## 7. Independent execution and outcome prerequisites

Even if a future population design were scientifically justified, it cannot be built or executed under the current operational state.

The Stage 2 v3 execution/status policy is a contingent draft, not adopted. The three Stage 2 engineering blockers remain:
1. **Memory enforcement — NOT VERIFIED.** The integrated notification-threshold/hard-cap design, burst behavior, termination race, nested-job accounting, and VM headroom test have not passed.
2. **Output capture — BLOCKED.** No supervisor-only guest-to-host evidence transport has been demonstrated. A writable host mapping remains prohibited for untrusted candidate code.
3. **Timeout/memory outcome policy — NOT ADOPTED.** The Stage 2 v3 proposal remains under Claude review; all numeric production limits remain unspecified.

The all-78 Y policy is accepted in substance by Claude, including binary-only mapping, resource-cause FAIL to Y=0, narrow UNRESOLVED, H6 NOT OBSERVED precedence, and the all-78 rule. Its final written policy remains contingent until aligned with and adopted alongside Stage 2 v3. No actual solver outcome has been coded. The Stage 1 partial outputs contain no correctness outcomes. No Luna task is assigned. No engineering gate work is authorized while the population-build NO-GO remains in force.

The separate Stage 2 engineering gates, source-only structural preregistration, Y-policy adoption, and execution authorization are prerequisites, not work that can be assumed to occur as part of population construction.

## 8. Decision and conditions for reconsideration

### Adopted disposition

**NO-GO for a B1 real-solver population build under the present candidate set and present Branch P specification. This decision is adopted and effective 2026-12-05.**

The grounds are cumulative:

- Stage 1 produced one unique solver body among 15 valid outputs, with its formal diversity screen unevaluated;
- the current source set does not supply real parent/version/mutation diversity or observed diagnostic/outcome variation;
- Branch G is unavailable for existing real LC518 solver bodies under the adopted ruling in §4;
- Branch P asks a narrower within-parent question, but its exact target/model/refit/multiplicity/support/resolution specification is incomplete;
- Branch D is descriptive only;
- Stage 2 v3 and the aligned all-78 Y policy remain contingent pending exact-blob adoption; the engineering memory/output gates remain NOT VERIFIED / BLOCKED and parked.

### What could reopen the decision

A future proposal may be considered only if it does all of the following before any manifest or candidate execution:

1. states whether it is a new natural-solver generation study, a synthetic N-control, or a distinct within-parent Branch P target;
2. establishes genuinely distinct and traceable parent source bodies and prospectively controlled version/mutation identities rather than treating repeated requests or identical code as independent parents;
3. specifies its population-generation and assignment mechanism, finite multiplicity table, support rules, fold-level estimability, and exact resolution gate;
4. shows that the actual declared target and model are coherent with the chosen branch and that its reference law is justified;
5. passes the separately adopted Stage 2 execution policy's memory, output, timeout, process, storage, and evidence-capture gates;
6. has a complete adopted all-78 Y policy and a pre-outcome outcome-collection/analysis plan;
7. receives a separate affirmative Claude decision on whether the redesigned target justifies building at all.

A new generation design is not a continuation or restart of Stage 1. The existing partial run is terminal; its attempts, raw responses, source files, and hashes remain unchanged. No retry, replacement, or extension of that run is proposed.

## 9. What this memo does not claim or authorize

This memo does not claim:
- that the 15 identical outputs were correct or incorrect;
- that the formal Stage 1 diversity screen failed;
- that every future generation mechanism is incapable of producing diverse solvers;
- that Branch P is mathematically impossible;
- that no synthetic population can be built under a separately specified N-control;
- that the 78 held-out identities contain any observed candidate outcomes;
- that the concentration hypothesis has been tested or refuted.

It does not authorize a manifest, parent acquisition, variant generation, mutation allocation, population build, solver execution, outcome coding, Y matrix, fitting, permutation, calibration, simulation, or publication of a scientific conclusion.

**End of memorandum. Claude's present-design population-build NO-GO is adopted and effective 2026-12-05. This memorandum records that decision and the associated Branch G ruling. The PR remains open/draft and unmerged pending final documentary review; no master change is made here.**

## 10. Source records

Repository files read from master commit `95d1a7dd13c97045af01dead1bb548e2759f7b29`:

- Stage 1 terminal partial-run status: `reviews/LC518_CoinChange_Preflight_Review_2026-12-01/ADDENDUM_STAGE1_FINAL_STATUS_2026-12-02.md`, blob `cd7777c5031ae3d7d850e6ecd850afabca0c2740`.
- Stage 1 review scope/prerequisite: `reviews/LC518_CoinChange_Preflight_Review_2026-12-01/README.md`, blob `8218a4020fa716418d77872f0748feea23c964aa`.
- Adopted V1 exchangeability decision framework: `reviews/analytical-validity-2026-11-18/LC518_B1_V1_EXCHANGEABILITY_DESIGN_NOTE_2026-12-05.md`, blob `4723ba7dbe5c91af322788ef04d04f7508984541`. This is a framework only; neither Branch G nor Branch P is validated or authorized.
- Adopted B1 measurement/D6 record: `reviews/analytical-validity-2026-11-18/LC518_B1_MEASUREMENT_AND_D6_ADDENDUM_2026-12-05.md`, blob `e65b2991e0d1d94bb4cd9a2e341cbeb850371cf3`.
- Adopted H6 canonical-outcome record: `reviews/analytical-validity-2026-11-18/LC518_B1_H6_CANONICAL_OUTCOME_DECISION_2026-12-05.md`, blob `f72e440289796a5c928afa8fe18fcd0d2cd7feaa`.
- B1 v1.7 symbolic analysis plan: `lc518-150/review-v1.2/b1-m1-joint-incidence-feasibility/B1_ANALYSIS_PLAN_2026-11-14_v1.7.md`, blob `8c666e501a31726c728447d155045c0b20adc178`.
- B1 v1.7 acceptance record: branch `gpt/b1-m1-rev1.2-review-chain-2026-11-14`, blob `ea51d72f4f85c5d832d72add561b4c93472c364a`. It accepts v1.7 as a symbolic analysis plan only, not execution GO.
- 78 canonical identity recovery: `reviews/analytical-validity-2026-11-18/B1_78_ROW_IDENTITY_RECOVERY_2026-11-21.md`, blob `b35de072adf02fe0539629eba7f6ec7ed6656e62`.
- Owner identity acceptance: `reviews/analytical-validity-2026-11-18/B1_IDENTITY_ACCEPTANCE_ADDENDUM_2026-11-22.md`, blob `b5d8f03dfcb4120c534cbac2ed13de1dee145986`.

**Documentary record of Claude's Branch G ruling:** by adopting this memorandum's NO-GO disposition on 2026-12-05, Claude records the ruling stated in §4: Branch G is unavailable for existing real LC518 solver bodies and remains meaningful only for separately specified synthetic targets such as N-controls. The ruling is recorded by adoption of this memorandum, not solely by reference to the prior review message. The PR remains open/draft and unmerged pending final documentary review; the two requested editorial corrections are included in this revision.
