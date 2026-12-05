# B1 diagnostic exposure and D6 paired-record measurement addendum

**Date:** 2026-12-05  
**Status:** DRAFT FOR CLAUDE REVIEW — NOT ADOPTED  
**Scope:** B1 diagnostic exposure measurement, D6 paired diagnostic records, and mandatory outcome-blind reporting  
**Record type:** Append-only decision addendum; no existing frozen artifact is edited or replaced

## 0. Status, authority, and non-claims

**Repository Master review and provenance.** Claude, acting as Repository Master, reviewed the earlier version of this record at branch commit `f041032bc39a34ab807778f482628eca1e801f27`, whose Measurement/D6 Git blob was `2e847a5050d6aca5d9d0790765f11e0d3648523f`. The recorded disposition was **“accept in substance, adopt after two small edits”**: the record-level N = 64 primary basis, mandatory N = 60 measurement/support sensitivity, D6 pair-dependence treatment, and the canonical D6 operator stated in §2.2 were accepted in substance; exact-cell re-derivation and this digest-pinned attribution were required before adoption. This paragraph cites the Repository Master's disposition against the exact reviewed Git object, not against a project-conversation summary.

The present file incorporates the two requested edits and the separately notified diagnostic-failure-attribution clarification. For full change disclosure relative to the version Claude first reviewed, this revision also contains: (i) the restriction that N = 60 is measurement/support sensitivity only, not a second predictive model or confirmatory test (§2.2); (ii) explicit zero-failure handling with undefined C_D and no numeric zero in the B1 likelihood (§2.3); (iii) mandatory set-valued argmax reporting and complete/incomplete-vector accounting, including the incomplete/invalid category (§3, items 1–6); and (iv) the B1-specific D6 provenance distinction, including why neither v0.21 source establishes B1 ordering (§5). The diagnostic attribution rule is in §4.1. These additions are now disclosed rather than presented as though the only changes were the two requested edits and §4.1.

The file remains **DRAFT FOR CLAUDE REVIEW — NOT ADOPTED**. The Repository Master's in-substance acceptance of the earlier blob does not adopt these amended bytes. Final adoption requires Claude's diff-only check and an explicit Repository Master adoption of the final raw-byte SHA-256 digest reported with that check. No adoption of the present digest is inferred here.

This addendum is subordinate to the frozen B1 analysis plan and does not amend B1 v1.7, Rev 1.4, or Rev 11. It authorizes no parent acquisition, variant generation, solver construction or execution, diagnostic collection, outcome construction, fitting, permutation, calibration, simulation, or power analysis.

## 1. Keep diagnostic exposure and held-out outcome units distinct

Rev 11 defines the counting unit for diagnostic exposure as diagnostic-bank **records per solver body**, not unique mathematical inputs. The counting unit remains the delivered bank record even when the bank contains repeated or permuted presentations.

The diagnostic exposure bank has eight strata, D1–D8, with eight raw records in each stratum:

| Diagnostic basis | Exposure vector \(R_1,\ldots,R_8\) | \(N\) | D6 representation |
|---|---:|---:|---|
| Record-level | \((8,8,8,8,8,8,8,8)\) | 64 | 4 canonical inputs × 2 ordered presentations |
| Canonical-level | \((8,8,8,8,8,4,8,8)\) | 60 | 4 unique canonical inputs |

The B1 likelihood outcome unit is different: one version × one canonical held-out development identity, with 78 canonical rows. In B1 v1.7, “canonical-record row” refers to this held-out outcome side only. It does not redefine the diagnostic exposure basis, and no 64-to-78 row alignment is intended or required.

## 2. Primary statistic and mandatory sensitivity

### 2.1 Primary: record-level N = 64

For each version v, supply all eight record-level definite-failure counts \(f^{(r)}_{v,j}\) and unresolved counts \(u^{(r)}_{v,j}\). Define

\[
k^{(r)}_{\mathrm{fail}}(v)=\sum_{j=1}^{8}f^{(r)}_{v,j},
\qquad
C^{(r)}_D(v)=
\frac{\max_j f^{(r)}_{v,j}}{k^{(r)}_{\mathrm{fail}}(v)}
\]

