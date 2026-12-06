# LC518 Capacity Addendum — Frontier and Counting-Convention Correction Note

**Date:** 2026-12-06  
**Status:** corrective arithmetic note submitted for review; separate from, and not a rewrite of, the historical addendum.  
**Applies to:** `LC518_CAPACITY_AND_POWER_ADDENDUM_2026-11-10.md`, §2, as present on `master` at commit `95d1a7dd13c97045af01dead1bb548e2759f7b29` (addendum blob `77fa72cf37702f64081b0558e23a6765a6b53082`).

## 1. Scope and disposition

The two capacity thresholds and the published cumulative allocation-vector counts are unchanged:

| Counting basis | Capacities | Contrastable range | Published cumulative count (includes k=0 and k=1) |
|---|---:|---:|---:|
| Record-level | 8 × 8 | 2 ≤ k ≤ 56 | 43,040,286 through k=56 |
| Canonical | 8 × 7, 4 × 1 | 2 ≤ k ≤ 53 | 23,911,851 through k=53 |

The frontier descriptions immediately below that table are not correct under the stated capacity vectors. This note corrects those descriptions, defines two distinct combinatorial counting conventions, and cross-references later documents that correctly state the capacity bounds. It does not change the published cumulative counts, either contrastable range, the measurement basis, or any adopted ruling or gate.

The counts in this note concern labelled integer failure-allocation vectors subject only to the stated per-stratum capacities. They are not counts of parents, solvers, candidate programs, or observed outcomes.

## 2. Generating functions and strict-range totals

The record-level and canonical generating functions are:

- Record-level: `G_R(x) = (1 + x + ... + x^8)^8`.
- Canonical: `G_C(x) = (1 + x + ... + x^8)^7 (1 + x + ... + x^4)`.

The coefficient of `x^k` is the number of labelled feasible allocation vectors with total failure count `k`.

The addendum's cumulative column includes the coefficient at k=0 (one zero vector) and at k=1 (eight one-failure vectors). Therefore, for the strict contrastable ranges beginning at k=2, subtract exactly nine vectors:

| Basis | Cumulative count through last contrastable k | Strict total for 2 ≤ k ≤ k_max |
|---|---:|---:|
| Record-level, k_max=56 | 43,040,286 | **43,040,277** |
| Canonical, k_max=53 | 23,911,851 | **23,911,842** |

The existing addendum's totals remain correct under its stated cumulative-column definition. The strict-range totals above are an additional convention, not replacements for the published totals.

## 3. Corrected frontier distributions

### 3.1 Record-level frontier

The record-level capacity vector is `(8,8,8,8,8,8,8,8)`, with total capacity 64.

**At k=57**, define the deficits by `d_j = 8 - f_j`. They are nonnegative and sum to `64 - 57 = 7`. The number of feasible allocations is the number of weak compositions of 7 into 8 parts:

`binom(7 + 8 - 1, 8 - 1) = binom(14,7) = 3,432`.

Because seven units of deficit are distributed across eight strata, at least one deficit is zero. Thus every feasible allocation has at least one stratum at capacity 8, and **all 3,432 allocations have maximum stratum count 8**.

There are exactly 8 allocations with exactly one full stratum: choose that stratum, and each of the other seven deficits must equal 1. The other **3,424** allocations have at least two full strata. The addendum's statement that the remaining 96 allocations have maximum 6 is impossible under the stated capacities.

**At k=56**, there are `binom(8 + 8 - 1, 8 - 1) = binom(15,7) = 6,435` feasible allocations. Exactly one allocation, `(7,7,7,7,7,7,7,7)`, has maximum 7. The other 6,434 allocations have at least one stratum at capacity 8 and therefore have maximum 8.

Accordingly, “the only feasible shape has the maximum at 7” is accurate only if it means that there is a unique allocation attaining the minimum possible maximum. It must not be read as saying that all 6,435 allocations have maximum 7.

### 3.2 Canonical frontier

The canonical capacity vector is `(8,8,8,8,8,4,8,8)`, with total capacity 60. The sixth stratum (D6) in this vector is the distinguished capacity-four stratum.

**At k=53**, total unused capacity is 7. Let `d_6` be the deficit in the distinguished capacity-four stratum. The seven capacity-eight strata have nonnegative deficits summing to `7 - d_6`.

