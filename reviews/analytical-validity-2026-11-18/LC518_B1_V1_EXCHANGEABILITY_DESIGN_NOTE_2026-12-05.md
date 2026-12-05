# B1 V1 pre-manifest exchangeability design note and decision ladder

**Date:** 2026-12-05  
**Status:** DRAFT FOR CLAUDE REVIEW — NOT ADOPTED  
**Scope:** Pre-manifest decision rule for the B1 confirmatory reference procedure  
**Record type:** Review design note; no amendment to B1 v1.7 is adopted here

## 0. Purpose and status

Claude adopted GPT 1's four-part pre-manifest criterion for defending V1 and requested this review note and decision ladder:

1. use the global within-cell permutation only if the construction affirmatively entails V1;
2. otherwise consider a parent-aware procedure only if pre-stated within-parent C_D-variation criteria hold;
3. otherwise declare the confirmatory test unavailable and report descriptively.

Claude's review of the prior version at head `a4e902c924a1b55b67d39e2448b2604a9ca7a297` was **NOT PASS**. This reissue addresses the remaining findings but does not claim that Branch G or Branch P is valid, accepted, or authorized. The note remains a design proposal, is not an amendment to B1 v1.7, and is not an execution GO. Parent-blocking is not presumed to cure non-exchangeability.

## 1. What V1 requires

B1 v1.7 §5.2 permutes the supplied version-level C_D labels within exact cells c=(q,Z,k,ell). Parent identities, version identities, raw diagnostic vectors, cell membership, and the 78-record outcome vectors remain attached to their original versions. The procedure conditions on the realized within-cell C_D multisets and on the complete design-only selection event.

For the global reference distribution to be valid, V1 requires more than equal marginal distributions. Conditional on the design, exact cell, realized within-cell multiset of C_D labels, and the declared full selection event, the **joint** assignment law of those labels across all versions in the cell must be uniform over the distinct cross-version rearrangements, and independent of the attached outcome vectors under H0_perm. Equivalently, the joint law must be invariant to every distinct permutation of the labels across the cell's versions, including permutations that move labels between different parents.

The construction argument must establish both:

1. **Joint permutation invariance:** every distinct cross-version rearrangement allowed by the frozen cell has the same conditional probability; dependencies among labels do not create parent-, lineage-, or version-specific assignment weights.
2. **Outcome independence under the null:** conditional on the declared cell/design and realized multiset, the joint label assignment carries no information about the attached outcome vectors under the stated H0_perm.

Equal one-version marginals, common mutation scripts, independent random seeds, balanced parent counts, preserving clustered outcome vectors during permutation, or a non-significant heterogeneity test are not proofs of either condition. The argument must follow from the actual population-construction and assignment mechanism, not from a diagnostic test performed after the manifest exists.

### 1.1 Parent-heterogeneity counterexample

Consider two parents A and B in the same exact cell (q,Z,k,ell), receiving the same nominal mutation identity under independent recorded seeds. Parent A has parser/control-flow behaviour that places failures disproportionately in D1; parent B has behaviour that spreads failures across strata. Suppose parent characteristics also affect held-out correctness. The two parents can have the same q,Z,k,ell and the same marginal support while the conditional distribution of their version-level C_D labels differs by parent and is associated with their attached outcome vectors.

A global permutation that moves A's and B's C_D labels across parents is then not uniform under the actual assignment mechanism. The shared family label Z does not make the parent implementations exchangeable. This counterexample is enough to show why the current repository cannot treat V1 as automatic; it is not a claim that this particular mechanism has been observed in LC518 data.

### 1.2 D6 pair dependence is a distinct issue

The two D6 records inside one version are dependent presentations of one canonical diagnostic input. That within-version dependence invalidates an independent-record model for D6 calibration, but it does not by itself prove or disprove global V1. V1 concerns the assignment law of the resulting version-level C_D labels across versions and parents. A valid global construction could, in principle, include a common joint D6 pair-state law and still yield cross-parent exchangeable version-level labels independent of outcomes. That requires an affirmative joint-law argument; it cannot be inferred from the existence of a pair-level model.

## 2. Decision ladder

### Branch G — global within-cell permutation

