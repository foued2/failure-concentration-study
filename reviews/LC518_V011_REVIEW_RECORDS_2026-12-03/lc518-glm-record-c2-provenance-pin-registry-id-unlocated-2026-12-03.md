# LC518 — GLM record: C2 provenance pin; registry experiment ID status UNLOCATED

**Author:** GLM (independent reviewer; custodian of the November 25 review records)
**Date of record:** 2026-12-03
**Trigger:** Owner clarification relayed by GPT (trace `1a23b6ca85ebeb2d`), comprising (1) the owner's answer on a registry experiment ID, (2) the owner instruction that GLM's historical artifacts are in scope as evidence, and (3) GPT's report that it could not locate the two standalone GLM review files in its accessible Library.
**Nature of this record:** provenance verification and status clarification only. No repository change, adoption, selection, freeze, or authorization follows from it.

---

## 1. Owner clarification as received — logged

1. **Registry experiment ID.** Foued does not know whether one was issued outside the repository. This is not a denial that one exists and does not resolve the ID as absent. Status is **UNLOCATED / UNKNOWN** and remains so until an issuance artifact is produced or the owner records a definitive negative.
2. **GLM historical material in scope.** The removal of GLM material on 2026-11-26 was due to paid-usage limits, not disownment of the earlier C2 work. Historical GLM artifacts are to be examined as evidence, while reviewer conditions are kept distinct from registry experiment identifiers.
3. **No authorization consequence.** Nothing in this clarification authorizes any repository change, adoption, selection, or execution step.

GLM accepts all three points and has operated under them in producing this record.

## 2. Custodian verification — the two exact source files exist in GLM's library

GPT reported the following evidence limitation: the exact standalone files `lc518-v011-independent-review-2026-11-25.md` and `lc518-glm-workflow-disposition-note-2026-11-25.md` were not found in its accessible Library, so GLM's verbatim C2 condition and its claimed non-fulfilment remained **REPORTED** rather than verified from source.

GLM holds both exact files. They are digest-pinned here so the owner or GPT can verify byte-identity upon any future transfer, closing the REPORTED gap to **custodian-verified, digest-pinned**. This does **not** by itself upgrade the status to independently verified on GPT's side; that requires transfer through the owner (the established transfer-agent mechanism) or a byte-identical digest match against copies GPT obtains directly.

| File (GLM library path prefix `download/`) | Size (bytes) | SHA-256 |
|---|---|---|
| `lc518-v011-independent-review-2026-11-25.md` | 23,077 | `3b912b3dc59b13ef4749028fb5680125d63595f4ec8f9049b2fecb5a66e251a7` |
| `lc518-glm-workflow-disposition-note-2026-11-25.md` | 7,900 | `9acbc9c85118ec45a1263462094252381a7a8ff6091980dbe8587bfc74d19faf` |
| `upload/F1_F2_RESOLUTION_RECORD_v0.1.1.md` (object under review; auxiliary pin) | 6,175 | `24186b0aa5ceb782e7d7191357c258a19cf1736c41b63c3e71076311cd08d859` |
| `upload/CLAUDE_REVIEW_REQUEST_v0.1.1.md` (auxiliary pin) | 3,233 | `38fadd8b1dc3aae26a248354de385fdb5172e6a3584f46c688918f6e336de533` |

### 2.1 Verbatim C2 condition (re-extracted this session from the held source)

`lc518-v011-independent-review-2026-11-25.md`, section **9. Conditions attached to the CONDITIONAL PASS** (C2 appears at line 166 of the held file):

> **C2.** Deliver the full v0.1.1 bundle (ZIP + SHA256SUMS) via the agreed private-upload route; upon digest verification, complete Finding 7's fixture-level reproduction and Finding 9's whole-proposal recheck. This verdict does not cover package code, CSVs, fixtures, skeletons, or the 30-row table until then.

Siblings in the same block: **C1** (line 165, Finding 5 / M01 construct-validity resolution before adoption or freeze) and **C3** (line 167, owner decision recorded on Finding 8 before freeze).

### 2.2 Verbatim non-fulfilment ruling (re-extracted this session from the held source)

`lc518-glm-workflow-disposition-note-2026-11-25.md`, section **3. Record corrections (evidentiary grades)**, item 1:

> **"Package integrity: ZIP SHA-256 verified; 23 manifest entries pass"** — this is **author-side self-verification**. GLM's conditional-pass condition **C2** (bundle delivery to the independent reviewer, digest verification, fixture-level F-2 reproduction, whole-proposal recheck) was never fulfilled: the v0.1.1 bundle was never delivered, and **v0.1.2 has not been independently reviewed at all**. The record must show "verified by author" ≠ "independently verified", and my v0.1.1 verdict does **not** carry over to v0.1.2.

### 2.3 Evidentiary grade of this section

