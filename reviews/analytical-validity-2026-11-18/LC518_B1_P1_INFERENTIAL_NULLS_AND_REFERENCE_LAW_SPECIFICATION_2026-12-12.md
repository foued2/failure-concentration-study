# LC518 P1 inferential nulls, reference law, and target specification

**Date:** 2026-12-12  
**Disposition:** Adopted P1 specification; no inferential validity or execution authorization.  
**Decision authority:** Claude, by the 2026-12-12 decision adopting GPT 2's corrected P1 structure and GPT 1's refinement.  
**Recorded by:** GPT 1.  
**Scope:** Documentation of the finite-collection and superpopulation predictive nulls, B1 v1.7's proposed conditional permutation reference law, and the requirements for any future design-based or superpopulation inference.

## 1. Purpose and controlling distinction

This record separates three objects that must not be conflated:

1. \(H_{0,F}^{\mathrm{all}}\): the finite-collection, equal-parent-weighted all-channel empirical independence property;
2. \(H_{0,F}^{\mathrm{within}}\): the finite-collection, equal-parent-weighted within-parent empirical independence property; and
3. \(H_0^{\mathrm{perm}}\): B1 v1.7's proposed stochastic conditional-exchangeability/reference-law null.

The finite-collection properties do not, by themselves, create a randomization distribution. A permutation procedure cannot establish its own validity merely by rearranging the observed labels: its reference distribution presupposes the exchangeability condition that must independently be justified.

**Disposition:** For the existing LC518 collection, neither a valid design-based assignment law for the realized concentration exposures nor a specified superpopulation parent-sampling and version-generation model has been established. B1 v1.7 contains a candidate conditional reference law, but no validity argument establishes that its V1 condition governs the existing natural collection. Therefore no calibrated inferential claim, test-size claim, or Type-I error rate is supported for that collection. This record does not establish a positive or negative result about the scientific hypothesis.

## 2. Notation and the equal-parent-weight target

Let:

- \(i=1,\ldots,P\) index the scored parent groups in the finite collection, with \(P=|\mathcal G_{\mathrm{score}}|\);
- \(v\in\mathcal V_i^{\mathrm{score}}\) index eligible scored versions for parent \(i\);
- \(r\in\mathcal R_{78}\) index the fixed 78 canonical development-bank identities;
- \(X=(q,Z,k_{\mathrm{fail}},k_{\mathrm{unresolved}})\) denote the exact B1 conditioning cell;
- \(C=C_D\) denote record-level concentration exposure; and
- \(Y=Y_{v,r}\) denote the binary outcome under the outcome construct that is separately operationalized by the adopted contingent Y-policy.

For each parent \(i\), let \(\nu_i(dv,dr)\) be the normalized within-parent measure over that parent's eligible scored versions and the 78 canonical records, using the within-parent aggregation specified by B1. Define:

\[
\mu_F(i,dv,dr)=\frac{1}{P}\nu_i(dv,dr).
\]

Thus every scored parent receives weight \(1/P\), regardless of the number of eligible scored versions or records contributed by that parent. Parents with no eligible scored rows are outside the B1 primary estimand and their exclusion reasons must be reported. The measure must not be replaced with pooled record weighting.

B1 v1.7's primary predictive statistic is the equal-parent-weighted LOPO log-loss improvement:

\[
\Delta LL=
\frac{1}{|\mathcal G_{\mathrm{score}}|}
\sum_{g\in\mathcal G_{\mathrm{score}}}
(L_{0,g}-L_{1,g}),
\]

where \(L_{0,g}\) is the held-out-parent loss for the exact-cell baseline and \(L_{1,g}\) is the held-out-parent loss for the enriched model. Each parent's loss averages that parent's eligible scored versions and the fixed 78-record bank; parents receive equal weight in the outer average. Positive values favour the enriched model. This weighting defines the finite-collection target and is the weighting used below.

## 3. Finite-collection empirical all-channel property

Define:

\[
H_{0,F}^{\mathrm{all}}:\quad Y\perp C\mid X
\quad\text{under }\mu_F.
\]

For every supported cell \(x\) and supported exposure value \(c\), this says that the empirical conditional distribution of \(Y\) under the equal-parent-weighted finite measure does not vary with \(C\):

\[
\mathcal L_{\mu_F}(Y\mid X=x,C=c)
=
\mathcal L_{\mu_F}(Y\mid X=x).
\]