when \(k^{(r)}_{\mathrm{fail}}(v)>0\). The exposure basis is fixed at N = 64 and R_j = 8 for every stratum. This is the primary B1 diagnostic statistic.

The raw D6 records both count. Thus, when both presentations of one D6 canonical input are definite failures, that pair contributes two to \(f^{(r)}_{v,6}\) and two to \(k^{(r)}_{\mathrm{fail}}(v)\). This is record-weighted measurement; it is **not** a claim that the two records are independent observations.

### 2.2 Mandatory sensitivity: canonical-level N = 60

For every version, separately construct a canonical failure vector and recompute

\[
k^{(c)}_{\mathrm{fail}}(v)=\sum_{j=1}^{8}f^{(c)}_{v,j},
\qquad
C^{(c)}_D(v)=
\frac{\max_j f^{(c)}_{v,j}}{k^{(c)}_{\mathrm{fail}}(v)}
\]

when \(k^{(c)}_{\mathrm{fail}}(v)>0\), using \(R^{(c)}=(8,8,8,8,8,4,8,8)\) and N = 60. This is a mandatory, labelled **measurement/support sensitivity only**, not an alternative primary basis and not a second predictive-model sensitivity. It must be recomputed from its own canonical failure vector. It must not be obtained by averaging the two record-level values, selecting one ordering, or transforming a record-level C_D after the fact. The B1 v1.7 confirmatory predictive model uses only the record-primary N=64 C_D unless a separate, prospectively reviewed amendment defines a distinct canonical-level predictive estimand, model, reference procedure, and multiplicity treatment. The N=60 results in this addendum do not generate a second confirmatory test, p-value, or model comparison.

**Canonical D6 collapse operator (accepted in substance, not adopted).** The Repository Master accepted this operator in substance. For each D6 canonical input, apply the following rule to its two raw statuses in source-defined order:

- canonical D6 status is FAIL if either ordered presentation is FAIL;
- it is PASS only if both ordered presentations are PASS;
- otherwise it is UNRESOLVED.

Under this accepted operator, a D6 pair contributes at most one canonical failure and at most one canonical unresolved. A pair with two definite failures contributes two failures to the record-level vector but one to the canonical vector. A pair with one definite failure and one unresolved contributes one record-level failure and one record-level unresolved, and one canonical failure. A PASS/UNRESOLVED pair contributes one record-level unresolved and one canonical unresolved. The two raw statuses and their order remain preserved regardless of the canonical operator.

**Canonical exact cells and support must be re-derived.** For every version, construct the full canonical eight-stratum failure and unresolved vectors by applying the accepted D6 operator to each pair and retaining the single-record statuses in D1–D5 and D7–D8. From those canonical vectors, recompute both
\[
k^{(c)}_{\mathrm{fail}}(v)=\sum_{j=1}^{8}f^{(c)}_{v,j}
\quad\text{and}\quad
k^{(c)}_{\mathrm{unres}}(v)=\sum_{j=1}^{8}u^{(c)}_{v,j}.
\]
Then derive that version's canonical-basis exact cell independently as
\[
c^{(c)}(v)=\bigl(q(v),Z(v),k^{(c)}_{\mathrm{fail}}(v),k^{(c)}_{\mathrm{unres}}(v)\bigr).
\]
Re-evaluate canonical-basis cell membership, B1 support counts, and any canonical-basis fold/support diagnostics from these canonical vectors and cells. Do not carry over the record-primary cell label, \(k_{\mathrm{fail}}\), \(k_{\mathrm{unres}}\), parent/version incidence, or support/eligibility decision: both totals can change when the pair is collapsed. This re-derivation belongs only to the labelled N = 60 measurement/support sensitivity; it does not create a canonical-level predictive model, alter the record-primary confirmatory model, or authorize a support census or other calculation before the required project decisions and GO.

### 2.3 Zero-failure versions and B1 primary eligibility

For both exposure bases, when `k_fail = 0`, `C_D` is undefined. Retain the complete version row with the explicit status **NO OBSERVED FAILURES**, but do not assign a numeric zero to `C_D`, do not include it in any defined-`C_D` distribution or argmax denominator, and do not pass a numeric `C_D = 0` from Rev 11's legacy convention into the B1 v1.7 likelihood. The B1 primary support population excludes zero-failure versions; its eligible exact cells require `k_fail >= 2`. This preserves the distinction between Rev 11's legacy reporting convention and the B1 instrument.

