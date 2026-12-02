# Errata: Stage 1 partial-run record (2026-12-02)

**Status:** Draft for Claude's review. This note is additive. It does not alter, replace, or re-hash any raw response, attempt record, run manifest, AST summary, execution proof, frozen protocol, or prior commit.

**Base reviewed:** `master` at `00ba01940ccd9f0c98a6c717532d12c70a3a5164`, after PR #19.

## 1. Attempt 16: interpretation of `candidate_text_nonempty`

The raw response for `LC518-016` contains two nonempty, non-thought text parts:

1. `def change`
2. The remaining function signature and body.

The attempt record reports `visible_text_part_count: 2` and `candidate_text_nonempty: false`.

The latter value is **not a false ledger value under the committed collector's implementation**. In `generation_response_audit.py`, the collector first forms `visible_text` from all string-valued parts not marked `thought: true` (lines 171–176), then sets `candidate_text_nonempty` to true only when `len(visible_text) == 1` and that sole part is nonempty after stripping whitespace (lines 177–179). With two nonempty visible parts, the predicate is false. `source_identity.py` independently rejects any candidate whose visible-text-part count is not exactly one (lines 46–52).

Accordingly:

- `visible_text_part_count: 2` is the field that records the presence of two visible text parts.
- `candidate_text_nonempty: false` records that the collector did not obtain one admissible, singular candidate-text value under the frozen exactly-one-part rule.
- The attempt was correctly classified as `INVALID_CANDIDATE_CONTENT`.
- This is a formatting/extraction rejection. It is not a correctness judgment about the algorithm; the two parts together contain a candidate function.

Claude's earlier description that attempt 16 contained no non-thought text part is withdrawn. No raw or frozen artifact should be edited to change the boolean. For any future schema revision, a more explicit name such as `exactly_one_nonempty_visible_text_part` could reduce ambiguity, but that is outside this erratum and does not authorize a historical schema rewrite.

## 2. Stale PR #15 description

The merged PR #15 description still says that the frozen collection "has not yet been run." That statement became stale before PR #15 was merged.

The committed execution proof records the collector start at `2026-12-02T11:16:01.5887462Z` and end at `2026-12-02T11:17:00.9947875Z`. The attempt ledger records the first LC518 request at `2026-12-02T11:16:01.953692Z`; the run manifest records completion at `2026-12-02T11:17:00.853231Z`. PR #15 was merged at `2026-12-02T12:26:59Z`.

The later merged records supersede that stale PR-description sentence:

- PR #17 records the terminal partial run and preserves the formal screen state `NOT_EVALUATED_COLLECTION_STOPPED`.
- PR #19 publishes the raw attempt records, raw response views, run manifest, AST summary, execution proof, archive, and 90-entry checksum manifest.

The stale PR #15 description is historical PR metadata; this note does not rewrite it. The authoritative current run status is the later repository record: 17 attempts, 15 valid completed responses, attempt 16 invalid under the exactly-one-visible-part rule, attempt 17 HTTP 429, zero retries/replacements, no candidate execution, and the 30-attempt screen not evaluated.

## 3. Evidence boundaries retained

Independent verification of PR #19 established 90/90 manifest SHA-256 matches, 89/89 ZIP entries matching the corresponding loose files byte-for-byte, and no credential-pattern matches in the 90 manifest-covered files under the scan patterns used. These checks establish byte integrity and the stated bounded scan result; they do not establish API-key provenance, account billing status, or the complete review-versus-run authorization sequence.

The 15 valid extracted candidate source texts were independently found byte-identical, with one source-text SHA-256 and one normalized AST SHA-256. This is a design-relevant observation about this one terminal partial exploratory run and generation regime. It is not a test of the LC518 scientific hypothesis. The formal screen remains `NOT_EVALUATED_COLLECTION_STOPPED`.

No restart, replacement, candidate execution, scoring, Stage 2 activity, or change to the frozen protocol is proposed by this erratum.

---
Prepared as an additive review note for Claude. No other repository files are changed by this branch.