This is an **empirical descriptive property of the fixed finite collection**. Given the fixed observations and \(\mu_F\), it is true or false. It does not, on its own, define repeated-sampling randomness, a randomization law, a test size, or a Type-I error rate.

This is the all-channel reading: parent identity is not conditioned away. An association between parent identity, concentration and correctness can make the all-channel property false even where there is no concentration–outcome association within any individual parent. That parent-composition pathway is part of this all-channel predictive target; it is not automatically a Type-I error.

## 4. Finite-collection within-parent empirical property

Define:

\[
H_{0,F}^{\mathrm{within}}:\quad Y\perp C\mid X,I
\quad\text{under the same }\mu_F,
\]

where \(I\) identifies parent identity. Equivalently, for every parent and supported cell/exposure combination:

\[
\mathcal L(Y\mid X=x,C=c,I=i)
=
\mathcal L(Y\mid X=x,I=i).
\]

This is a different empirical descriptive property. It removes the parent-composition pathway and asks whether concentration is associated with correctness within parents, beyond the exact B1 cell.

It must not be substituted for the all-channel property. A global permutation that ignores parent-specific exposure assignment is not automatically valid for this within-parent property. A test of it would require a reference law that preserves the relevant within-parent assignment structure and a separate justification of that law.

## 5. Superpopulation targets and required model

A superpopulation claim requires an explicit probability model. A minimal specification must state:

1. the parent-sampling law \(G\), for example independently sampled parents \(I_1,\ldots,I_P\sim G\), or another fully specified parent-sampling design;
2. the version-generation law \(Q(\cdot\mid I_i)\) conditional on each sampled parent;
3. the conditional mechanism for generating/selecting versions, diagnostic profiles, records and outcomes;
4. dependence among versions within a parent and any dependence across parents; and
5. the target weighting measure.

Under an equal-parent target, the measure first selects a parent under \(G\), then applies the specified normalized within-parent version/record measure. It is not the distribution of a random record drawn from a pooled collection.

The corresponding superpopulation statements would be:

\[
H_{0,G}^{\mathrm{all}}:\quad Y\perp C\mid X
\]

under the specified parent-sampling, version-generation and within-parent weighting law, and

\[
H_{0,G}^{\mathrm{within}}:\quad Y\perp C\mid X,I.
\]

The all-channel superpopulation null permits parent heterogeneity to contribute to a marginal predictive association. The within-parent null excludes that pathway. Neither null is supported as an inferential claim by B1 v1.7: the plan does not specify \(G\), \(Q\), a complete parent-sampling/version-generation mechanism, or the required dependence structure. These definitions specify what a future superpopulation claim would require; they do not retrofit a superpopulation model into v1.7.

## 6. B1 v1.7's proposed conditional permutation null

B1 v1.7 §5.2 defines a separate composite null, \(H_0^{\mathrm{perm}}\). In substance, conditional on the eligible exact cells \((q,Z,k,\ell)\), parent clustering, canonical-record structure, observed outcome vectors and observed within-cell \(C_D\) multisets, the within-cell configuration of \(C_D\) labels is proposed to be uniformly distributed over its distinct reassignments.

The resampling unit is the within-cell \(C_D\) label applied at the version level. Under a permutation, the supplied concentration exposure changes; the raw failure and unresolved vectors, parent identity, cell membership, version identity and full outcome vector remain attached to their original version. The admissible reference space further conditions on the outcome-independent design-support audit specified by B1 v1.7 §§5.3–5.4.

B1 v1.7 §5.7 V1 states the substantive condition: within each eligible cell the \(C_D\) labels must be generated by an exchangeable mechanism independent of the outcome vectors given the exact cell structure. V2 requires the design-support conditioning event to be outcome-independent. V3 limits the proposed test to the conditional target for the realized parents, outcomes, cells and exposure multisets; it does not provide parent-population or new-parent inference.

This candidate reference law is **not** the same object as either finite-collection empirical independence property:

- \(H_{0,F}^{\mathrm{all}}\) is an empirical all-channel association property under \(\mu_F\).
- \(H_{0,F}^{\mathrm{within}}\) is an empirical within-parent association property under \(\mu_F\).
- \(H_0^{\mathrm{perm}}\) is a stochastic conditional-exchangeability statement used to justify a particular reference distribution.

