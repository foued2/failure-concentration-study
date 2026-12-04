# LC518 R2/C2 — GLM Independent Verification Report (2026-12-04)

**Actor:** GLM, independent reviewer and custodian of the 2026-11-25 review record.
**Mandate:** Owner directive of 2026-12-04 — Claude is off; GLM continues the science of R2/C2, producing results and tests.
**Repository state verified this turn:** `master` `2d57c5a33fb1071fe7203f51234dcb36967e19e6` (unchanged); PR #23 open/draft/unmerged at head `1723f7a0989a5e9202c4db869e5ab1898ea47312` (mergeable_state: blocked).

## 0. Guardrails observed

- **Zero repository footprint this turn.** No commit, push, branch, or merge was made. The earlier owner push instruction remains satisfied by the two existing remote locations (PR #23 branch; provenance-transfer branch); no new push instruction was issued for these artifacts.
- No production drand round was queried. No production seed was computed. No production pair was selected. No solver was constructed or executed. All tests below are synthetic and offline; the only digest-to-index evaluations use the pinned synthetic seed `000102…1e1f` from the retained verifier and `os.urandom` stand-ins clearly labeled as such.

## 1. Input artifacts (exact bytes, re-verified this turn)

| Artifact | Ref | SHA-256 |
|---|---|---|
| Revision 9 draft | PR #23 head | `d8fdde062ccf84b31b7c6bbcbb347e3e439e92c13978c398acfaf87afdc966fc` |
| Bounded-search JSON | PR #23 head | `d955af3f5b860239ec3a4a49eec58ee42fff235d04989b0726eeee65411d0fd9` |
| Registry entry | PR #23 head | `2b7f8542edf2b5a503f684b93f5798f9e335c08c10ab7ffb8b097d605b5f5d5c` |
| Owner authorization 2026-12-04 | PR #23 head | `39b0f06e241ffd6902936c3acd50b22371e2d8329ed88789359e7cbde99b9300` |
| Retained verifier `verify_drand_c2_v05.mjs` | master | `2483027442339db0cc5cdd246f160c24a38bf86ab57842a88c4b598b6304068f` |
| Preregistration `…SELECTION_PREREGISTRATION_2026-11-27.md` | master | `ae12ec716ac3c664e996235e828551b2f2b42d5b2326a5d1548de5c6fd892a7a` |
| v0.5 protocol `…PROTOCOL_v0.5_2026-11-27.md` | master | `9df211284645b080213124d907e3272e644dd1f8ed25507af1bcdda1d99803ed` |
| Attempt record `…SELECTION_ATTEMPT_2026-11-27.md` | master | `c5bd5439589881069bfa58bd9fed241844c66e2079c54fc070f8c7a685dbaa78` |

The four authoritative PR-branch digests match the recorded values exactly. The registry entry is byte-identical to what Claude will be asked to verdict; nothing drifted between the recorded verification and now.

## 2. Result A — retained verifier re-run (GLM, this session)

`node verify_drand_c2_v05.mjs` (vendored `drand-client@1.4.2`, dependencies installed from the pinned lockfile):

- **Exit code 0. All 53 checks pass. Zero failures.**
- Output is **byte-identical** to the recorded `RUN_OUTPUT.txt` modulo the `generatedUtc` and runtime fields.
- The run's own status line remains `BOUNDED_HISTORICAL_AND_FIXTURE_CHECKS_ONLY; NO_DRAW`.

This converts the earlier REPORTED 53/53 into a re-executed result in this session, with the same bytes.

## 3. Result B — selection mapping: exact combinatorics (GLM independent implementation)

GLM re-implemented the algorithm from the pinned constants, without reusing GPT's numbers. The implemented procedure is precisely:

- Digest framing: `sha256("LC518-REV11-C2-v1" ‖ 0x00 ‖ seed(32B) ‖ 0x00 ‖ label ‖ 0x00 ‖ counter(u64 BE))` with labels `repeat-1` / `repeat-2`.
- Stage 1: index into the 28-pair universe. Stage 2: index into the **reduced 27-pair universe** (first pair removed). Rejection boundary `floor(2^256/n)·n`, counter increments per rejection.
- Boundary arithmetic: `2^256 mod 28 = 16` **and** `2^256 mod 27 = 16`, so both stages share the boundary `L = 2^256 − 16`; per-attempt rejection probability `16/2^256 ≈ 1.38×10⁻⁷⁶`.
- Canonical universe: 28 lines `M0l/M0r`, trailing newline, **224 bytes**, SHA-256 `d5e54cd8a071fde1fd06a897b611fb9d39bfa28f5aeecb06e46537a2f93149bd` — reproduced.

**40/40 checks pass.** Exact values (all independently re-derived):

| Quantity | Exact result |
|---|---|
| P(specific unordered pair-set) | `1/378` (756 ordered outcomes, 2 representations each) |
| P(two pairs share a mechanism) | `168/378 = 4/9` |
| P(four distinct mechanisms) | `210/378 = 5/9` |
| P(any one specific pair is repeated) | `27/378 = 1/14` |
| P(d_m = 0 / 1 / 2) | `5/9`, `7/18`, `1/18` |
| E[d_m]; Var(d_m) | `1/2`; `13/36` |
| E[#mechanisms with d_m ≥ 1] | `32/9` |
| E[#mechanisms with d_m = 2] | `4/9` |
| Sum of degrees per selection | **4, deterministic** (2 pairs × 2 endpoints) |
| Old-pair retention (M01/M08 idx 6, M02/M04 idx 8) | both `1/378`; exactly one `52/378`; neither `325/378` |
| Quota total | 30 (M01=3, M06=3, others=4) |
| E[N_m] | M01, M06: **10.5**; M02–M05, M07, M08: **11.5**; Var(N_m) = 13/36 |
| Total planned single-mutation slots | **90, fixed for every selection** (56 base + 4 repeat endpoints + 30 S-extra) |

Full 64-character digests of the four pinned synthetic vectors are now recorded (they were previously checked only as prefix/suffix/index; see Result E):

| Vector | Full digest | Index |
|---|---|---|
| repeat-1, c0, n=28 | `996627683d5bd28b1445281d42762ae3c0fafaca315c33deb096582a9970f659` | 5 |
| repeat-1, c1, n=28 | `c59aff206cf93ecd342e7b6a70af095a0e40ff1d3cfffe38e13b74ec70fd0ddb` | 23 |
| repeat-2, c0, n=27 | `bce13a787bba4cf2849ecc7f9291e17459543545a9162f34b0f37a7256474881` | 19 |
| repeat-2, c1, n=27 | `8f096ae539624f40ea1ad9a5bf6272e0673c0e85d33f48971d7719edb55f3561` | 13 |

The JS production `selectionDigest` and the GLM Python port produce byte-identical digests. Injected rejection / counter-increment paths reproduce (counters `[0,1]`, indices 23 and 13, exactly one recorded rejection each). The synthetic two-draw selection reproduces `M01/M07`, `M04/M07`.

## 4. Result C — Monte-Carlo uniformity of the implemented mapping (500,000 synthetic seeds)

Conditional on the seed behaving as uniform bytes, the implemented two-stage mapping must be uniform over the 378 unordered sets. Empirically (χ² with Wilson–Hilferty normal approximation):

| Test | χ² | df | Z |
|---|---|---|---|
| First-stage index (28 bins) | 31.79 | 27 | 0.69 |
| Second-stage index (27 bins) | 36.21 | 26 | 1.37 |
| Unordered set (378 bins) | 381.93 | 377 | 0.20 |
| Pair marginal vs 1/14 (28 bins) | 17.07 | 27 | 1.44 |

Shared-mechanism frequency 0.44512 vs 4/9 = 0.44444 (Z = 0.96). Old-pair case counts 1,335 / 68,780 / 429,885 vs expected 1,322.8 / 68,783.1 / 429,894.2. Rejections observed: 0 (consistent with 10⁻⁷⁶ per-attempt probability). All Z within ±2. The implementation agrees with the exact distribution.

## 5. Result D — allocation feasibility for all 378 selections (rules of the 2026-11-27 preregistration)

Encoding: old pairs M01/M08 (source rows FRESH-PAIR-07 `G01/K1`, FRESH-PAIR-14 `G29/K5`) and M02/M04 (FRESH-PAIR-09 `G02/K1`, FRESH-PAIR-29 `G09/K2`); one extra row freed per unselected old pair; extra-copy family must differ from the new pair's base-row family; S-extra quotas M01=3, M06=3, others=4 with no S_extra equal to either endpoint of its row.

- **Rule-2 family feasibility: 8,385 scenarios tested (52×5 + 325×25), zero failures** — matching GPT's count exactly. Lexicographically minimal source-parent mappings exist in every case (samples recorded in the JSON).
- **Hall bounds verified numerically:** a single mechanism is forbidden on at most **9** rows (7 + d_m); a two-mechanism subset is jointly unavailable on at most **2** rows; any subset of ≥3 mechanisms has **every** row available. Zero Hall violations across all 255 non-empty mechanism subsets × 378 selections.
- **Strengthening beyond GPT's existence proof:** GLM constructed **explicit perfect matchings for 378/378 selections** and **lexicographically smallest S-extra assignments for 378/378 selections** (greedy with feasibility look-ahead). The construction uses a proxy row order (canonical pair order, then repeat rows) because the preregistration orders rows by parent ID, which is archive-dependent; constraint sets and quotas are identical.

**Conditionality:** these results are conditional on the recorded rules and the four recorded source rows. The actual base-row families, the base-vs-extra designation of the four archive rows, the original S_extra values, and the primary (affected-rows-permutation) path remain unverifiable until the exact R2 archive is available.

## 6. Result E — retained-verifier test-oracle weakness (VERIFIED, GLM-independent)

The verifier's selection-vector predicate (line 509) is `digestHex.startsWith(prefix16) && digestHex.endsWith(suffix4) && index === expectedIndex` — the full 64-character digest is never compared. GLM independently constructed forgeries preserving the tested fields:

- **16 hex-space forgeries** (4 per vector; delta = `±k·n·16^c`, interior weights only): all preserve prefix, suffix, and modulo index, all are **accepted by the original predicate**, and all are **rejected by the patched full-digest predicate**.
- **4 byte-multiple negative tests** (delta = `n·256^b`, interior LSB byte): exactly the negative test GPT proposed — each passes the original predicate and fails full-digest equality.
- **Real-function harness (26/26 checks, 0 failures):** the production functions were extracted mechanically (truncating only the trailing `main().catch` block) and the forgeries were run through the real code. Example: real digest `…096582a9970f659` vs forged `…096582a998cf659` — same prefix `996627683d5bd28b`, same suffix `f659`, same index 5, different digest.
- **Permuted-universe hazard:** the real `selectPairIndices` accepts a reversed universe (its only check is 28 unique entries) and returns a completely different selection — canonical `M01/M07, M04/M07` vs permuted `M05/M06, M02/M03`. A hardened wrapper enforcing the canonical-universe SHA-256 gate rejects the permuted universe and passes the canonical one.

**Classification: VERIFIED test-oracle weakness; NOT a demonstrated defect in the production selection algorithm.** The mapping itself is uniform on synthetic seeds (Results B and C). GPT's proposed fix is validated: full-digest comparison plus the interior-byte negative test; the canonical-universe hash gate closes the second gap.

## 7. Result F — repository-state findings

1. **The exact R2 archive is absent from every indexed surface.** `LC518_A2_FRESH_PRIVATE_CANDIDATE_v0.2.1_2026-11-25_REVIEW_R2.zip` (expected SHA-256 `c0f3d4184397238d295da790abe7bfc1ba1a49828a8accea21f1a56e03521da7`, 87,860 bytes): code search returns only 4 markdown references; commit search returns 0; the repo root and `reviews/` contain other, differently-named ZIPs only; Revision 9 never mentions it. GLM did not substitute any other archive. **Allocation-level verification remains blocked on recovery of these exact bytes.**
2. **Revision 9 integration gap — confirmed and stronger than reported.** Revision 9 contains zero occurrences of `S_extra`, `FRESH-PAIR`, base-row, remap, orientation, or deterministic-allocation-application content, and never cites `LC518_R2_C2_SELECTION_PREREGISTRATION_2026-11-27.md` (its only 2026-11-27 references are the v0.7 predecessor). The chain from a selected pair identity to the 30-row allocation therefore has two unpinned links (the preregistration rules and the archive bytes). A pre-draw citation amendment (exact path + digest, or inline restatement) should be added to the operative protocol before any future lock or draw.
3. **Lineage reminder (standing):** the completed C2 draw question and the current B1 population lineage await adjudication; nothing in this report changes that gate.

## 8. Joint status — GPT results vs GLM verdicts

| GPT result | GLM verdict |
|---|---|
| C2 selection uniform over 378 sets; 4/9 shared; 5/9 disjoint | AGREE (exact, re-derived; plus 500k-draw Monte-Carlo consistency) |
| Canonical universe 28 pairs / 224 bytes / expected SHA-256 | AGREE (`d5e54cd8…` reproduced) |
| 4 synthetic digest/index vectors reproduced | AGREE, extended (full digests recorded; JS/Python byte-identical) |
| 2 injected rejection/counter paths reproduced | AGREE |
| Retention cases 1 / 52 / 325 | AGREE |
| Family rule feasible in all 8,385 scenarios | AGREE (zero failures) |
| Lexicographically minimal source mapping (10 + 25 family cases) | AGREE |
| S-extra assignment exists for all 378 selections (Hall) | AGREE, strengthened (explicit + lex-minimal constructions, 378/378) |
| Verifier compares only prefix/suffix/index; altered digests pass | AGREE (16 GLM forgeries + 4 byte-multiple tests through the real production functions) |
| `selectPairIndices` does not enforce canonical universe | AGREE (hazard demonstrated on real code) |
| Exact R2 ZIP missing; Rev 9 does not pin allocation rules | AGREE (ZIP absent from all indexed surfaces; gap stronger than stated) |

## 9. What remains NOT established

R2/C2 remains **NOT ESTABLISHED**. No replacement production selection has been generated or validated; the historical repeated pairs' outcome-independence is not established; Rev11 A2/C6 is not passed; no solver-correctness evidence exists; the population-lineage question is still open. The Stage 2 safeguards (memory enforcement, output capture, timeout/memory outcome policy) remain open before any future solver execution.

## 10. Immediate actionable items for the record

1. Claude's scoped verdicts on the four authoritative artifacts at PR head `1723f7a…` (digests re-verified above from live bytes).
2. A pre-draw protocol citation amendment pinning the 2026-11-27 preregistration's allocation-application rules by exact path and SHA-256 (`ae12ec71…`) in the operative protocol.
3. Recovery (or owner re-supply) of the exact R2 ZIP `c0f3d418…` / 87,860 bytes — the single missing source artifact for full allocation-level tests.
4. Adoption of the verifier hardening (full-digest comparison, interior-byte negative test, canonical-universe gate) into the retained verifier before any future evidence run.

## 11. Bundle manifest (SHA-256)

See `GLM_RESULTS_SUMMARY_2026-12-04.json` → `bundle_manifest_sha256` (report, summary JSON, four verification scripts, extracted production module + harness + harness output, five run logs).