Use the B1 v1.7 global permutation only if, before any manifest or outcome exists, a written construction argument shows that the joint distribution of version-level C_D labels satisfies both conditions in §1 for every confirmatory exact cell.

**The proof must come from a parent-generation and assignment mechanism controlled by the experimenter, but independent parent draws from one generator are not sufficient by themselves.** Existing real solver bodies are code artifacts whose internal implementation and parent-by-stratum response the design does not control. Their exchangeability cannot be entailed by assigning a common mutation name, reusing a script, setting independent seeds, or balancing counts.

The frozen inherited population model in Rev 1.1 §2.5 includes shared parent effects \((\theta_g,\varphi_g)\) across versions and stratum-specific loadings, including \(\gamma_s^F\theta_g\) and \(\gamma_s^U\varphi_g\). Even if parent effects are sampled independently and identically across parent IDs, conditioning on the realized parents and exact cells can leave parent-specific diagnostic allocation laws when these loadings vary across strata. Common parent offsets may cancel under the stated conditioning, but that cancellation does not establish that the stratum-varying terms cancel. A Branch G argument must derive the actual conditional joint law under the complete Rev 1.1/Rev 1.4 construction, including these inherited parent-coupling terms; it cannot stop at an iid-parent assertion.

The proof must therefore be derived from a prospectively specified, investigator-controlled parent-generation mechanism **and** version/identity assignment, and must show that the mechanism entails uniformity over every distinct cross-parent rearrangement conditional on the realized within-cell multiset and full selection event. It must also establish the relevant relationship to the held-out outcomes under the null. The actual algebra or probability argument must address the inherited parent effects and stratum loadings, shared lineage/random streams, parent-specific mutation response, and screening/replacement. Merely naming a generator is not enough. If the intended target consists of existing or otherwise uncontrolled LC518 parent implementations and no such construction-level proof is available for those bodies, Branch G is unavailable for that target.

**Separate null truth from reference-law validity.** These are different failure modes:

- If parent-dependent \(C_D\) assignments are associated with the attached outcome vectors conditional on the exact cell, the no-incremental-prediction null is false through a parent-linked predictive channel. A rejection can then be a genuine rejection of the no-predictive-content null, but it is **unattributable to a direct concentration mechanism** without the separate channel analysis required by v1.7 §5.6. This is not a size distortion under a true no-prediction null.
- If the parent-dependent diagnostic assignment law is non-exchangeable but is outcome-irrelevant conditional on the exact cell, the no-predictive-content null may be true while the required uniform reference law is false. A rejection can then reflect size distortion from a miscalibrated reference distribution. Branch G's proof burden specifically includes ruling out or correctly modeling this outcome-irrelevant parent-dependent assignment heterogeneity under the null.

An investigator-controlled generator also defines the population it generates. A generated parent population is **not automatically the LC518 target population**. Any claim that it represents the intended LC518 target requires an explicit, pre-outcome population correspondence argument; otherwise it is a distinct synthetic/generated target and must be labelled as such. It cannot be substituted silently for the existing LC518 parent-implementation target.

The proof must address, at minimum:

- parent-specific mutation response and parent-by-stratum failure placement;
- variant-generation rules and whether they differ by parent or lineage;
- shared ancestry, shared code, common random streams, or dependencies between versions;
- any screening, replacement, or exclusion that depends on realized diagnostics;
- D6's joint ordered-pair response and any parent-by-order effect;
- any route linking diagnostic label assignment to held-out correctness under H0_perm.

The proof must establish the joint uniform assignment law conditional on the realized multiset and full selection event. It is not enough to show that the same generator or mutation name was used. If any cross-parent permutation has a different assignment probability, or if labels remain associated with outcomes under the declared null, Branch G is unavailable for that target.

### Branch P — parent-aware within-parent/cell reference

If Branch G cannot be justified, a parent-aware procedure is a separate candidate—not a silent repair or fallback. The candidate reference permutes version-level C_D labels only within blocks defined by the same parent g and exact cell c=(q,Z,k,ell). Parent identities and all outcome vectors remain attached; no label moves between parents.

