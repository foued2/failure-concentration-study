# LC518 Capacity Addendum — Frontier Correction Note

**Date:** 2026-12-06  
**Status:** corrective arithmetic note submitted for review; separate from, and not a rewrite of, the historical addendum.  
**Applies to:** `LC518_CAPACITY_AND_POWER_ADDENDUM_2026-11-10.md`, §2, as present on `master` at commit `95d1a7dd13c97045af01dead1bb548e2759f7b29` (addendum blob `77fa72cf37702f64081b0558e23a6765a6b53082`).

## 1. Scope and disposition

The two capacity thresholds and the cumulative allocation-vector counts in the addendum's table are unchanged:

| Counting basis | Capacities | Contrastable range | Published cumulative count |
|---|---:|---:|---:|
| Record-level | 8 × 8 | 2 ≤ k ≤ 56 | 43,040,286 through k=56 |
| Canonical | 8 × 7, 4 × 1 | 2 ≤ k ≤ 53 | 23,911,851 through k=53 |

The frontier descriptions immediately below that table are not correct under the stated capacity vectors. This note corrects those descriptions only. It does not replace the cumulative counts, change either contrastable range, change the measurement basis, or amend any adopted ruling or gate.

## 2. Record-level frontier

The record-level capacity vector is `(8,8,8,8,8,8,8,8)`, with total capacity 64.

### k=57

Define the deficits by `d_j = 8 - f_j`. Then each `d_j` is nonnegative and the deficits sum to `64 - 57 = 7`.

The number of feasible allocations is therefore the number of weak compositions of 7 into 8 parts:

`binom(7 + 8 - 1, 8 - 1) = binom(14,7) = 3,432`.

Because seven units of deficit are distributed across eight strata, at least one deficit is zero. Thus every feasible allocation has at least one stratum at capacity 8, and **all 3,432 allocations have maximum stratum count 8**.

There are exactly 8 allocations with exactly one full stratum: for each choice of that stratum, all seven other deficits must equal 1. The other 3,424 allocations have at least two full strata. The addendum's statement that the remaining 96 allocations have maximum 6 is impossible under the stated capacities.

### k=56

There are `binom(8 + 8 - 1, 8 - 1) = binom(15,7) = 6,435` feasible allocations. Exactly one allocation, `(7,7,7,7,7,7,7,7)`, has maximum 7. The other 6,434 allocations have at least one stratum at capacity 8 and therefore have maximum 8.

Accordingly, “the only feasible shape has the maximum at 7” is accurate only if it means that there is a unique allocation attaining the minimum possible maximum. It must not be read as saying that all 6,435 allocations have maximum 7.

## 3. Canonical frontier

The canonical capacity vector is `(8,8,8,8,8,8,8,4)`, with total capacity 60. The final stratum in this vector is the capacity-four stratum.

### k=53

There are 7 units of total deficit from capacity. Let `d` be the deficit in the capacity-four stratum. The other seven deficits are nonnegative. The number of feasible allocations is:

`sum_{d=0..4} binom((7-d)+6,6) = sum_{n=3..7} binom(n+6,6) = 3,396`.

Exactly one allocation has maximum 7: the seven capacity-eight strata each contain 7 failures and the capacity-four stratum contains 4, giving `(7,7,7,7,7,7,7,4)`.

Every other allocation has at least one capacity-eight stratum full, so its maximum is 8. Thus the 3,396 allocations divide into **one allocation with maximum 7 and 3,395 with maximum 8**. The attainable concentration values at k=53 are exactly `C_D ∈ {7/53, 8/53}`.

The value `29/53` is impossible under these capacities: no stratum can contain more than 8 failures.

### k=54

There are 6 units of total deficit. The number of feasible allocations is:

`sum_{d=0..4} binom((6-d)+6,6) = sum_{n=2..6} binom(n+6,6) = 1,708`.

The seven capacity-eight strata cannot all have positive deficit because that would require at least 7 units of deficit. At least one is therefore full in every feasible allocation. **All 1,708 allocations have maximum 8**, and `C_D = 8/54` throughout this frontier.

The addendum's statement that the maximum equals k is impossible under the stated capacities: every stratum count is at most 8, while k=54. The term “slack-relaxed frontier” is not defined in the addendum; absent a separately specified capacity model, the stated capacities give the result above.

## 4. “Partition” counts are undefined without an equivalence rule

The addendum reports “8 distinct stratum-level partitions” at k=53, and “784 partitions” at k=54, but does not define what constitutes a partition or which allocations are treated as equivalent. Those numbers cannot be independently interpreted from the text as written.

One explicit possible convention is to treat the seven capacity-eight strata as interchangeable while keeping the capacity-four stratum distinguished. Under that particular quotient, the k=53 allocation vectors form:

`p(3) + p(4) + p(5) + p(6) + p(7) = 3 + 5 + 7 + 11 + 15 = 41`

classes, where `p(n)` is the integer-partition function. Under the same convention, the k=54 vectors form `p(2) + p(3) + p(4) + p(5) + p(6) = 28` classes.

The figures 41 and 28 are conditional on that stated equivalence convention. They are **not** asserted to be the meaning intended by the addendum, and they do not validate its reported 8 or 784. A partition count should be reported only after its equivalence relation is specified.

## 5. What the corrected frontier says about reachable C_D

The corrected boundary support is:

| Basis | Last contrastable k | Values of C_D at that k | First forced-8 k | Values thereafter |
|---|---:|---|---:|---|
| Record-level | 56 | {7/56, 8/56} | 57 | 8/k, for 57 ≤ k ≤ 64 |
| Canonical | 53 | {7/53, 8/53} | 54 | 8/k, for 54 ≤ k ≤ 60 |

At each last contrastable total, only one allocation attains the lower maximum; all other allocations already have maximum 8. At the next total, the maximum is forced to 8 in every allocation. This describes the **combinatorial support** allowed by the capacity vectors. It does not describe how a parent population is distributed over those allocations, and it supplies no empirical frequency, parent-level support, power, or predictive result.

## 6. Downstream and inferential impact

A repository search at the inspected master commit found the false frontier expressions in the capacity addendum, with no later occurrence of the specific claims “96 allocations,” “29/53,” “8 distinct stratum-level partitions,” or “784 partitions.” The later `LC518_POPULATION_MODEL_AUDIT_2026-11-10.md` repeats the valid contrast thresholds and describes the canonical k=53 and k=54 frontiers consistently with the corrected results.

The correction therefore leaves the published cumulative counts and both contrastable ranges intact. It does not change the exact-permutation lower bound `p ≥ 2/m`, the necessary `m ≥ 40` condition at α=0.05, any power multiplier, the B1 estimand, or any gate or execution authorization. The scientific disposition remains unchanged: the capacity envelope is a necessary static bound, not evidence that the population realizes the available concentration contrasts.
