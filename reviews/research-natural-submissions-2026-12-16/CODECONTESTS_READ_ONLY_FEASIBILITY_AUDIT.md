# CodeContests Read-Only Feasibility Evidence Audit

- **Audit date:** 2026-12-16
- **Base snapshot:** `master` at `b63493efc5dd2e3ab1970724ca742b04480fb5da`
- **Purpose:** Audit existing evidence for a proposed study of diagnostic failure concentration and correctness among naturally occurring implementations across multiple problems.
- **Boundary:** Evidence audit only. This report does not choose the research target, specify an estimand or test, authorize data acquisition, or establish scientific feasibility.
- **Overall disposition:** **Raw candidate and test availability is established in the saved metadata census; the evidence required to measure concentration and independent correctness is not.** This is an evidence gap, not a negative scientific result.

## Status key

- **VERIFIED** — directly supported by an inspected source artifact, schema, or saved notebook output, with the scope stated.
- **REPORTED** — asserted by a saved census/validation output or prior record, but not independently reproduced from the underlying corpus in this audit.
- **UNKNOWN** — the inspected evidence does not establish the fact.

## Inspected evidence and identity

### Local repository artifacts

1. `codecontests_remote_census.ipynb` — exact workspace path: `C:\Users\Foued\PycharmProjects\failure-concentration-study\codecontests_remote_census.ipynb`. SHA-256 calculated during this audit: `ADA7A97C761C5DE43B9A12069A273D09738BFDA8DD37144F6B11688B8F085FC7`.
2. The notebook's appended `Independent validation record — 2026-12-16` (current cell 16; ID `5b7907e900acf42`). It preserves earlier results and validation claims; it is not an independent rerun of the census.
3. Repository context inspected: `README.md` §§47–117 and `.specify/assessments/lc518-study/research_eight_questions_addendum.md` §§5, 7 and “Evidence scope and confidence”. The addendum is a synthesis, not primary CodeContests evidence. A repository text search found no separate CodeContests data report beyond the notebook and this assessment synthesis.

### Notebook cell map

The current notebook has **16 cells**: 15 original cells followed by the validation appendix. The appendix's saved Test A transcript says `cell_count: 15`; this is stale for the current file and may reflect a pre-append snapshot. No notebook code was run for this audit.

| Current cell | ID | Relevant saved contents |
|---|---|---|
| 1 | `38416b39e249bfc4` | Scope: pinned Hugging Face dataset revision `802411c3010cb00d1b05bad57ca77365a3c699d6`; metadata-only intent. |
| 5 | `b07839c2b8963546` | Parquet manifest, shard sizes, and recorded LFS/Xet identities. These are manifest values in the saved output, not hashes recalculated in this audit. |
| 6 | `4655f2bb8f5f78f4` | Saved manifest totals: 41 Parquet files, 7,624,659,530 bytes. |
| 7–8 | `ffa3db977c4454d5`; `6ae08bce02b3a7c` | DuckDB `httpfs` schema-query error, followed by a successful saved 8-byte footer probe. |
| 10 | `a7923bbd6a08e1f0` | One train-shard footer schema; fields include both solution groups, three test groups, source/language metadata and Codeforces-specific metadata. |
| 11–12 | `79e1d4d4850b3502`; `16adb3d6e192dd3b` | All-shard footer/column metadata; cell 11 reports train 13,328, validation 117, test 165 rows. The `incorrect_solutions.solution` leaf is recorded as 4,925,227,409 compressed bytes; this metadata does not expose or deduplicate bodies. |
| 13 | `d4e7d7ee6691b619` | A 64-row projected metadata/test probe. It reads `incorrect_solutions.language`, not source strings, and test inputs/outputs. |
| 14 | `719546eb19674b95` | Original saved full metadata scan and aggregate output. It projects `source`, `difficulty`, `cf_rating`, `cf_tags`, `incorrect_solutions.language`, test input/output groups and `name`; it omits both `solutions.solution` and `incorrect_solutions.solution`, as well as `cf_contest_id` and `cf_index`. |
| 15 | `7a3e9a68909500ee` | Census summary and stated limitations. It explicitly says source-body deduplication and failure vectors were not computed. |
| 16 | `5b7907e900acf42` | Appended offline validation record, reconciliation, transfer caveat, static scope review and historical status snapshot. |

