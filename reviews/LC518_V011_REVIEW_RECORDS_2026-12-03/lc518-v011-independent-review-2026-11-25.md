# LC518 — Independent adversarial review of allocation proposal v0.1.1 (F-1/F-2 corrected candidate)

**Reviewer:** GLM (Claude-side independent reviewer)
**Date of record:** 2026-11-25 (operational session date; formal chronology still pending owner adjudication)
**Object under review:** the v0.1.1 local review candidate as specified by four records supplied to the reviewer: `F1_F2_RESOLUTION_RECORD_v0.1.1.md`, `CLAUDE_REVIEW_REQUEST_v0.1.1.md`, `CONSTRUCTION_GUARDRAILS_v0.1.1.md`, and the GLM MC-2.2.1 status memo.
**Status of object:** proposed new design. Not a recovered annex. Not adopted, not frozen, not authorized for construction.

---

## 0. Verdict

**CONDITIONAL PASS — scoped.**

The scope of this verdict is stated precisely in §1 and §8. In brief: every arithmetic claim the four records fully specify — the corrected K5 M01 (G29) adapter semantics, both F-1 discriminators, the D2 fixture change, the split-side asymmetry discriminator, and the v0.1 failure-mode description — was independently reproduced by the reviewer's own from-scratch re-implementation and brute-force enumeration, with zero mismatches. The construct-validity question the package itself raised (K5 split-side asymmetry) is answered here as a determination: the fixed-left adapter is defensible only as a documented heterogeneous instance of M01, not as a canonical one. The remaining requested items (fixture-level F-2 reproduction, whole-proposal recheck, validator challenge) were **not executable** because the v0.1.1 package itself was not delivered to the reviewer; they remain open and are conditions of the pass.

This verdict is a design-candidate review only. It is not adoption, not freeze, not construction authorization. Rev 11 A2 remains BLOCKED / NOT ASSESSABLE; C6 is not passed.

---

## 1. Object and evidence base; what the reviewer did and did not receive

Received, and reviewed in full:

1. `F1_F2_RESOLUTION_RECORD_v0.1.1.md` — corrected adapter spec, discriminator table, masking inventory table, required safeguard.
2. `CLAUDE_REVIEW_REQUEST_v0.1.1.md` — the six required F-1 checks, five required F-2 checks, whole-proposal scope, and the required distinction list.
3. `CONSTRUCTION_GUARDRAILS_v0.1.1.md` — proposed safeguard rules, special-case rules, stop conditions.
4. `GLM_MC-2.2.1_CURRENT_BRANCH_STATUS_2026-11-25.md` — prior read-only documentation-state memo.

**Not received:** the v0.1.1 package itself. The review bundle ZIP (declared SHA-256 `47981aab8763197f532e4fe26a45bbd257e67ea70ddf6d1a36011ba05b276d99`) was not uploaded to the reviewer's environment. Consequently the reviewer holds **no** package code, no validator, no `M01_PAIR_MASKING_INVENTORY_v0.1.1.csv`, no 50-fixture set, no negative controls, no 30-row allocation table, no compatibility matrix, no witness skeletons, no SHA256SUMS manifest, and no means to verify the declared bundle digest. Everything below that depends on those artifacts is marked *declared, not reproduced*.

Per the review request, the validator's outputs and the included cross-check were treated as material to challenge, not as evidence. The reviewer's verification is an independent re-implementation from the declared specification only (§3), executed in the reviewer's sandbox on synthetic inputs.

---

## 2. Read-only state verification (containment and branch state)

All checks read-only (GitHub API reads). No repository, branch, or file was written by the reviewer.

| Claim | Verification result |
|---|---|
| PR #14 closed, unmerged, still draft | **Confirmed.** state=closed, merged=false, draft=true; created 2026-11-25T12:37:36Z, closed 2026-11-25T12:55:11Z; head `review/new-allocation-proposal-v0.1-2026-11-25` @ `dcc5976516453a7863f957df57f5cade99acd51d`; 14 changed files, +4,643 additions, 15 commits |
| Retraction body | **Confirmed.** The PR body retracts the authorization claim, withdraws `PUBLIC_REVIEW_NOTICE.md` in full, characterizes publication as an assistant authorization error not evidence of owner consent, and states that closing and branch deletion do not guarantee removal of copies, caches, retained objects, or third-party snapshots |
| Review branch returns 404 | **Confirmed.** `review/new-allocation-proposal-v0.1-2026-11-25` is absent from the repository's 77-ref branch listing |
| master unchanged at `ccbd0bd` | **Confirmed.** master (protected) tip = `ccbd0bdefd2d02ec22f6e17f27e9d0074952605a` |
| MC-2.2.1 memo branch state | **Confirmed.** `gpt/lc518-150-analysis-review-2026-11-02` tip = `511bc2099ecff74b4f850b169ceef7f853c334a0`, matching the memo |