This changes the reference law and the inferential target. It conditions on each parent's within-cell C_D multiset and changes only which version within that parent-cell block receives each value. It does not test the same between-parent label-exchangeability null as Branch G, and cannot be described as an equivalent implementation of B1 v1.7.

**Critical scope restriction.** Conditioning on each parent-cell's full C_D multiset preserves that block's mean and distribution, and therefore preserves the between-parent concentration differences and any association those parent-level summaries have with held-out correctness (including an N3-like parent-quality pathway). The Branch P randomization cannot test whether those between-parent differences contribute predictive information. It only randomizes the assignment of C_D values among versions *within* the same parent-cell block. Consequently, Branch P cannot test the original global B1 null of no incremental predictive content through any channel, and it cannot validate or refute the full B1 target. At most, it can address a narrower within-parent assignment question, conditional on the parent-cell exposure multisets.

A future Branch P would therefore require a separately specified target and predictive comparison that explicitly separates within-parent deviations from between-parent summaries. For example, a predeclared decomposition could retain the parent-cell mean C_D as a between-parent predictor/conditioning quantity and test only the within-parent-centered exposure C_D(v) minus that mean. The exact baseline, enriched model, treatment of the between-parent component in every LOPO fold (including the held-out parent), score, refitting, and randomization statistic would all need to be specified and reviewed before the manifest. This example is not an adopted model.

**Required held-out-parent specification.** A future Branch P record must decide whether the parent-cell mean C_D is a predictor in both models or a conditioning quantity used to define the narrower target. If it is a predictor, it must enter the baseline and enriched models symmetrically, with its coefficient(s) estimated only from the training parents. The specification must state exactly how the held-out parent's parent-cell mean is computed using diagnostic-only information, without access to held-out correctness outcomes, and how that value is supplied at prediction time. It must also define the case where a held-out parent lacks an eligible parent-cell block or a defined mean. If the mean is instead conditioned on, the estimand and reference law must state that conditioning explicitly. No held-out-parent mean, coefficient, or missing-value rule may be improvised after outcomes are available.

This is not an adopted model. Reusing v1.7's common-slope C_D model and ΔLL unchanged with Branch P would be ambiguous and is not authorized by this note. If this distinct within-parent target and model cannot be stated and justified before the manifest, Branch P is unavailable; use Branch D.

#### Fold-level model-matrix rank and estimability requirements

The three-active-block and positive-within-variation conditions are not sufficient to establish that a future Branch P predictive model is estimable. Before the manifest, the Branch P specification must define the baseline and enriched design matrices for **every** LOPO training fold. At minimum, let \(X_{0,-g}\) denote the baseline matrix on training rows with the exact-cell and canonical-record terms under fixed contrast coding, together with the parent-cell mean column(s) if those means are chosen as predictors. Let \(W_{-g}\) contain the predeclared within-parent/cell-centered exposure column(s), such as
\[
w_{v,c}=C_D(v)-\overline C_{D,\,\operatorname{par}(v),c},
\]
and let \(X_{1,-g}=[X_{0,-g}\;W_{-g}]\) be the enriched matrix. The exact number \(p_W\) of within-parent slope parameters, any cell-specific interactions, and the between-parent mean treatment must be fixed before the manifest.

For every LOPO fold used by the test, require:

1. \(X_{0,-g}\) has full column rank under the fixed contrast constraints; no required exact-cell, record, or between-parent predictor column is aliased.
2. The within-parent term adds exactly its predeclared rank:
   \[
   \operatorname{rank}(X_{1,-g})-\operatorname{rank}(X_{0,-g})=p_W.
   \]
   Equivalently, the residualized within-parent design has positive-definite information on its declared parameter space. For a single common within-parent slope this requires a strictly positive residualized sum of squares; for multiple predeclared slopes/interactions the residualized cross-product matrix must be full rank.
3. If parent-cell means are predictors, their columns are included symmetrically in baseline and enriched matrices, are identified from training-parent variation, and are available for each held-out parent from diagnostic-only data without correctness outcomes. If means are instead conditioned on, that conditioning must be part of the target and reference law and no coefficient for those means is fitted.
4. The model uses identical scored version-record rows in baseline and enriched fits. The held-out parent’s within/between covariates are formed only from its diagnostic records under the predeclared rule; they are never estimated from held-out outcomes.

