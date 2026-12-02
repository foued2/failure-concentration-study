# LC518_TASK_CONTRACT.md — Coin Change II Formal Task Contract

**Study package:** lc518-150
**Version:** 1.0 (FROZEN)
**Freeze date:** 2026-11-24
**Authorization:** GLM_WORK_ORDER.md v1.0 (commit `4608922`), §5 item 3
**Status:** Frozen v1.0 — no edits permitted without a new version header and stated reason

---

## 1. Task definition

**Task:** Coin Change II (LeetCode 518).

Given an integer `amount` and a list of `n` distinct coin denominations, count the number of combinations (order-independent, unlimited reuse of each coin) that sum to `amount`.

Formally, for distinct denominations `c₁, ..., cₙ` and target `amount ≥ 0`, the count is the number of multisets of denominations whose elements sum to `amount`. Order of coins within a combination does not matter; each denomination may be used any number of times (including zero).

---

## 2. Input contract (matches BANK_DESIGN.md §1)

The following constraints hold for every input accepted under this contract. Invalid-input behaviour is outside the study contract (§3).

| Parameter | Constraint | Source |
|---|---|---|
| `n` | `n ∈ [1, 300]` — number of coin denominations | BANK_DESIGN.md §1 |
| `coins` | distinct; each coin `cᵢ ∈ [1, 5000]` | BANK_DESIGN.md §1 |
| `amount` | `amount ∈ [0, 5000]` | BANK_DESIGN.md §1 |
| oracle answer | fits a signed 32-bit integer `[-2³¹, 2³¹-1]` | BANK_DESIGN.md §1 |

### 2.1 Canonical identity

The canonical identity of an instance is `(amount, tuple(sorted(coins)))`, per BANK_DESIGN.md §2. All permutations of one mathematical instance share one canonical identity. Canonical disjointness between diagnostic and held-out banks is machine-checked (BANK_DESIGN.md §2, §9).

Invalid input (e.g., duplicate coins, coin outside `[1, 5000]`, amount outside `[0, 5000]`, `n` outside `[1, 300]`) is outside this contract. No behaviour is specified for invalid inputs (§3).

---

## 3. Out-of-scope behaviour

Invalid-input behaviour is outside the study contract (BANK_DESIGN.md §1). No result, exception type, return value, or runtime property is required or defined for inputs violating §2. A solver may return anything, raise any exception, or behave arbitrarily on invalid inputs without violating this contract.

---

## 4. Output contract

A solver invocation `solve(amount, coins)` must return an object `out` satisfying:

1. **Exact type:** `type(out) is int`. The returned object must have the exact Python type `int`.
2. **`bool` rejected:** `bool` is not accepted even though `bool` is a subclass of `int` in Python. `type(out) is int` is `False` for `True`/`False`, so booleans fail this check outright.
3. **Value correctness:** `out` equals the reference count computed per §7.

Any deviation is a failure manifestation per §7.

---

## 5. Correctness definition (per ANALYSIS_SPEC.md §2)

One solver/input execution is **correct** (status PASS) if and only if all of the following hold:

1. **Pinned execution conditions:** the call completes under the pinned execution conditions declared by the execution protocol (interpreter pin, runtime/memory budgets, timeout rule). The execution protocol is a separate pending external input (ANALYSIS_SPEC.md §9); no such budget is declared in this phase and none is invented here.
2. **Exact type:** `type(returned object) is int`. An `isinstance(out, int)` check is insufficient; `bool` values are explicitly rejected.
3. **Value equality:** the returned value equals the reference count defined in §7.

An execution failing any of these conditions is not correct. Statuses are defined in §6; failure manifestations are typed per §7.

---

## 6. Statuses (per work order §8)

The status of one solver/input execution is one of:

| Status | Meaning |
|---|---|
| `PASS` | correct per §5 |
| `FAIL` | incorrect per §5, with a typed failure manifestation per §7 |
| `UNRESOLVED` | neither PASS nor FAIL; counted separately, always (ANALYSIS_SPEC.md §2) |

`UNRESOLVED` is neither PASS nor FAIL and is counted separately, always. It is not silently counted as wrong or discarded without reporting coverage (ANALYSIS_SPEC.md §2, §5).

---

## 7. Failure manifestations (typed, never collapsed)

Failure manifestations are typed and never collapsed into a single bit in the retained record. Binary summaries may be derived later; the typed record remains authoritative (work order §8).

### 7.1 Wrong answer

The call returns an object of exact type `int` whose value does not equal the reference count.

### 7.2 Invalid return type

The call returns an object whose exact type is not `int`. This includes `bool` (`True`/`False`), `float`, `str`, `list`, `None`, or any other non-`int` type. `bool` is explicitly called out: although `isinstance(True, int)` is `True`, `type(True) is int` is `False`, so a boolean return is an invalid return type, not a correct `int`.