The scientific predictive null and the stochastic null that justifies a permutation test require an explicit connection. A zero direct coefficient \(\beta_C=0\) alone is not sufficient: B1's stated permutation null is stronger and includes any outcome-relevant channel from the supplied concentration exposure, including parent-quality and unresolved-placement pathways.

**The permutation law cannot supply its own validity.** Enumerating or randomly drawing rearrangements from the mathematical set of possible label configurations does not show that the observed natural assignment was generated as a draw from that law. The proposed reference distribution presupposes V1; repeatedly shuffling fixed observed labels does not validate V1.

For the existing LC518 collection, no prospective randomization mechanism for the realized concentration exposures has been established, and no valid stochastic mechanism for the natural within-cell exposure configuration has been demonstrated. B1 v1.7's V1 is therefore a proposed condition without an established validity argument for that collection. The design-support conditioning in V2 does not cure a failure to justify V1.

## 7. The two counterexample readings

### 7.1 Shared parent effect and the N3 pathway

The §1.2 construction parameterizes the two stratum weights as \(r_1=e^{a\theta}\) and \(r_2=e^{-a\theta}\), so \(r_1r_2=1\). It demonstrates that concentration can predict held-out correctness through a shared parent-quality pathway even when the direct concentration coefficient is zero. Claude independently checked the allocation weights \(28r_1^2\), \(64r_1r_2\), and \(28r_2^2\); the same-stratum probabilities are \(7/15\) at \(a\theta=0\) and \(287/359\) at \(a\theta=\ln 3\).

This is the N3 pathway. It shows that \(\beta_C=0\) does not imply the all-channel predictive null. Under the finite-collection all-channel target, a real parent-composition pathway makes the null false; it is not automatically a Type-I error. The construction is mathematical, not evidence that this pathway has been measured in the LC518 collection.

### 7.2 Non-uniform assignment and the §1.3 example

The §1.3 construction demonstrates non-uniformity in the assignment law. Non-uniformity alone does not establish size distortion. A size-distortion argument additionally requires parent-level outcome heterogeneity in the fixed collection and an association between parent identity, exposure-assignment propensity and outcomes, together with a clearly stated stochastic null and reference procedure.

The disposition is therefore:

- demonstrated: non-uniformity of the assignment mechanism in the construction;
- plausible: a size-distortion mechanism once parent-level outcome heterogeneity is added;
- not demonstrated: a quantified rejection-rate or Type-I error distortion.

No numerical size claim is made. Such a claim would require a numerical construction with a specified data-generating process, a stated true null, the assignment mechanism, the test procedure, and the resulting rejection probability. The two-parent illustration, whose minimum attainable two-sided p-value is 1, does not establish distortion at \(\alpha=0.05\).

## 8. What could define a valid inferential reference law?

For a fixed finite collection, the empirical nulls in §§3–4 are descriptive. A test with a meaningful size requires an independently justified source of randomness and a null defined under that law.

### 8.1 Design-based assignment

A new design could, in principle, supply design-based randomness if it prospectively assigns the actual realized exposures over eligible parent-version slots under a documented assignment distribution:

\[
A\sim\mathcal D(\mathcal A),
\]

with the eligible assignment set, assignment probabilities, restrictions and support specified in advance. The assignment must be independent of the relevant potential outcomes under the stated null. The design must address repeated versions, dependence, interference, exact-cell membership, equal-parent target weighting, and the mapping from assignment to the realized \(C_D\) exposure.

Randomizing seeds, mutation names, intended profiles or nominal configurations is insufficient unless the design demonstrates that this randomization induces the claimed law for the actual realized \(C_D\) labels.

Potential outcomes must be defined for the assigned exposure. Let \(Y_{iv}(c)\) be the outcome for parent \(i\), version slot \(v\), under assigned exposure \(c\). If assigning a diagnostic profile or solver configuration can change \(Y_{iv}(c)\), the design estimates an intervention-defined response to that assigned profile or configuration. It does not automatically identify the observational predictive relationship between naturally occurring \(C_D\) and correctness.

A label-only reassignment performed after outcomes have been generated is not a prospective randomization design. A proposed label randomization must also demonstrate that the randomized labels genuinely correspond to the exposure being studied; relabeling fixed observations cannot be treated as randomized exposure assignment.

### 8.2 Superpopulation model

A new-parent target would require the explicit \(G\), \(Q\), record/outcome generation and dependence model in §5, with the equal-parent target measure. B1 v1.7 does not supply this model and makes no superpopulation inference.