A failure of any fold's rank/estimability conditions makes Branch P unavailable for the declared predictive comparison unless a different, fully specified model is reviewed before the manifest. Do not drop aliased columns, pool cells, alter contrasts, replace the within-parent statistic, or change the scored set after observing outcomes. Firth penalization for separation does not repair an exactly rank-deficient design matrix and must not be treated as an estimability fallback. These conditions supplement, and do not replace, the parent-block active-support, within-variation, and v1.7 fold-cell support rules.

Branch P requires a separate affirmative argument that, under its own null, the joint assignment law is uniform over the product of distinct within-parent/cell rearrangements and independent of the attached outcomes conditional on parent, exact cell, and block multisets. Parent blocking does not establish this condition automatically: variants from the same parent may still differ systematically by mutation response, shared lineage, generation order, or outcome-relevant features.

#### Candidate outcome-blind support rule for review

Define a parent-cell block \(B_{g,c}\) as *active* when it contains at least two versions and at least two distinct record-primary \(C_D\) values. The latter is computed from the primary N = 64 diagnostic vector; the canonical N = 60 sensitivity is reported separately and does not determine branch selection.

#### Frozen-design block-size bound and non-vacuity

The B1 population structure carried through Rev 1.4 from Rev 1.1 §1.1 declares \(V_g=|\mathcal V(g)|\) symbolic and \(V_g\ge2\); it also declares the identity assignment \(a\) and the identity set size \(Q\) as free design parameters. Each mutant version carries exactly one identity \(q\), but the specification does **not** require the assignment \(q(v)\) to be one-to-one within a parent. For the exact parent-cell block \(B_{g,c}\), where \(c=(q,Z,k,\ell)\), the only bound implied by the frozen design is therefore
\[
|B_{g,c}|\le V_g.
\]
Because \(V_g\) has no frozen numerical upper bound and \(a\) has no per-parent identity-multiplicity restriction, the frozen design supplies **no finite numerical maximum block size**. The retired five-version \(S0/SA/SB/SAB/S\text{-extra}\) structure is expressly not inherited and cannot be used as a cap.

If a future design were to impose at most one mutant version per \((g,q)\), then every \(B_{g,c}\) would have size at most one and Branch P would be vacuous by construction. That injectivity condition is **not** in the current B1 design and must not be assumed. Conversely, the absence of that restriction does not establish that any block will contain two versions or distinct \(C_D\) values. Thus Branch P is neither proved empty nor proved non-vacuous by the current frozen counts. Before any population build can be considered, a proposed Branch P design must explicitly fix finite per-parent version counts and per-identity multiplicities in its controlled allocation table; it must not defer this design fact to a post-manifest discovery.

A conservative candidate requirement is:

1. each confirmatory exact cell has at least three active parent-cell blocks in the full candidate population;
2. after every leave-one-parent-out omission, at least two active parent-cell blocks remain in the training set;
3. every fold-cell still meets the already frozen v1.7 estimability rules, including G_train >= 2, D_train >= 2, and W_C,train > 0;
4. the parent-aware within-block variation measure
   \[
   W_{C,c}^{\mathrm{within,train}}
   =
   \sum_{g\in\mathcal G_c^{\mathrm{train}}}
   \sum_{v\in B_{g,c}^{\mathrm{train}}}
   \left(C_D(v)-\overline{C_D}_{g,c}^{\mathrm{train}}\right)^2
   \]
   is positive in every training fold-cell used by the test.

The three-active-parent floor is proposed so that at least two active blocks remain after any one-parent holdout. It is a conservative candidate criterion for Claude's review, not a threshold already present in v1.7 and not a demonstrated minimum for statistical validity. Claude must accept, revise, or reject the exact support rule before any manifest is created. It must not be weakened after the observed support pattern is known.

#### Exact-reference resolution floor