The saved output of cell 14 is lengthy and is truncated in the file viewer. Its important totals are also transcribed in cells 15–16. The figures below are therefore identified as saved census results, not a fresh scan or independent raw-data recalculation.

### Official upstream material

The notebook pins the conversion at Hugging Face revision `802411c3010cb00d1b05bad57ca77365a3c699d6`. Its source note points to the upstream CodeContests repository at commit `fa7a4f8139aab08362503f3344778eb86901709a`. I inspected these first-party files at that commit:

- [`contest_problem.proto`](https://raw.githubusercontent.com/google-deepmind/code_contests/fa7a4f8139aab08362503f3344778eb86901709a/contest_problem.proto)
- [`README.md`](https://raw.githubusercontent.com/google-deepmind/code_contests/fa7a4f8139aab08362503f3344778eb86901709a/README.md)
- [`execution/solve_example.cc`](https://raw.githubusercontent.com/google-deepmind/code_contests/fa7a4f8139aab08362503f3344778eb86901709a/execution/solve_example.cc), an example entry point referenced by the README's execution/evaluation instructions.

No corpus file was fetched, no corpus endpoint was queried, and no submission or candidate source was executed. Fetches were limited to first-party documentation/source.

## Findings by question

### A. Candidate population and provenance

| Requirement | Status | Evidence and limit |
|---|---|---|
| Count of problem records in the pinned converted snapshot | **VERIFIED (saved artifact)** | Cells 5–6 and 14–16 report 13,328 train + 117 validation + 165 test = 13,610 rows. The saved footer/scan row counts reconcile; this audit did not re-read the remote data. These are dataset rows, not verified globally unique logical problems. |
| Count of incorrect-solution entries | **REPORTED** | Cell 14's saved scan and cell 16's reconciliation report 8,715,949 language-list entries: train 8,653,752; validation 28,625; test 33,572. The scan counts entries in the `incorrect_solutions.language` leaf, not distinct code bodies, authors or independently identified submission events. |
| Rows with at least one such entry | **REPORTED** | The saved validation record reports 11,152 rows (train 10,871; validation 117; test 164). The count is row-level and does not resolve duplicate problem identities across sources. |
| Exact source-body deduplication | **UNKNOWN / NOT COMPUTED** | The scan never projected either source-code leaf. Cell 12 reports 4,925,227,409 compressed bytes for `incorrect_solutions.solution`, and cell 15 explicitly says deduplication was excluded. Exact-text hashes could identify byte-identical bodies if bodies were obtained; semantic equivalence is a different question. |
| Distinct submission or author identity | **UNKNOWN** | In `contest_problem.proto`, each `Solution` has only `language` and `solution`. No submission ID, author ID, timestamp, verdict provenance, or lineage field is defined. Source-body hashes cannot recover author or submission identity. |
| Problem/source/language/provenance identifiers | **VERIFIED** | The protobuf `name` comment defines it as a contest name and warns names may agree across sources. `source` is the problem's originating platform, not a solution author; `cf_contest_id`, `cf_index`, `cf_points`, `cf_rating` and `cf_tags` are Codeforces-specific metadata, not universal IDs. The notebook maps converted source codes as 1 CodeChef, 2 Codeforces, 3 HackerEarth, 5 AtCoder, 6 Aizu; the protobuf enum uses 1, 2, 3, 6 and 7 respectively (and CodeJam 4), so numeric IDs must not be joined across representations without a crosswalk. Language IDs are 0 unknown, 1 Python 2, 2 C++, 3 Python 3, 4 Java. The saved split labels are train/valid/test; test-group labels are public/private/generated, which denote provenance/access groups rather than semantic categories. |
| Candidate inclusion independent of correctness labels | **UNKNOWN** | The notebook's census selected/counts only the `incorrect_solutions` group, so that census population is explicitly label-conditioned. The schema also has a `solutions` group, but neither a complete unfiltered submission frame nor the original curation/selection procedure is documented in the inspected sources. The possibility of sampling the listed union does not establish label-independent inclusion in the underlying natural-submission population. |
| Submission-level natural provenance | **REPORTED / UNKNOWN at individual level** | The official README describes the dataset as containing correct and incorrect human solutions and names source datasets/platforms for problem material. It does not provide per-solution author, submission, or collection-procedure provenance. “Human solution” is the dataset description, not independently verifiable lineage for each entry. |

### B. Correctness and test independence

| Requirement | Status | Evidence and limit |
|---|---|---|
| Stored correctness classes exist | **VERIFIED** | The upstream schema defines repeated `solutions` as “Correct solutions” and `incorrect_solutions` as “Incorrect solutions”; the README calls them correct and incorrect human solutions. These are class memberships in the dataset, not per-test result records. |
| Historical origin/decision rule for each class | **UNKNOWN** | The inspected schema and README do not specify for each entry which judge, test set, platform verdict, or adjudication created its class membership. The available execution example demonstrates how a program can be evaluated; it does not establish the historical provenance of every stored classification. |
| Per-program, per-test pass/fail outcomes | **UNKNOWN / NOT PRESENT IN CENSUS** | The schema stores solution bodies and paired test inputs/outputs in separate fields. The notebook projected no code bodies and calculated no program-by-test outcome matrix. No saved output contains such a matrix. Producing one would require new execution, expressly outside this task. |
| Distinct diagnostic and held-out test groups | **VERIFIED as fields; UNKNOWN as independent outcomes** | The schema separates `public_tests`, `private_tests`, and `generated_tests`. Public/private/generated are provenance/access groups, not proof of independence from the original solution labels. The schema says generated tests modify public/private inputs and validate with known correct solutions. The inspected records do not state which exact cases determined each stored solution label. |
| Post hoc split guarantees independence from original label selection | **UNKNOWN** | Neither schema nor README provides the mapping from historical labels to tests used to assign them or a candidate-selection log. Splitting stored cases after the fact therefore cannot be claimed, from this evidence, to create independent correctness labels. A split of dataset train/validation/test is a problem-record split and is not itself a per-candidate diagnostic/outcome split. |
| Semantic correctness of a program | **UNKNOWN** | Passing a finite suite would establish suite-specific behavior only. The README warns that included correct and incorrect programs may not compile or execute as on their original platforms because compiler versions, flags, libraries and sandbox conditions differ; some fail compilation or cause sandbox violations. No proof or validated semantic oracle for every program is supplied by the census. |
| Generated-test construction/validation | **VERIFIED, bounded to documented method** | The protobuf says generated inputs are modified from public/private tests and validated using known correct solutions. This records a construction/consensus procedure, not independent proof of semantic correctness, and does not establish that all original public/private tests are valid. |

### C. Diagnostic measurement

| Requirement | Status | Evidence and limit |
|---|---|---|
| Per-program failure vectors `f_1,…,f_M` | **UNKNOWN / NOT PRODUCED** | Cells 13–16 contain input/output counts, sizes and candidate-language aggregates only. The notebook explicitly states no failure vectors, `k_fail` or `C_D` were produced. |
| Outcome-independent semantic categories across problems | **UNKNOWN / NOT PROVIDED** | `public/private/generated` classify test provenance; `cf_tags` classify problem topics. Neither is a test-level semantic category scheme. Although test inputs are present in the source format, no cross-problem ontology or per-input assignments are included in the census output. |
| Training-problem category difficulty estimates | **UNKNOWN / NOT ESTIMATED** | A train-only estimate is possible in principle if categories and training outcomes are independently defined and held-out information is excluded. No category-level candidate outcomes or training-derived estimates are saved here, so feasibility or values are not established. |
| Within-problem equal-total-failure / different-concentration variation | **UNKNOWN / NOT TESTED** | No `k_fail` or `C_D` values were calculated. Large counts of solution-list entries and tests do not imply this support exists. |
| Usable Python source population | **REPORTED as language-list counts only** | The saved scan reports Python 3 language ID 3 counts (train 1,754,051; validation 6,908; test 7,273) and Python 2 ID 1 counts (train 216,775; validation 269; test 166) among entries in `incorrect_solutions`. These are not verified unique or executable Python programs; some entries have unknown language IDs, and no body was inspected. |

## Feasibility disposition

The currently inspected evidence supports a **large labeled metadata pool**, not a ready natural-submission measurement population. It does not answer whether concentration predicts correctness, and absence of the required measurements is not evidence that the effect is absent.

### Unresolved evidence requirements

1. A problem identity/canonicalization rule across sources and converted formats; validate row duplication rather than relying on contest names.
2. A defined candidate frame and documented collection/inclusion process, including whether selection is independent of correctness labels.
3. Original provenance for each stored correctness classification and the tests/judgments that determined it.
4. Candidate source bodies for a bounded, predeclared cohort; exact-body deduplication and an honest limit on author/submission independence where IDs are unavailable.
5. Validity review of selected expected outputs/tests and a defined interpretation of outcome (suite success versus semantic correctness).
6. Evidence that diagnostic and outcome tests are independent not only as test records but also from prior candidate selection, label construction, tuning and repeated exposure.
7. An outcome-independent, transferable test-category definition and documented assignment coverage; no such ontology is present here.
8. Per-program/per-test outcomes, which require candidate execution and are not authorized by this audit. The task-provided controls remain open: memory enforcement **NOT VERIFIED**, output capture **BLOCKED**, and timeout/memory outcome policy **ADOPTED BUT UNIMPLEMENTED**.
9. Observed within-problem support for equal total failure burden with different `C_D`, plus source/candidate diversity appropriate to the target.
10. A settled target population/generalization claim and an independently reviewable scientific specification; this report does not draft that specification.

### Control-status discrepancy in the notebook appendix

The current task's control table distinguishes memory enforcement (**NOT VERIFIED**), output capture (**BLOCKED**), and timeout/memory policy (**ADOPTED BUT UNIMPLEMENTED**). Cell 16 of the notebook calls all three “OPEN,” which is ambiguous and conflicts with the supplied adoption status for the policy. This audit did not re-adjudicate those policy records; use the current task's explicit distinctions, and do not infer implementation or execution authorization.

## Activity and limitations

- Read-only inspection of the local notebook, its saved outputs/appendix, repository README and research addendum, plus the pinned first-party schema/README/example source.
- No notebook execution, corpus download/scan, range request, candidate-source retrieval, compilation, candidate execution, mutation, test-bank construction, model fitting or permutation.
- The saved offline validation appendix itself records incomplete historical transfer accounting: its `596,588,503` counter omits known range-body/footer and package/manifest traffic; total cumulative transfer remains **UNKNOWN**. No further remote data access is warranted or was performed.
- The notebook's appendix records a prior manual validation and static scope review. This audit did not repeat `nbformat.validate`, reproduce the scan, or inspect a local Parquet shard. The notebook's SHA-256 above identifies the inspected workspace artifact, not a checksum of the remote dataset.
- The original notebook's census output was produced from the pinned Hugging Face Parquet conversion. The official upstream schema/documentation were inspected at the pinned CodeContests Git commit; these are distinct artifacts and their source/language numeric enums must not be conflated.

## Evidence references

- Local notebook cells and outputs: `codecontests_remote_census.ipynb` cells 1, 5–16 (IDs in the cell map above).
- Local project context: `README.md` §§47–117; `.specify/assessments/lc518-study/research_eight_questions_addendum.md` §§5, 7 and evidence-scope notes (secondary synthesis only).
- Upstream schema at commit `fa7a4f8139aab08362503f3344778eb86901709a`: [`contest_problem.proto`](https://github.com/google-deepmind/code_contests/blob/fa7a4f8139aab08362503f3344778eb86901709a/contest_problem.proto).
- Upstream dataset and execution documentation at the same commit: [`README.md`](https://github.com/google-deepmind/code_contests/blob/fa7a4f8139aab08362503f3344778eb86901709a/README.md), [`execution/solve_example.cc`](https://github.com/google-deepmind/code_contests/blob/fa7a4f8139aab08362503f3344778eb86901709a/execution/solve_example.cc).
- Dataset conversion revision recorded by the notebook: [`deepmind/code_contests` revision `802411c3010cb00d1b05bad57ca77365a3c699d6`](https://huggingface.co/datasets/deepmind/code_contests/tree/802411c3010cb00d1b05bad57ca77365a3c699d6).