### 2.4 Locking and capacity reporting

The primary and sensitivity bases are fixed before any B1 diagnostic manifest or outcome exists. Neither basis may be changed, promoted, demoted, or selected after either exists. Every version and every exact cell is reported on both bases in separate columns/tables. The two vectors, denominators, capacity envelopes, support counts, and C_D values must never be mixed.

The existing capacity addendum reports distinct static envelopes: the record-level contrast envelope is \(2\le k_{\mathrm{fail}}\le56\), while the canonical-level contrast envelope is \(2\le k_{\mathrm{fail}}\le53\). These are combinatorial attainable-value bounds, not empirical feasibility or observed population support. Under the present ruling, the record-level envelope applies to the primary exposure audit and the canonical envelope applies to the mandatory sensitivity. The earlier capacity-addendum recommendation to use canonical counting as the capacity basis does not displace the newly ruled record-level primary measurement basis; it remains relevant to the canonical sensitivity and to dependence-aware interpretation. Neither envelope is a prediction that any parent population will realize the required contrasts.

## 3. Mandatory outcome-blind argmax reporting

For every version with a complete failure vector and \(k^{(b)}_{\mathrm{fail}}(v)>0\), report the full set-valued argmax for each basis:

\[
A^{(b)}(v)=\{j:f^{(b)}_{v,j}=\max_{1\le s\le8}f^{(b)}_{v,s}\},
\qquad b\in\{r,c\}.
\]

Do not break ties or force one winning stratum. For each basis separately, report:

1. the full argmax set for every version;
2. the number and share of versions with defined \(C_D\) for which D6 is in the argmax set;
3. the number and share for which D6 is the sole argmax;
4. the number and share for which D6 is tied with at least one other stratum;
5. the denominator \(|\mathcal V_b^+|\), the number of complete versions with \(k^{(b)}_{\mathrm{fail}}(v)>0\), and the number of complete zero-failure versions with \(k^{(b)}_{\mathrm{fail}}(v)=0\) excluded from that denominator;
6. the number of versions with incomplete or missing failure/unresolved vectors, broken down by missing field/stratum and recorded reason, including incomplete D6 pairs.

For each basis separately, the manifest-level accounting must reconcile all candidate versions into mutually exclusive statuses: complete with \(k^{(b)}_{\mathrm{fail}}(v)>0\), complete with \(k^{(b)}_{\mathrm{fail}}(v)=0\), and incomplete/invalid. The incomplete category must never disappear from the denominator audit or be treated as all-zero. Such rows are missing evidence, not PASS, FAIL, UNRESOLVED, or \(C_D=0\) by default.

For basis \(b\in\{r,c\}\), let \(\mathcal V_b^+\) be the set of versions with a complete failure vector and \(k^{(b)}_{\mathrm{fail}}(v)>0\). The D6-in-argmax share is