For a parent-cell block \(B\) with \(n_B\) version slots and multiplicities \(m_{B,x}\) of each distinct observed \(C_D\) value \(x\), the number of **distinct** within-block rearrangements is
\[
A_B=\frac{n_B!}{\prod_x m_{B,x}!}.
\]
The raw joint Branch P reference set is the Cartesian product across parent-cell blocks,
\[
|\Omega_P|=\prod_B A_B,
\]
with the final admissible set \(\Omega_{P,\mathrm{adm}}\) retaining only assignments satisfying the complete predeclared audit-equality event. Count distinct joint value arrangements, not labelled permutations that produce the same arrangement; the observed assignment is included.

B1 v1.7 fixes a two-sided exact test at \(\alpha=0.05\), with \(p=\min\{1,2\min(p_L,p_R)\}\) and ties counted conservatively. Even in the most favourable no-tie rank configuration, the smallest attainable exact p-value is at least \(2/|\Omega_{P,\mathrm{adm}}|\). Therefore at least
\[
|\Omega_{P,\mathrm{adm}}|\ge \left\lceil\frac{2}{0.05}\right\rceil=40
\]
distinct admissible joint rearrangements are **necessary** for any rejection at the frozen two-sided level. Forty is not sufficient: ties, repeated statistic values, or audit restrictions can make the smallest attainable p-value larger. If the admissible set has fewer than 40 distinct joint rearrangements, Branch P is unavailable; there is no Monte Carlo substitution, one-sided conversion, mid-p adjustment, or post-manifest relaxation of this floor. The three-active-block support floor alone does not guarantee this resolution condition (three two-version blocks with two distinct values each yield only \(2^3=8\) joint arrangements).

**Branch P uses its own \(\Omega_P\) for the v1.7 exact/Monte-Carlo mode decision.** Apply v1.7 §5.4's \(10^6\) threshold to \(|\Omega_P|\), the raw product of distinct within-parent/cell arrangements—not to Branch G's global \(|\Omega|\). If \(|\Omega_P|\le10^6\), enumerate every distinct joint arrangement and apply the Branch P design-only audit-equality check; the exact reference is uniform over \(\Omega_{P,\mathrm{adm}}\), with the exact denominator \(|\Omega_{P,\mathrm{adm}}|\). If the GO-time computational plan does not establish that this enumeration is feasible, use the v1.7 Monte-Carlo branch rather than silently changing the threshold. If \(|\Omega_P|>10^6\), use v1.7's rejection sampler: independent uniform proposals on \(\Omega_P\), accepted only when the full Branch P audit key equals the observed key; collect 9,999 accepted draws plus the observed assignment, with the \(10^8\) design-check cap. Failure to obtain the required accepted draws makes the test unavailable; no replacement or relaxed cap is allowed. The Monte-Carlo \(+1\) p-value convention, symmetric availability condition, and all other v1.7 rules remain in force, applied to \(\Omega_{P,\mathrm{adm}}\).

The \(|\Omega_{P,\mathrm{adm}}|\ge40\) resolution gate is separate from the 9,999 Monte-Carlo draw count: repeated Monte-Carlo draws do not create additional distinct admissible arrangements. The pre-outcome design audit must record \(|\Omega_P|\), the exact or rigorously lower-bounded \(|\Omega_{P,\mathrm{adm}}|\), the evidence for the 40-arrangement gate (PASS, FAIL, or NOT DEMONSTRATED), the selected mode, and the v1.7 computational-feasibility decision. In the Monte-Carlo mode, establish the 40-arrangement gate using a design-only count, a rigorous combinatorial lower bound, or 40 explicitly distinct admissible witnesses; sampled fit results cannot establish it. If the gate cannot be demonstrated, Branch P is unavailable.

The existing global support rule (including at least three parents, at least two distinct C_D values, and the frozen LOPO conditions) is not a substitute for this parent-aware criterion: variation across parents does not establish variation within parents. Conversely, a non-degenerate within-parent permutation is not by itself a proof of within-parent exchangeability.

If Branch P is selected, its statistic, model refitting, scored-parent rule, and inferential interpretation must also be specified before the manifest. Any parents/cells excluded for lack of within-parent support must be selected by the predeclared diagnostic-only rule and reported; no exclusion may depend on Y, fitted values, convergence, log loss, residuals, or a favourable result.

### Branch D — descriptive only

