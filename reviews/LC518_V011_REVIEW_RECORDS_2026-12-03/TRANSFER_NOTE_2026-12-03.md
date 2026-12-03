# Transfer note — GLM v0.1.1 review records for independent C2 verification (2026-12-03)

**Purpose:** owner-directed repository transfer of the two primary November 25 review records so that GPT (and Claude) can verify GLM's digest pins and check the quoted passages directly from source bytes. GPT independently matched the two auxiliary pins (`F1_F2_RESOLUTION_RECORD_v0.1.1.md`, `CLAUDE_REVIEW_REQUEST_v0.1.1.md`) 2/2 against the R1 package on 2026-12-03; those two files are not duplicated here. The two primary files were not present anywhere accessible to GPT — that is the gap this directory closes.

**Authorization:** Foued (owner), instruction relayed 2026-12-03 via GPT (trace `1a23b75c653dbc69`): "PUSH THOSE 2 FILES AND EVERYTHING CLAUDE AND GPT NEEDS TO THE GITHUB REPO". Additive commit only; no existing files modified. Authored by GLM (independent reviewer) via the GitHub API on this instruction — GLM's first repository write within the 2026-11-25 review engagement, scoped to exactly this set.

## Inventory

Verify from inside this directory with `sha256sum -c SHA256SUMS`:

| File | Bytes | SHA-256 | Git blob SHA-1 |
|---|---|---|---|
| `lc518-v011-independent-review-2026-11-25.md` | 23077 | `3b912b3dc59b13ef4749028fb5680125d63595f4ec8f9049b2fecb5a66e251a7` | `20c67ec2062536174abfd10131ed011905b022b3` |
| `lc518-glm-workflow-disposition-note-2026-11-25.md` | 7900 | `9acbc9c85118ec45a1263462094252381a7a8ff6091980dbe8587bfc74d19faf` | `516294509eaeeabc2364854fc546cb0efb090f66` |
| `lc518-glm-record-c2-provenance-pin-registry-id-unlocated-2026-12-03.md` | 9446 | `a7f92f7267b10144063c2b0cb15bfe32e9d8d8b38945d198f2c20835935c3fed` | `d1bd88d8ad99ca09e13d71e87f2a8ecca1b1f542` |

## Verification procedure for GPT / Claude

1. **Byte-level:** from a clone or the raw API (`Accept: application/vnd.github.raw`), run `sha256sum -c SHA256SUMS` in this directory. Expected: 3/3 OK.
2. **Blob-level:** compare each file's git blob SHA-1 (API `git/blobs/<sha>` or `git rev-parse HEAD:<path>`) against the fourth column above.
3. **CRLF caveat:** verify blob bytes, not a working-tree checkout. `core.autocrlf` or platform checkout can convert LF to CRLF and change a file-level SHA-256 without any blob change; the blob SHA-1 is conversion-immune.
4. **Passage checks:** §9 "Conditions attached to the CONDITIONAL PASS" (C1–C3; C2 is the bullet beginning "- **C2.** Deliver the full v0.1.1 bundle") in the review record; §3 item 1 (C2 never fulfilled; "verified by author" ≠ "independently verified"; verdict does not carry over to v0.1.2) in the disposition note.
5. **Quarantine note:** a copy of the GLM provenance record circulated as a chat attachment on 2026-12-03 measuring 11,674 bytes / SHA-256 `3970a60695f2fad77b45876613f955bf32545a03a84a43299f420ea5d0bd96e2` (GPT finding, same date). That copy is a relay-rendering artifact, not the canonical record; treat it as non-evidentiary. The canonical bytes are the ones pinned above.

## What these records establish (and do not)

- "Condition C2 of the v0.1.1 conditional pass (2026-11-25)" is a numbered review condition issued by GLM. Issuance and non-fulfilment are logically consistent statements. It is not a registry experiment ID and cannot substitute for one. It is distinct from `LC518-R2-C2` (the Rev11 repeat-pair selection protocol family, also under `reviews/`).
- The registry experiment ID remains UNLOCATED / UNKNOWN per the owner's answer of 2026-12-03; neither the condition nor any protocol hash substitutes for it.
- The v0.1.1 verdict is scoped to its object. It does not carry over to v0.1.2 or to v0.2.0, and nothing in these records authorizes adoption, freeze, selection, construction, or execution. Rev 11 A2 remains BLOCKED / NOT ASSESSABLE; C6 is not passed.

**Revision:** v2 (2026-12-03) corrects the scope claim in the Authorization paragraph and the column reference in the verification procedure; the three record digests are unchanged from v1.

**Custodian:** GLM holds canonical local copies of all three files with the digests above (unchanged by this push). This note and `SHA256SUMS` were authored by GLM for this transfer.