### 7.3 Exception

The call raises any exception during execution (including, but not limited to, `RecursionError`, `MemoryError`, `TypeError`, `ValueError`, `IndexError`, `KeyboardInterrupt`, `SystemExit`).

### 7.4 Timeout / resource breach

The call exceeds the declared runtime or memory budget. **NOT yet declared in this phase.** Timeout/resource classification is impossible until a separate execution protocol declares runtime, memory budget, and timeout rule (work order §8; ANALYSIS_SPEC.md §2). No such budget exists in this phase and none is invented here. A resource-inefficient candidate may be documented as a designed performance risk, but it cannot be labelled an observed timeout until the execution protocol is declared (work order §8).

### 7.5 Other explicitly defined status

Any other explicitly defined failure manifestation not listed above. These are recorded as-is and never collapsed with the typed manifestations above.

---

## 8. Reference implementation

The reference (oracle) implementation is one-dimensional dynamic programming with coins in the outer loop and amounts updated in increasing order:

```
dp[0] = 1
for coin in coins:
    for a in range(coin, amount + 1):
        dp[a] += dp[a - coin]
return dp[amount]
```

This counts combinations (order-independent) because each coin is processed exactly once in the outer loop, so each combination is counted once regardless of coin order within the combination. Unlimited reuse is encoded by the increasing inner loop (`a` from `coin` to `amount`), which permits the same coin to be used multiple times.

The oracle answer must fit a signed 32-bit integer `[-2³¹, 2³¹-1]`, enforced by the int32 guard at bank generation time (BANK_DESIGN.md §4).

---

## 9. Cross-check

Two independent cross-checks validate the reference implementation:

### 9.1 Two-dimensional coin-index/amount DP

An algorithmically distinct two-dimensional DP formulation over `(coin index, amount)`:

```
dp[i][a] = number of combinations using coins[0..i] that sum to a
dp[0][0] = 1
dp[0][a] = 0 for a > 0
for i in range(1, n + 1):
    for a in range(0, amount + 1):
        dp[i][a] = dp[i-1][a]  # exclude coin i-1
        if a >= coins[i-1]:
            dp[i][a] += dp[i][a - coins[i-1]]  # include coin i-1 (unlimited reuse)
return dp[n][amount]
```

This is algorithmically distinct from the 1-D reference (different state space, different recurrence order). Cross-check the two DP implementations over the complete finite input banks (work order §7).

### 9.2 Exhaustive multiplicity enumeration (small inputs only)

For small inputs only (predeclared bounded small-input set), enumerate all multiplicity vectors `(m₁, ..., mₙ)` with `mᵢ ≥ 0` and `Σ mᵢ·cᵢ = amount`, and count them. Compare both DP implementations against this exhaustive enumeration on the predeclared bounded small-input set (work order §7).

Record source hashes, recurrences, test domains, and outputs. Oracle tests execute oracle implementations only; they must never import, instantiate, call, or otherwise execute any of the 150 candidate solver bodies (work order §7).

---

## 10. §7 — Generalization limits

Results from this study apply **only** to:

1. the declared construction process (work order §3),
2. this task contract (LC518_TASK_CONTRACT.md v1.0),
3. the pinned execution protocol (a separate pending external input),
4. the 80-record held-out distribution (BANK_DESIGN.md §5).

They do **not** automatically generalize to all LeetCode submissions, all LC518 inputs, or natural/independently generated solver populations (ANALYSIS_SPEC.md §8; work order §16). This is a deliberately constructed LC518 population, not a sample of arbitrary programs or every possible solver (work order §1, §16).

---

## 11. Cross-references

- `BANK_DESIGN.md` §1 — input domain constraints (`n`, `coins`, `amount`, int32 guard); §2 — canonical identity rule; §4 — deterministic generation, int32 guard, validity guard; §5 — held-out strata and weights; §7 — bank separation guarantees.
- `ANALYSIS_SPEC.md` §2 — correctness definition, statuses, failure manifestations; §5 — held-out correctness score Q; §8 — limitations (generalization); §9 — pending external inputs (execution protocol).
- `GLM_WORK_ORDER.md` (commit `4608922`) §5 item 3 — task contract deliverable; §7 — oracle construction; §8 — failure-observation record and statuses; §9 — primary analysis; §10 — secondary analysis; §16 — final scientific restriction.

---

## 12. Freeze record

**Frozen content:** §1–§12.
**Version:** 1.0 (FROZEN).
**Freeze date:** 2026-11-24.

Any change requires a new version header and a stated reason; silent edits are prohibited. This document is frozen before any candidate solver body execution and before any candidate outcome is observed.