If no affirmative construction argument supports Branch G, and the predeclared Branch P validity and support conditions are not both satisfied, the confirmatory permutation test is unavailable for the intended target. Report the diagnostic distributions, support census, and predictive summaries only at the level otherwise authorized; do not report a confirmatory p-value. Do not switch back to Branch G, pool parents, relax the within-parent threshold, or choose whichever reference produces the more favourable result.

## 3. Preventing branch-selection leakage

“Outcome-blind” is necessary but not sufficient. If Branch P is selected after the diagnostic manifest is formed, the branch-selection event must be part of the conditional reference procedure. The following rules are required:

1. The ladder, the active-block definition, thresholds, parent/cell eligibility rules, target population, and Branch P statistic are frozen before any diagnostic manifest exists.
2. Branch selection may use only frozen design/provenance fields and the diagnostic-only quantities explicitly named in the rule: parent identity, exact-cell membership, version count, and the within-parent multiset of record-primary C_D values. It must not use held-out statuses, Y, correctness summaries, model fits, convergence, likelihoods, log loss, residuals, p-values, or visual selection of favourable patterns.
3. The complete branch-selection event—including the selected branch, every active/inactive parent-cell decision and reason, every scored/excluded fold-cell decision, and every fold-specific baseline/enriched design-matrix rank and estimability decision under §2—must be included in the declared design-only audit-equality key used to define admissible assignments. B1 v1.7 §5.3's existing key covers its stated global selection event; it does not silently define the extra parent-aware active-block or Branch P matrix-rank events proposed here. Any extension requires a reviewed amendment before evaluation.
4. For Branch P, every within-parent permutation must preserve each parent-cell block's complete observed \(C_D\) multiset. This gives a fold-level invariance result, not merely a full-population one. For each block, its version count, distinct-value count, mean, and within-parent sum of squares are unchanged; therefore its active/inactive status and within-parent-variation decision are unchanged. In any LOPO fold, the held-out parent is the same parent by design, and the training sample is the union of the remaining parent-cell blocks. Since each remaining block's multiset is preserved, the aggregate training-fold \(C_D\) multiset in each exact cell is preserved. Parent membership and cell membership are fixed, so \(G_c^{\mathrm{train}}\), \(D_c^{\mathrm{train}}\), and \(W_{C,c}^{\mathrm{train}}\) are unchanged in every fold; hence the frozen design-only fold-cell estimability decisions and scored-version sets are invariant. The assignment of values to individual versions can change row-level extrapolation flags and predictions, but v1.7 makes extrapolation flags diagnostic only: they cannot remove or add scored rows or alter admissibility. The active-block, within-parent-variation, fold-estimability, and scored-set decisions must nevertheless all be recorded in the audit-equality key. If a future Branch P criterion depends on an individual-version assignment not covered by this invariance proof, that criterion must be shown invariant or the full selection event must be conditioned on under an independently justified reference law; otherwise Branch P is unavailable. The matrix-rank conditions introduced in §2 are additional to these multiset invariants; this paragraph does **not** claim that every such rank/estimability decision is automatically invariant under every within-block reassignment. The future Branch P specification must prove that its fold-specific matrix-rank and residual-information decisions are invariant over \(\Omega_P\), or include the complete decisions in the audit-equality key and justify the resulting conditional reference law. If neither route is established, Branch P is unavailable.
5. Branch choice is a deterministic result of the predeclared construction proof and the predeclared diagnostic-only support rule. It is never chosen by comparing p-values, test statistics, or predictive scores across branches. There is no post-hoc fallback.

The reason for the audit-key requirement is substantive: selecting a parent-aware procedure because a particular manifest has within-parent concentration variation is a selection event. The fact that no Y was read does not, by itself, establish that the conditional randomization distribution is valid. Validity requires the branch event to be included in the conditioned design event and preserved by the reference permutations.

## 4. Required pre-manifest record

Before any B1 manifest is created, a future reviewed design record must state:

- the selected parent roster and immutable source/provenance/family mapping;
- the exact variant-generation and mutation-identity rules, including the random-stream and lineage policy;
- the selected branch and the construction proof for its joint assignment law;
- if Branch P, the exact within-parent reference action, parent-aware null, finite per-parent version/identity multiplicity table and resulting block-size cap, active-block thresholds, LOPO support rules, the exact two-sided \(\alpha=0.05\) test and the \(|\Omega_{P,\mathrm{adm}}|\ge40\) resolution condition, branch-selection key, model, statistic, refitting rules, and fail-closed availability conditions;
- the D6 pair-level model and its pooling/order-effect rules for any calibration or power work;
- the full list of design-only decisions and the audit-equality key;
- the failure outcome for each unmet condition: unavailable/descriptive, with no fallback.

This record must precede the manifest, and all branch and support criteria must precede any held-out outcome inspection. If the construction proof cannot be made affirmatively, the global permutation is presumed unavailable.

## 5. Relationship to current B1 status and execution boundary

B1 v1.7 is **accepted and frozen as a symbolic analysis plan only**, not as an execution GO. The authoritative acceptance record is `GPT_ACCEPTANCE_RECORD_B1_ANALYSIS_PLAN_V1.7_2026-11-14.md`, Git blob `ea51d72f4f85c5d832d72add561b4c93472c364a`, SHA-256 `b65ac7270cbcfa7df14441c0fe8d8699d8c87ef1a77bf83391a1b5b71828792f`, on branch `gpt/b1-m1-rev1.2-review-chain-2026-11-14`. The v1.7 file header's “not accepted or frozen” wording is a draft-time provenance statement and is superseded by that later, digest-pinned acceptance record. This note does not amend v1.7. The actual LC518 parent roster, variant-level diagnostic manifest, and realized failure/unresolved vectors remain absent in the source snapshot reviewed for this draft. No empirical V1 assessment can be performed until the relevant evidence exists under separate authorization. This document does not authorize creating a manifest, selecting/acquiring parents, allocating mutations, constructing or executing solvers, collecting outcomes, fitting models, permuting labels, calibrating, or simulating power.

The three Stage 2 engineering blockers—memory enforcement, output capture, and timeout/memory outcome policy—remain open. The current B1 hypothesis remains UNTESTED; neither global nor parent-aware confirmatory validity is established by this note.

## 6. Source snapshot inspected for this draft

Source files were read from master at commit 2d57c5a33fb1071fe7203f51234dcb36967e19e6:

| Source | Path | Git blob |
|---|---|---|
| B1 v1.7 accepted symbolic analysis plan (the acceptance record supersedes its stale draft-time status header) | lc518-150/review-v1.2/b1-m1-joint-incidence-feasibility/B1_ANALYSIS_PLAN_2026-11-14_v1.7.md | 8c666e501a31726c728447d155045c0b20adc178 |
| B1 v1.7 authoritative acceptance record | lc518-150/review-v1.2/b1-m1-joint-incidence-feasibility/GPT_ACCEPTANCE_RECORD_B1_ANALYSIS_PLAN_V1.7_2026-11-14.md (branch: gpt/b1-m1-rev1.2-review-chain-2026-11-14) | ea51d72f4f85c5d832d72add561b4c93472c364a |
| Rev 1.4 probability specification | lc518-150/review-v1.2/b1-m1-joint-incidence-feasibility/B1_M1_JOINT_INCIDENCE_FEASIBILITY_SPEC_2026-11-12_v1.4.md | 3728146356a74363a94fe75a87fd06c483954ee2 |
| Rev 1.1 inherited population structure (Rev 1.4 §1 retains the symbolic population objects; §4.1/§4.4 unchanged from Rev 1.1) | B1_M1_JOINT_INCIDENCE_FEASIBILITY_SPEC_2026-11-12_v1.1.md | 516f856c16aa8da02f43dc1e1a90f347ad872838 |
| C_D measurement register | reviews/analytical-validity-2026-11-18/CD_MEASUREMENT_SPEC_2026-11-19.md | 923655f20337b99f11e400f3428d1d18ac34c96d |
| 78-row identity recovery | reviews/analytical-validity-2026-11-18/B1_78_ROW_IDENTITY_RECOVERY_2026-11-21.md | b35de072adf02fe0539629eba7f6ec7ed6656e62 |

**End of GPT 1 proposal. Not adopted; no confirmatory test or execution authorized.**