**Finding 10 (governance).** Containment is verified as claimed. However: confidentiality has **not** been restored. The PR record, its body, and its original public diff remain accessible at PR #14; the package contents were publicly exposed on a public repository for a measurable interval on 2026-11-25. Branch deletion does not purge retained Git objects, forks, or third-party caches. The exposure event must be recorded as a standing fact in the project chronology, not erased by the retraction.

**Finding 13 (chronology/version).** The remote also carries branch families `gpt/lc518-v021-generation-protocol-2026-11-21` and `gpt/b1-v06-intake-repair-2026-11-23`, i.e., parallel allocation/protocol iterations exist. Which iteration is the canonical review object remains an owner adjudication; this review covers v0.1.1 only. Dating in this record follows the operational session date (2026-11-25) pending the owner's formal chronology ruling previously requested.

---

## 3. F-1 independent verification

### 3.1 Method

The reviewer re-implemented, from the declared specification and from first principles, the combination-counting generating-function model (prod of 1/(1−x^c), unbounded repetition, order-irrelevant counting — the only model consistent with the declared baselines), the given-order split (left = first ⌈n/2⌉ denominations — the convention independently fixed by the records' own statements for both `[2,5,7]` and `[1,2,4]`), the Cauchy product, and four operator variants:

- `baseline` — unmodified split product;
- `M01_left` — build both halves with identity 1, then set `P_L[0]=0`, then convolve (the declared v0.1.1 adapter);
- `M01_right` — the swapped-side hypothetical;
- `post_both` — both seeds zeroed **after** construction;
- `v01_mode` — both half-DPs built with a zero identity **during** construction (the failure mode described in the resolution record).

The class-subtraction theorems were verified against brute-force multiset enumeration with half-usage classification, entirely independent of the DP: for amount n ≥ 1, `M01_left(n) = baseline(n) − (combinations using only right-half coins)`; `M01_right(n) = baseline(n) − (left-only)`; `post_both(n) = cross-half combinations`. Grid: all 2- and 3-element subsets of {1..5} (20 coin sets) × amounts 1–15 = 300 operator cells, plus 240 direct brute-force baseline comparisons, plus split-product-vs-full-baseline consistency at every cell. **Zero mismatches everywhere.**

### 3.2 Discriminator reproduction (review-request F-1 items 1–3)

| Input | baseline | M01_left (declared) | reviewer's M01_left | v0.1 claimed | reviewer's v01_mode |
|---|---:|---:|---:|---:|---:|
| `(2, [1,2])` | 2 | 1 | **1** | 0 | **0** |
| `(2000, [1,3,4])` | 167334 | 167333 | **167333** | 0 | **0** |

**Finding 1. CONFIRMED.** Both F-1 discriminators reproduce exactly under the reviewer's independent implementation, including the baselines. The corrected semantics — build normally, zero only `P_L[0]`, then convolve — is internally consistent and matches the declared adapter string.

### 3.3 The v0.1 failure mode, and a wording correction (F-1 item 4)

**Finding 2.** The v0.1 over-application is reproduced **only** by construction-time zero-identity (both half-DPs built with identity 0), which annihilates every coefficient of both halves and forces every answer to 0. The review request's phrasing — "check that zeroing both half-product seeds instead gives the v0.1 over-application" — is **incorrect as stated**: post-construction zeroing of both seeds is a *different operator* that leaves cross-half combinations intact. On `(2000, [1,3,4])` it returns **166666**, not 0. The resolution record's own description (zero *initialization* during construction) is the correct one. The record and request should be corrected so the failure mode is described precisely; the distinction matters because the two operators have different reach, and conflating them would corrupt future masking analysis.

### 3.4 D2 fixture check (F-1 item 5)

**Finding 3. CONFIRMED.** With split L=[2,5], R=[7]: at `(5, [2,5,7])` the right half cannot form 5 (right-only count 0), so `M01_left` returns 1 = baseline — the previous fixture **did not trigger** the corrected adapter. At `(7, [2,5,7])` the right-only derivation (single 7) is removable: baseline 2 → 1 — the replacement fixture **does trigger**. Both results reproduce numerically. The fixture remains synthetic and is not claimed to be a bank record; that boundary is correctly kept.

---

## 4. K5 split-side construct validity (F-1 item 6) — determination

### 4.1 Asymmetry confirmed and extended

**Finding 4.** The declared asymmetry discriminator reproduces: `(4, [1,2,4])`, L=[1,2], R=[4]: baseline 4; left-zero **3**; right-zero **1**. The reviewer extends it with three results the package did not include:

1. **Input-order sensitivity (new).** Same multiset {1,2,4}, same amount 6: given order `[1,2,4]` → left-zero returns **6**, i.e., *the mutation does not fire at all* (right-only count for 6 is 0); given order `[4,2,1]` → left-zero returns **5**. So whether G29's M01 triggers, and what it does when it does, depends on the given order of the denomination list. K1–K4 M01 is order-invariant (total annihilation under any order). This is a categorical difference in trigger semantics, not merely in magnitude.
2. **Amount-0 edge.** At amount 0 all fault modes return 0 (the empty·empty term is killed), so K5's adapter coincides with K1–K4 semantics only there; the class-subtraction identity `baseline − right-only` itself fails at amount 0 (it would give 1). Any shorthand for the K5 M01 semantics must be scoped to amount > 0.
3. **Scale of divergence.** On the 2000-case, left gives 167333 and right gives 166667 (difference 666); with reversed input order `[4,3,1]`, right gives 167167. Left and right are not interchangeable at any scale, and `(2,[1,2])` is *not* counter-evidence: left-only and right-only counts both equal 1 there, a coincidence.

### 4.2 Determination

**Finding 5 (the required determination).** The fixed-left adapter is arithmetically faithful to the declared adapter string, but it is **not a canonical instance of the K1–K4 M01 construct**. The shared abstraction is real but thin: both zero an identity coefficient of a counting structure. Behaviorally they diverge categorically — K1–K4 M01 annihilates all answers on all inputs (order-invariant); K5 left-zero removes exactly the subclass of combinations using no left-half coin (partial, side-dependent, input-order-dependent, and non-firing on inputs whose amount is not formable from the right half). Whether this is acceptable depends on the level at which the frozen M01 definition is written, which the reviewer could not check this session (the frozen mechanism definition text was not among the supplied records):

- **If M01 is defined at the code-operation level** ("the identity coefficient of the counting structure is set to zero"), retention of M01 on G29 is defensible **only as a documented heterogeneous instance**, subject to all of:
  - (a) an explicit heterogeneity annotation in the frozen mechanism taxonomy, stating that the K5 instance has reduced, input-dependent reach and is not interchangeable across sides;
  - (b) all diagnostic-reach claims for G29/M01 scoped accordingly ("fires iff the amount is formable from the right half alone; effect size = right-half-only count"), never stated uniformly with K1–K4;
  - (c) the order-sensitivity discriminator of Finding 4.1 added to the fixture set, and the amount-0 edge documented.
- **If M01 is defined behaviorally** (annihilating fault: zero ways for any amount), or if the taxonomy claims uniform trigger semantics across parents, then the left-zero adapter **changes the construct** and M01 must be removed from G29 before source construction. G29 would then carry M03 alone or a different partner, and the pair-coverage arithmetic (28 unordered pairs + 2 repeats, S-extra balance) must be re-derived — the current 28+2 structure is built around the eight-mechanism set as allocated and does not survive an M01 removal unchanged.

Either disposition is a design decision reserved to the owner. The reviewer's recommendation: the code-pattern reading with the three annotations in (a)–(c) is the cheaper and defensible route, *provided* the frozen definition genuinely is code-level; if that cannot be confirmed from the frozen text, removal is the fail-closed choice. What is **not** acceptable is carrying G29/M01 forward silently as if it were interchangeable with the K1–K4 instances.

---

## 5. F-2 review

### 5.1 What is provable for all inputs vs. what is only observed (F-2 item 4)

**Finding 6.** Structural theorem, with preconditions stated: *if* a formulation model's outputs are all anchored on a single identity/state, *and* M01's adapter zeroes exactly that identity, *and* the partner adapter neither writes nor rebuilds that identity, *then* SAB output = 0 = M01-alone output for **all** inputs (amount > 0; amount 0 covered by the explicit-zero-return handling pinned for G04/G07 in the guardrails). Under those preconditions, the seven K1–K4 rows' all-zero masking is a **theorem at formulation level**, not a probe observation. Checking the preconditions against the descriptions actually in the reviewer's possession this session: M02 (double-buffer read fault), M04 (first-denomination capture), M06 (prefix-stop on original order) plainly do not write the identity — their rows satisfy the theorem. The model definitions of M05, M07, M08 were **not** in the reviewer's possession this session (names only), so the G13, G08, and G07 rows rest on the probe evidence plus the general argument; the K4 binary-doubling adapter deserves an explicit precondition check at source level because a doubling adapter can carry its own seed structure (this is exactly guardrail stop-condition 4 territory).

Consequently, the correct epistemic split is:

- **For all inputs (formulation level):** the seven rows are answer-equivalent to M01 alone — provable, given the preconditions above per partner.
- **Only for the finite probe sets:** the specific counts (9/9/10/10/14/12/10/9 probes; per-row all-zero counts) and the G29 overlap counts (zero once, = SA on 5, = SB on 6, differs from both on 2, over 9 probes).
- **For no inputs:** any statement about the actual 30 parent sources, the frozen 64-row bank, or bank-level reach. Those remain untested; the record says so and the reviewer confirms the boundary is correctly drawn.

### 5.2 Fixture-level reproduction (F-2 items 1–3)

**Finding 7. NOT PERFORMED — declared, not reproduced.** The inventory CSV, the fixture union, and the five formulation-model sources were not provided to the reviewer. The probe counts, all-zero counts, and SA/SB equalities could therefore not be independently reproduced. The *distinction* between the seven rows and the corrected G29 row is nonetheless structurally sound on the reviewer's own derivation: the seven rows are provably all-zero (per §5.1 preconditions), whereas the corrected G29 row cannot be all-zero on any input where a cross-half or left-only combination exists — the corrected adapter has strictly larger reach than total annihilation except at inputs where nothing survives, and it demonstrably differs from both single mutants on inputs the reviewer constructed independently (e.g., amount 6, {1,2,4}: SAB-class result 2 vs left-only 4 vs right-only 0 vs baseline 6).

### 5.3 Retention of seven answer-masked rows (F-2 item 5)

**Finding 8.** Retention is scientifically acceptable **only** under all of: (a) the masking expectation for the seven rows is pre-registered in the frozen design *before* freeze — as expected answer-level masking, not discovered later; (b) the guardrail component-proof regime (standalone SA/SB diff, SAB diff, source-level assertion that fails on component removal) is treated as mandatory for exactly these rows, since answer-level evidence is provably worthless for demonstrating the partner component there; (c) four-way tuples (S0, SA, SB, SAB) with the six reporting fields are kept per diagnostic input; (d) no reach or "two-effect" claim is ever based on these rows' outputs. If the study's pair-level objective instead requires observable answer-level interaction per pair, these seven rows are structurally inert and should be reallocated before construction. The reviewer's recommendation: **retain with pre-registration** — it preserves the 28+2 coverage arithmetic and turns the rows into designed masking measurements, which suits a failure-*concentration* study; reallocation is the fallback if the owner's measurement objectives say otherwise. This decision belongs to the owner and must be made before freeze, not after.

---

## 6. Whole-proposal recheck status

**Finding 9. NOT EXECUTABLE this session.** The 30 parent rows, pair coverage, repeated pairs and reversed orientation, S-extra balance, parent-family mapping, compatibility flags, 16 raw-ID candidate cells, 48 witness skeletons, 50 positive fixtures, 8 negative controls, K4 binary-doubling M08, and SAB composition precedence were not provided and could not be rechecked. The reviewer's earlier v0.1 conditional pass carries forward *only* to the structural layer it actually examined, and the representation that v0.1.1 changed nothing else is itself unverified. The declared structure arithmetic was re-verified: C(8,2)=28; 28+2=30; 6×4+2×3=30; 30×5=150. The standalone 2,058-comparison cross-check script was not provided; the reviewer substituted an independent grid of 300 operator cells + 240 brute-force comparisons (zero mismatches) over the declared semantics, which validates the *semantics*, not the package's code.

---

## 7. Record-hygiene notes

**Finding 12.** The relay contains "the validator now passes 28 tests" and later "the 30-test validator passed"; the attached records state no count. Pin the final validator test count and the delta (presumably the corrected D2 fixture and its negative counterpart) in the package's validation report. Additionally: the review request's F-1 item 4 wording is wrong per Finding 2; the fixture census ("50 positive-trigger fixtures") should be re-pinned after the D2 replacement; and the declared bundle digest `47981aab…` is recorded as **declared, not verified** (Finding 11).

---

## 8. Consolidated findings

| # | Finding | Status |
|---|---|---|
| 1 | F-1 semantics and both discriminators reproduce independently | CONFIRMED |
| 2 | v0.1 failure mode = construction-time zero-identity; request wording "zeroing both seeds" incorrect (post-both gives 166666 ≠ 0 on the 2000-case) | CONFIRMED + wording correction required |
| 3 | D2 fixture: `(5,[2,5,7])` non-trigger, `(7,[2,5,7])` trigger | CONFIRMED |
| 4 | Split-side asymmetry confirmed; extended with input-order sensitivity (6 vs 5), amount-0 edge, 666-divergence at scale | CONFIRMED + new discriminators |
| 5 | K5 M01 construct validity: heterogeneous instance, not canonical; retain only under (a)–(c) annotations, else remove from G29 and re-derive pair arithmetic | DETERMINATION (conditional) |
| 6 | Seven-row masking provable for all inputs at formulation level under stated preconditions; M05/M07/M08 preconditions unverified this session | THEOREM (precondition-scoped) |
| 7 | Fixture-level F-2 reproduction (probe counts, G29 overlaps) | NOT REPRODUCED — materials not provided |
| 8 | Retention of seven masked rows acceptable only with pre-registration + component-proof + four-way tuples; owner decision before freeze | CONDITIONAL RECOMMENDATION |
| 9 | Whole-proposal recheck not executable; structure arithmetic re-verified | OPEN — bundle required |
| 10 | Containment verified (PR #14 closed/draft/unmerged; branch absent; master `ccbd0bd…`); confidentiality not restored | VERIFIED |
| 11 | v0.1.1 bundle not delivered; digest declared, not verified | OPEN — private-upload route |
| 12 | Test-count discrepancy (28 vs 30) and request wording corrections | RECORD HYGIENE |
| 13 | Parallel iteration families (v021, b1-v06) on remote; canonical-object adjudication and chronology ruling still owed by owner | OPEN — owner |
| 14 | MC-2.2.1 memo consistent with re-verified branch tip `511bc209…`; read-only confirmation stands | CONSISTENT |

## 9. Conditions attached to the CONDITIONAL PASS

- **C1.** Resolve Finding 5 before any adoption or freeze: either the frozen M01 definition is confirmed code-level and the three annotations (heterogeneity, scoped reach, order-sensitivity fixture) are added, or M01 is removed from G29 with pair arithmetic re-derived.
- **C2.** Deliver the full v0.1.1 bundle (ZIP + SHA256SUMS) via the agreed private-upload route; upon digest verification, complete Finding 7's fixture-level reproduction and Finding 9's whole-proposal recheck. This verdict does not cover package code, CSVs, fixtures, skeletons, or the 30-row table until then.
- **C3.** Owner decision recorded on Finding 8 (retain-with-pre-registration or reallocate) before freeze.

## 10. Required distinctions

| Dimension | Disposition of this review |
|---|---|
| Design-candidate validity | CONDITIONAL PASS as scoped above (F-1 arithmetic confirmed; construct validity conditional; F-2 and whole-proposal open pending bundle) |
| Rev 11 A2 admissibility | **BLOCKED / NOT ASSESSABLE** — unchanged. A2's input is the owner's frozen allocation; even full acceptance of v0.1.1 would not unblock A2, it would only make the proposal *eligible* for owner adoption as a new frozen input |
| C6 | Not passed |
| Source-level compatibility | Untested — no parent source exists or was examined |
| Owner adoption / freeze | Not granted by this review |
| Construction / execution authorization | Not granted; guardrails remain a proposed safeguard only |

## 11. Verification artifacts and boundaries

The reviewer's verification script is a sandbox-local artifact implementing the declared formulation semantics for arithmetic verification on synthetic inputs only. It is not a solver body, not a package component, not committed or pushed anywhere, and not authorized for release into the project tree. No repository, branch, or file was written; no diagnostics were run; no held-out data was accessed; no candidate was executed. All GitHub operations were read-only.