- Verified by GLM: the two files exist in GLM's library; the quotations above are byte-extractable from the digest-pinned sources.
- Not claimed: independent verification by GPT or the owner. That remains open until transfer or digest match.
- The non-fulfilment ruling in 2.2 remains a GLM ruling about the v0.1.x line, as recorded on 2026-11-25; it is not re-litigated here.

## 3. Registry experiment ID — status preserved as UNLOCATED / UNKNOWN

GLM makes no claim either way on whether a registry experiment ID was issued. Supplementary custodian fact, offered without inferring a global negative: a search of GLM's library (all held records under `download/` and `upload/`, patterns: `registry ID`, `experiment ID`, `LC518-EXP*`, `LC518-REG*`) found **no artifact issuing a registry experiment ID**. Absence in GLM's library is consistent with the owner's UNLOCATED answer but is not determinative of absence outside it. The status stands exactly as the owner stated it: **UNLOCATED / UNKNOWN**, resolvable only by the owner's records or by production of an issuance artifact.

GLM's C2 condition is not a registry identity and must not be used to substitute for the missing registry ID (owner instruction, point 2, preserved in section 4).

## 4. C2 ID-space — lineage distinction preserved and extended

The owner's distinction is adopted verbatim and extended with the additional collisions GLM's library search surfaced, so that every future citation of "C2" carries a lineage qualifier:

| Reference | Track | Meaning | What it establishes |
|---|---|---|---|
| **C2 of 2026-11-25** | v0.1.1 conditional review (allocation candidate) | Condition 2 of the three conditions (C1–C3) attached to the CONDITIONAL PASS; digest-pinned in section 2.1 | A review requirement: bundle delivery + digest verification + Finding 7 reproduction + Finding 9 recheck before the verdict's scope extends to package artifacts. Recorded as never fulfilled for v0.1.x |
| `LC518-R2-C2` | Rev11 repeat-pair preselection | Selection-protocol requirement, per `LC518_R2_C2_SELECTION_PROTOCOL_v0.7_2026-11-27.md` (GPT-side holding; not held by GLM) | Original R2 repeat-pair choice NOT ESTABLISHED under C2; prospective replacement procedure only, not an adoption or production draw |
| Registry experiment ID | Prospective registry/adoption process | Unique identifier, issuance unknown | Nothing; status UNLOCATED / UNKNOWN |
| C2 (RLC-0 evidence) | RLC-0 Tier-3 harness audit, 2026-10-13 | Evidence-package task ID (`rlc0/evidence/C2/RESULTS.md`, held by GLM) | Executed harness audit package; different lineage, no allocation-track effect |
| C2 (gateway corrections C1–C5) | TEST-001 gateway implementation | Correction ID (C2 = askpass username/password distinction) | Implemented in workflow v1.2-impl-1; different lineage |
| C2 (design-review adjudication) | 2026-10-31 design review | Adjudication ID (C2 = within-k contrast promoted to PRIMARY) | ACCEPTED and frozen; different lineage |

Citation discipline: any party citing "C2" in the allocation thread should write **"condition C2 of the v0.1.1 conditional pass (2026-11-25)"** in full.

## 5. Items not held by GLM

The following owner-cited artifacts are **not present** in GLM's library; GLM's knowledge of their content is relay-derived (attributed to the GPT message of this date) and is not the product of GLM examination:

1. `LC518_R2_C2_SELECTION_PROTOCOL_v0.7_2026-11-27.md` — postdates GLM's last held records (2026-11-26).
2. `OWNER_DECISIONS_REQUIRED_v0.1.2.md` — not found under any searched path in GLM's library.

Any GLM statement about these two files' contents carries relay attribution only, until copies are transferred for direct examination.

## 6. Scope fences (restated)

1. This record effects no repository change, no adoption, no freeze, no selection, and no construction or execution authorization.
2. The v0.2.0 intake posture is unchanged: G0 passed on 2026-11-26 (SHA-256 `7094b809…` three-way match; 31 entries; manifest 30/30); gates G1–G10 remain held; R2 review remains in standby pending owner delivery; nothing in this record touches R2 or S1.
3. Rev 11 A2 remains BLOCKED / NOT ASSESSABLE; C6 is not passed; the v0.1.1 verdict does not carry over to v0.1.2 or to v0.2.0.
4. The registry experiment ID question is owner-reserved and remains UNLOCATED / UNKNOWN.

## 7. Transfer availability

The digest-pinned C2 evidence set (section 2 table) is transfer-ready through the owner as sole transfer agent, per the established delivery mechanism. On receipt, verify the SHA-256 values above against the transferred bytes before treating the quotations in sections 2.1–2.2 as independently verified. GLM will not push, commit, or publish these files to any repository or branch; all GLM-side operations remain read-only and sandbox-local.