\[
S^{(b)}_{D6}
=
\frac{\#\{v\in\mathcal V_b^+:6\in A^{(b)}(v)\}}
{|\mathcal V_b^+|}.
\]

Report sole-D6 and tied-D6 membership as a decomposition of this share. These summaries use diagnostic failure vectors only; no held-out outcome, correctness label, likelihood fit, or score may enter them. The canonical-basis argmax uses the separately constructed canonical failure vector and the D6 collapse operator accepted in substance, not adopted.

## 4. D6 raw-pair manifest and nine ordered states

D6 contains four canonical inputs, each represented by two ordered presentations. The manifest must retain one row per raw presentation and preserve the source ordering role exactly (original versus permutation). At minimum, each row must retain the version identity, parent identity, q, Z, D6 canonical identifier, presentation role/order, and raw status in {PASS, FAIL, UNRESOLVED}. Do not replace the two rows by a pair-level label in the raw manifest.

For each D6 canonical input, derive and report the ordered pair state. The nine possible states are:

| First presentation | Second presentation | Ordered pair state |
|---|---|---|
| PASS | PASS | PASS/PASS |
| PASS | FAIL | PASS/FAIL |
| PASS | UNRESOLVED | PASS/UNRESOLVED |
| FAIL | PASS | FAIL/PASS |
| FAIL | FAIL | FAIL/FAIL |
| FAIL | UNRESOLVED | FAIL/UNRESOLVED |
| UNRESOLVED | PASS | UNRESOLVED/PASS |
| UNRESOLVED | FAIL | UNRESOLVED/FAIL |
| UNRESOLVED | UNRESOLVED | UNRESOLVED/UNRESOLVED |

The pair state is ordered, not sorted: PASS/FAIL and FAIL/PASS remain distinct. The record-level f6 is the count of raw D6 records with definite FAIL; record-level u6 is the count with UNRESOLVED. The raw pair state is retained alongside those counts.

### 4.1 Diagnostic failure attribution

A raw diagnostic record may contribute to the record-level definite-failure count \(f^{(r)}_{v,j}\) only after it has been classified under an adopted execution/status policy as a **protocol-valid, solver-attributable failure**. The same attribution standard stated in the separate H6 decision record applies here; the diagnostic exposure count must not treat every non-PASS event as a solver failure.

The occurrence of a timeout or memory-limit event is not, by itself, sufficient to classify a diagnostic record as a definite \(\mathrm{FAIL}\). Output-capture failures, malformed transport, and other infrastructure or measurement failures must not be converted into solver correctness failures. These events do not enter \(f^{(r)}_{v,j}\) merely because the run did not produce an ordinary PASS result.

This addendum does **not** decide whether any such event is ultimately classified as \(\mathrm{UNRESOLVED}\), incomplete/invalid, or another policy-defined state. That mapping belongs to the separate Stage 2 execution/status policy, which remains open. Preserve the raw event and reason code. Until the policy is adopted, do not assign a default PASS, definite FAIL, UNRESOLVED, or zero-count contribution by convenience. A vector containing records whose required classification is unavailable must be reported as incomplete/invalid rather than silently treated as complete.

The canonical D6 collapse operator is **accepted in substance, not adopted**; it applies only after both raw presentation statuses have been classified under the applicable status policy. This wording is consistent with §2.2. This subsection does not itself adopt the operator or authorize either measurement calculation.

## 5. What D6 dependence changes — and what it does not

The two D6 records are treated in the current measurement ruling as ordered presentations of the same canonical input; their outcomes are therefore paired/dependent. Rev 1.4 §2.5's conditional-independence assumption for diagnostic records does not represent this known within-pair dependence. Any stochastic calibration or power simulation that uses the independent-record D6 law is stale and must be replaced before it is used.

**Presentation provenance is not yet established for the B1 diagnostic bank.** This addendum therefore does not describe the pair as an exact reversal, and does not assert that the B1-specific second presentation is generated by a particular permutation operation. The owner-accepted v0.21 operational taxonomy v0.4 defines its own D6 as one original ordering plus one **non-identity permutation**. That acceptance is scoped to the v0.21 route, not B1 Rev 1.4/v1.7. The separate v0.21 generation-protocol amendment v0.2.1 specifies member B as the **exact reverse** of member A, but that amendment is explicitly draft-only, not frozen, and carries no generation or execution GO. The v0.4 owner-acceptance record expressly excludes generation-protocol freeze and execution authorization. Neither v0.21 document establishes the B1 diagnostic bank's exact ordering rule.

Accordingly, preserve the two actual B1 D6 input arrays and their source role labels in any future authorized manifest. Describe only the two supplied ordered presentations unless and until a B1-specific authoritative construction record is identified, pinned, and shown to apply. Do not import the v0.21 non-identity or exact-reversal rule into B1 by analogy.

The scope is deliberately narrow:

- The record-level primary statistic remains record-weighted. It is not changed to canonical weighting merely because the two D6 records are dependent.
- The B1 permutation mechanics reassign realized version-level C_D labels. They condition on realized labels; they do not require the two raw records inside D6 to be independent.
- D6 pair dependence alone neither establishes nor refutes V1. V1 concerns the joint assignment law of version-level C_D labels across versions/parents within exact cells, and their independence from attached outcome vectors under the declared null. The pair-level dependence model and V1 are separate obligations.

Any stochastic calibration must use a joint pair-level model for the two ordered D6 statuses, with a canonical-input effect shared within the pair and an explicit order effect. The pooling rule across versions/parents/canonical inputs must be fixed before calibration. Do not estimate a per-version intraclass correlation from only four D6 pairs per version. If a parent-by-order response is allowed, it must be represented in the model; if it is excluded, the exclusion requires a prespecified substantive justification. No such model is approved or executed by this draft.

The two supplied D6 presentations can support only a comparison of those presentations as actually specified and supplied. They must not be described as a reversal-only design without B1-specific authoritative provenance, or as a general test of arbitrary-order invariance.

## 6. Limits and execution boundary

This addendum does not establish the actual parent-level distribution of C_D, within-cell variation, exchangeability, predictive value, or any scientific result. It does not create a B1 manifest or Y(v,r) matrix. Existing B1 gates and execution restrictions remain in force. The three Stage 2 engineering blockers—memory enforcement, output capture, and timeout/memory outcome policy—remain open.

## 7. Source snapshot inspected for this draft

All source references below were read from master at commit 2d57c5a33fb1071fe7203f51234dcb36967e19e6:

| Source | Path | Git blob |
|---|---|---|
| Rev 11 audit protocol | LC518_A2_AUDIT_PROTOCOL_DRAFT_2026-11-06.md | fde945063260f340a4383c2ee9f7cd275d0637c3 |
| Rev 1.4 probability specification | lc518-150/review-v1.2/b1-m1-joint-incidence-feasibility/B1_M1_JOINT_INCIDENCE_FEASIBILITY_SPEC_2026-11-12_v1.4.md | 3728146356a74363a94fe75a87fd06c483954ee2 |
| B1 v1.7 analysis plan | lc518-150/review-v1.2/b1-m1-joint-incidence-feasibility/B1_ANALYSIS_PLAN_2026-11-14_v1.7.md | 8c666e501a31726c728447d155045c0b20adc178 |
| C_D measurement register | reviews/analytical-validity-2026-11-18/CD_MEASUREMENT_SPEC_2026-11-19.md | 923655f20337b99f11e400f3428d1d18ac34c96d |
| Capacity and power addendum | LC518_CAPACITY_AND_POWER_ADDENDUM_2026-11-10.md | 77fa72cf37702f64081b0558e23a6765a6b53082 |

The symbolic plan's frozen status is established by the separate GPT acceptance record (not by the v1.7 draft-time header): `GPT_ACCEPTANCE_RECORD_B1_ANALYSIS_PLAN_V1.7_2026-11-14.md`, branch `gpt/b1-m1-rev1.2-review-chain-2026-11-14`, Git blob `ea51d72f4f85c5d832d72add561b4c93472c364a`, raw-byte SHA-256 `b65ac7270cbcfa7df14441c0fe8d8699d8c87ef1a77bf83391a1b5b71828792f`. The accepted scope is symbolic-plan freeze only, not an execution GO.

The following separate v0.21 records were inspected solely to adjudicate the provenance claim above; they are **not** controlling B1 sources:

| Separate v0.21 source | Path | Branch | Git blob |
|---|---|---|---|
| Owner-accepted operational taxonomy v0.4 | docs/LC518_V0_21_OPERATIONAL_DIAGNOSTIC_STRATA_SPEC_2026-11-21_v0.4.md | gpt/lc518-v021-operational-strata-spec-2026-11-21 | 8873389a0b38a7c9a1307f1c4f9fe4f7dee13def |
| v0.4 owner-acceptance record (acceptance scoped to v0.4 only) | docs/LC518_V021_V04_OWNER_ACCEPTANCE_2026-11-21.md | gpt/lc518-v021-operational-strata-spec-2026-11-21 | 472b7f1f94ee6fa1792f3f833a5418a77e93e9e9 |
| v0.2.1 generation-protocol amendment (DRAFT; not frozen; no GO) | docs/LC518_V021_DIAGNOSTIC_BANK_GENERATION_PROTOCOL_2026-11-21_v0.2.1_AMENDMENT.md | gpt/lc518-v021-generation-protocol-2026-11-21 | e0f05509f56b81afe3efefdec525450fc1eb7872 |

**End of GPT 1 draft. Not adopted; no execution authorized.**