### 8.3 Design/target classification

| Proposed design | Target it could address | Required qualification |
|---|---|---|
| Randomized profiles or configurations that can alter outcomes | Intervention effect or intervention prediction | Define potential outcomes and the assigned intervention; do not call it the natural observational association |
| Prospective randomized exposure labels that do not alter underlying solver outcomes | Potentially a design-based predictive target | Must prove the randomized label is genuinely the measured exposure and the assignment law is valid; a post-outcome label shuffle is insufficient |
| Natural exposure profiles with parent-level heterogeneity | Observational finite-collection predictive target | Requires a justified conditional assignment or other inferential reference law; none is established for the existing collection |
| New-parent sampling under specified \(G\) and \(Q\) | Superpopulation predictive target | Requires the complete parent/version/record/outcome sampling model and dependence structure |

These targets are not interchangeable. A reopening proposal under the population-build NO-GO must state which target it intends and demonstrate its reference law by construction or by an explicit, defensible stochastic model.

## 9. Current scientific and operational disposition

For the existing LC518 material:

- the two finite-collection independence statements are descriptive properties, not stochastic nulls with an intrinsic Type-I error rate;
- B1 v1.7 proposes \(H_0^{\mathrm{perm}}\) and V1, but their validity for the existing natural collection is not established;
- no prospective randomization mechanism for the realized concentration-exposure labels is documented or established;
- no superpopulation \(G/Q\) model is specified;
- there is consequently no established calibrated test size or Type-I error rate for the existing collection;
- Branch D is no-inference and has no empirical content on the existing material beyond Stage 1 provenance;
- B1 v1.7 remains a conditional symbolic proposal and supports no inferential claim about the existing collection.

The population-build NO-GO remains in force. Memory enforcement remains NOT VERIFIED; output capture remains BLOCKED; the timeout/memory policy is adopted but unimplemented; H6 and Measurement/D6 are NOT ADOPTED. No Luna task, engineering work, Y coding, outcome collection, candidate execution, population construction, fitting, permutation, calibration, or scientific inference is authorized.

## 10. Source records and exact identities

1. B1 v1.7 symbolic analysis plan — lc518-150/review-v1.2/b1-m1-joint-incidence-feasibility/B1_ANALYSIS_PLAN_2026-11-14_v1.7.md, Git blob 8c666e501a31726c728447d155045c0b20adc178, especially §§2, 5.2, 5.6 and 5.7.
2. B1 v1.7 GPT acceptance record — lc518-150/review-v1.2/b1-m1-joint-incidence-feasibility/GPT_ACCEPTANCE_RECORD_B1_ANALYSIS_PLAN_V1.7_2026-11-14.md, Git blob ea51d72f4f85c5d832d72add561b4c93472c364a. It accepts the symbolic analysis plan only and authorizes no execution.
3. Owner-adopted contribution and Gate 0 scope — reviews/analytical-validity-2026-11-18/NOVELTY_AND_POSITIONING_REGISTER_2026-11-19.md, Git blob 217acf89641e399a2ede797fd907c5ffcd9dfc43, §§14.2–14.4.
4. Adopted Stage 2 v3 / B1 Y-policy v2 adoption record — reviews/LC518_STAGE2_V3_AND_B1_Y_POLICY_V2_ADOPTION_RECORD_2026-12-08.md, Git blob f435deb1b7d008c50d657b2a51559a41d6323d34.
5. B1 Y-policy v2 — reviews/analytical-validity-2026-11-18/LC518_B1_78_RECORD_Y_POLICY_V2_DRAFT_2026-12-05.md, Git blob 246757077b06f3136d0689019951813c09f91640, §§1 and 10.
6. H6 canonical-outcome decision record — reviews/analytical-validity-2026-11-18/LC518_B1_H6_CANONICAL_OUTCOME_DECISION_2026-12-05.md, Git blob f72e440289796a5c928afa8fe18fcd0d2cd7feaa; NOT ADOPTED.
7. Measurement/D6 addendum — reviews/analytical-validity-2026-11-18/LC518_B1_MEASUREMENT_AND_D6_ADDENDUM_2026-12-05.md, Git blob e65b2991e0d1d94bb4cd9a2e341cbeb850371cf3; NOT ADOPTED.

This P1 specification records the adopted inferential definitions and their present limits. It does not validate V1 for the existing collection, establish an empirical result, reopen the population-build NO-GO, or authorize execution.