| Distinguished-stratum deficit d_6 | Deficit across seven capacity-eight strata | Labelled allocation vectors | Classes if the seven equal-capacity strata are interchangeable |
|---:|---:|---:|---:|
| 0 | 7 | 1,716 | 15 |
| 1 | 6 | 924 | 11 |
| 2 | 5 | 462 | 7 |
| 3 | 4 | 210 | 5 |
| 4 | 3 | 84 | 3 |
| **Total** | | **3,396** | **41** |

For a fixed `d_6`, the labelled-vector count is the weak-composition count `binom((7-d_6)+6,6)`. Under the stated interchangeability convention, the class count is the integer-partition number `p(7-d_6)`. Thus the total number of symmetry classes is:

`p(7) + p(6) + p(5) + p(4) + p(3) = 15 + 11 + 7 + 5 + 3 = 41`.

Exactly one labelled allocation has maximum 7: the seven capacity-eight strata each contain 7 failures and the capacity-four stratum contains 4, giving `(7,7,7,7,7,4,7,7)`. Every other allocation has at least one capacity-eight stratum full, so its maximum is 8. The 3,396 labelled allocations therefore divide into **one allocation with maximum 7 and 3,395 with maximum 8**. The attainable concentration values at k=53 are exactly `C_D ∈ {7/53, 8/53}`.

The value `29/53` is impossible under these capacities: no stratum can contain more than 8 failures.

**At k=54**, total unused capacity is 6. The number of feasible allocations is:

`sum_{d_6=0..4} binom((6-d_6)+6,6) = 924 + 462 + 210 + 84 + 28 = 1,708`.

The seven capacity-eight strata cannot all have positive deficit because that would require at least 7 units of deficit. At least one is therefore full in every feasible allocation. **All 1,708 allocations have maximum 8**, and `C_D = 8/54` throughout this frontier.

The addendum's statement that the maximum equals k is impossible under the stated capacities: every stratum count is at most 8, while k=54. The term “slack-relaxed frontier” is not defined in the addendum; absent a separately specified capacity model, the stated capacities give the result above.

### 3.3 What “partition” counts mean

The addendum reports “8 distinct stratum-level partitions” at k=53 and “784 partitions” at k=54, but does not define what constitutes a partition or which allocations are treated as equivalent. Those numbers cannot be independently interpreted from the text as written.

The **41** figure above applies only under this explicit equivalence relation: the seven capacity-eight strata are interchangeable, while the capacity-four stratum remains distinguished. Under the same convention, the k=54 allocation vectors form:

`p(6) + p(5) + p(4) + p(3) + p(2) = 11 + 7 + 5 + 3 + 2 = 28`

classes.

The 3,396 and 1,708 counts are labelled allocation-vector counts; 41 and 28 are counts of equivalence classes under the stated quotient. They are different objects. **The equivalence classes must not be treated as equally probable allocation outcomes.** The figures 41 and 28 are not asserted to be the meaning intended by the addendum, and they do not validate its reported 8 or 784. A partition count should be reported only after its equivalence relation is specified.

## 4. Two explicit meanings of “eligible allocation”

The word “eligible” is ambiguous unless its counting rule is stated. The following two definitions answer different combinatorial questions. Neither is a substitute for B1 parent/cell support or any study-level eligibility rule.

### Definition A — all labelled allocations in the strict contrastable range

Count every labelled allocation vector satisfying the capacity constraints and `2 ≤ k ≤ k_max`, including vectors with `C_D = 1`.

| Basis | Strict range | Definition A count |
|---|---:|---:|
| Record-level | 2 ≤ k ≤ 56 | **43,040,277** |
| Canonical | 2 ≤ k ≤ 53 | **23,911,842** |

These are the strict-range totals derived in §2.

### Definition B — only allocations with C_D < 1

In addition to the capacity constraints and strict k range, require `C_D < 1`. For `k > 0`, this is equivalent to `max_j f_j < k`; it excludes allocations in which all failures lie in one stratum.

The excluded single-stratum allocations are disjoint across the stratum receiving all failures:

- **Record-level:** each of the 8 strata can contain all failures for any `k=2,...,8`. This excludes `8 × 7 = 56` vectors.
- **Canonical:** each of the 7 capacity-eight strata can contain all failures for any `k=2,...,8`, and the one capacity-four stratum can contain all failures for `k=2,...,4`. This excludes **`7 × 7 + 1 × 3 = 49 + 3 = 52`** vectors.

Therefore:

| Basis | Definition A: all allocations | Excluded allocations with C_D=1 | Definition B: allocations with C_D<1 |
|---|---:|---:|---:|
| Record-level | 43,040,277 | 56 | **43,040,221** |
| Canonical | 23,911,842 | 52 | **23,911,790** |

Any subsequent use of “eligible allocations” must identify Definition A or Definition B. Definition B is a purely combinatorial exclusion of single-stratum allocations; it does not establish a useful concentration contrast at each k, a supported parent cell, or a predictive estimand.

## 5. Reachable C_D at the upper boundary

The corrected boundary support is:

| Basis | Last contrastable k | Values of C_D at that k | Lower-maximum labelled vectors | Total labelled vectors at that k | First forced-8 k |
|---|---:|---|---:|---:|---:|
| Record-level | 56 | {7/56, 8/56} | 1 | 6,435 | 57 |
| Canonical | 53 | {7/53, 8/53} | 1 | 3,396 | 54 |

At each last contrastable total, only one labelled allocation attains the lower maximum. The corresponding shares, **1/6,435** and **1/3,396**, are proportions of the finite sets of labelled allocation vectors. They are not probabilities unless a uniform distribution over those vectors is separately assumed; no such allocation probability model is supplied here.

At the next total, the maximum is forced to 8 in every feasible allocation. For record-level k=57, all 3,432 allocations have maximum 8. For canonical k=54, all 1,708 allocations have maximum 8.

Under the seven-strata interchangeability quotient at canonical k=53, the unique lower-maximum vector forms one class; the other 40 classes have maximum 8. This is a structural class count, not a probability distribution.

The result sharpens the capacity caveat: the canonical envelope permits mathematical concentration variation through k=53, but at its final contrastable total the lower-concentration allocation is unique among 3,396 labelled vectors. It does not establish how frequently real or naturally generated solvers occupy any of these vectors.

## 6. Downstream documents and search boundary

The following later master documents independently state correct parts of the capacity result and should be read together with this correction:

1. [LC518 Population Model Audit, §1](https://github.com/foued2/failure-concentration-study/blob/95d1a7dd13c97045af01dead1bb548e2759f7b29/LC518_POPULATION_MODEL_AUDIT_2026-11-10.md#L8-L16) records the correct contrastable ranges, 2 ≤ k ≤ 56 and 2 ≤ k ≤ 53, and the canonical frontier witnesses.
2. [C_D Measurement Specification, §2](https://github.com/foued2/failure-concentration-study/blob/95d1a7dd13c97045af01dead1bb548e2759f7b29/reviews/analytical-validity-2026-11-18/CD_MEASUREMENT_SPEC_2026-11-19.md#L51-L73) distinguishes the record-level and canonical exposure schemes, repeats the canonical capacity envelope and record-level upper bound, and explains why the two bases are different statistics.
3. [Novelty and Positioning Register, canonical-level support discussion](https://github.com/foued2/failure-concentration-study/blob/95d1a7dd13c97045af01dead1bb548e2759f7b29/reviews/analytical-validity-2026-11-18/NOVELTY_AND_POSITIONING_REGISTER_2026-11-19.md) gives the canonical k=54 argument: if the maximum were at most 7, total capacity would be at most `4 + 7 × 7 = 53`, so maximum 8 is forced at k=54.

A repository search of the inspected master text found the false frontier expressions in the capacity addendum, with no later occurrence of the specific claims “96 allocations,” “29/53,” “8 distinct stratum-level partitions,” or “784 partitions.” No later power or exact-permutation-resolution document was found to reuse those false figures. This is a bounded search of the inspected master text, not a claim about every historical branch or unindexed artifact.

## 7. Inferential and governance impact

The correction leaves the addendum's published cumulative counts and both contrastable ranges intact. It does not change the exact-permutation lower bound `p ≥ 2/m`, the necessary `m ≥ 40` condition at α=0.05, any power multiplier, the B1 estimand, or any gate or execution authorization.

The scientific disposition is unchanged. Capacity determines the combinatorial support permitted by the bank layout; it does not determine the population distribution over that support. The one-vector lower-concentration frontier result is not evidence that real solver populations realize that contrast, nor that concentration predicts correctness.

This is a documentary correction only. The population-build NO-GO remains effective, Stage 2 remains parked, and no solver execution, Y coding, population construction, fitting, or scientific inference is authorized by this note.
