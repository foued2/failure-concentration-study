# CodeContests Label and Test Provenance Audit

- **Audit date:** 2026-12-16
- **Base:** `master` at `b63493efc5dd2e3ab1970724ca742b04480fb5da`
- **Purpose:** Assess whether CodeContests’ stored solution groups and test records support a within-problem prediction study with diagnostic failures and genuinely separate held-out failures.
- **Scope:** Read-only documentary review of PR #42, pinned CodeContests/Hugging Face materials, cited source-dataset documentation, platform documentation, and published papers. No corpus was downloaded or scanned.
- **Verdict:** **POSSIBLE BUT REQUIRES NEW INDEPENDENT EVIDENCE.** The current archive does not establish an outcome-independent natural-submission frame or an independent diagnostic/held-out split. A prospective, frozen finite cohort could in principle be evaluated against new, independently developed and validated outcomes, but that would not retroactively establish the archive’s historical selection process or support claims about all natural submissions.

## Status key and evidentiary boundary

- **VERIFIED** means the claim is directly stated by an inspected, identified source; it does not mean the underlying corpus was independently reprocessed.
- **REPORTED** means a prior report or saved artifact asserts the finding and its evidence was not independently reproduced in this task.
- **UNKNOWN** means the inspected artifacts do not settle the point. It is not a negative scientific result.

The audit treats the schema as evidence of what the released record can encode, not as evidence of every historical operation that produced it. The distinction between a platform verdict, a stored group label, a result on a finite test partition, and semantic correctness is maintained throughout.

## Direct answer

The existing CodeContests file is a retrospective, curated archive in which solutions are already segregated into `solutions` and `incorrect_solutions`. Its train/validation/test split is a **problem-level split**, not a random split of each problem’s submissions into diagnostic and outcome cohorts. The published dataset description does not specify a candidate-level inclusion rule, per-solution label provenance, or which exact tests/judgments produced each group membership.

The stored test fields do not repair that gap:

- `public_tests` are examples visible before submission, so they cannot serve as held-out correctness evidence for historical contestants.
- `private_tests` are hidden from contestants, but the inspected material does not map them to each stored label or establish that they were unused in candidate selection. If a stored label came from the originating judge, overlap with its judging evidence is possible and unresolved.
- `generated_tests` are explicitly mutations of public/private inputs, checked against known-correct solutions. Their test ancestry is therefore not independent by field name alone; the schema contains no parent-test ID, generator seed, or candidate-level exposure record.

Consequently, a post hoc partition of these three fields cannot be called a genuinely independent outcome partition on current evidence. A bounded finite-archive prediction exercise could be reconsidered only after a roster is frozen without filtering on the new outcome, independent test cases and expected outputs are developed and validated after that freeze, and the target is limited to that frozen archive unless the source-selection process is separately recovered. It would measure performance on those new finite tests—not semantic correctness or population-level correctness rates by default.

## Source-by-source evidence

| Source and exact identity | What it establishes | What it does not establish |
|---|---|---|
| [PR #42 report](https://github.com/foued2/failure-concentration-study/blob/review/codecontests-read-only-feasibility-2026-12-16/reviews/research-natural-submissions-2026-12-16/CODECONTESTS_READ_ONLY_FEASIBILITY_AUDIT.md), report blob `366c45266fbbc2ede0e545fd6f13b7059b0d4a03` | **VERIFIED:** The report records that the metadata notebook did not project solution source bodies, compute per-program outcomes, or preserve source-submission IDs. It identifies the unresolved label/test provenance questions. | It is a secondary audit, not the underlying raw collection log. Notebook counts and saved outputs are **REPORTED** here, not independently rerun. |
| CodeContests [`contest_problem.proto`](https://github.com/google-deepmind/code_contests/blob/fa7a4f8139aab08362503f3344778eb86901709a/contest_problem.proto), commit `fa7a4f8139aab08362503f3344778eb86901709a` | **VERIFIED:** `ContestProblem.Solution` stores `language` and `solution`; repeated `solutions` are commented “Correct solutions,” and repeated `incorrect_solutions` are “Incorrect solutions.” Each `Test` stores only `input` and `output`. `ContestProblem` has public/private/generated test arrays. Generated tests are documented as modifications of public/private inputs validated using known-correct solutions. `source` is the problem’s originating platform. | There is no solution-level submission ID, author/user ID, timestamp, verdict, verdict source, test ID, test-parent ID, or generator seed in this message. The field names do not specify which platform/test procedure assigned each class. |
| CodeContests [`README.md`](https://github.com/google-deepmind/code_contests/blob/fa7a4f8139aab08362503f3344778eb86901709a/README.md), same commit | **VERIFIED:** It says training combines newly scraped Codeforces data with Description2Code and CodeNet; validation/test consist of newly scraped Codeforces problems. It describes correct and incorrect human submissions and the available execution/evaluation code. It warns that solutions may not compile or run identically to their original contest setting. | It does not publish an exhaustive per-solution inclusion/sampling rule or a mapping from a solution to a platform submission/verdict and exact judging cases. The problem-level temporal split does not provide a submission-level outcome holdout. |
| AlphaCode paper, [arXiv:2203.07814](https://arxiv.org/abs/2203.07814v2), v2; §3.2, §3.2.1, Appendix A.2 | **VERIFIED:** The authors describe the mixed training sources, newly scraped Codeforces validation/test problems, and correct/incorrect human submissions. Section 3.2.1 describes mutating existing inputs and keeping generated cases where 30 correct solutions agree. Appendix A.2 describes the authors’ own program judging as execution against tests and comparison with expected outputs. | It does not identify, for every archived solution, whether the group label is a platform verdict, a CodeContests re-execution, a source-dataset label, or a manually assigned class; nor does it provide the exact test-case lineage for each label. The paper’s own generated tests are not independent merely because they are a separate protobuf field. |
| Hugging Face [CodeContests dataset card](https://huggingface.co/datasets/deepmind/code_contests/blob/802411c3010cb00d1b05bad57ca77365a3c699d6/README.md), revision `802411c3010cb00d1b05bad57ca77365a3c699d6` | **VERIFIED:** The card repeats the source mix and says solutions are scraped alongside problem descriptions; it describes generated tests as modified public/private inputs checked with known-correct solutions. | “Scraped alongside” and “same as the source data creators” do not describe the per-solution label rule, completeness, sampling, or the tests underlying each label. The conversion revision does not add provenance absent from the source schema. |
| CodeContests issue [#33, maintainer comment](https://github.com/google-deepmind/code_contests/issues/33#issuecomment-1669775459), comment `1669775459` | **VERIFIED:** A repository maintainer says the generation code would not be released and describes the general method: mutate parts of existing inputs, run known-good solutions, and retain consensus outputs; invalid-input filtering is a challenge. | This is a high-level description, not a test-by-test derivation manifest. It supplies no source-case IDs, mutation seeds, exact generator configuration, or mapping to candidate-label outcomes. |
| IBM Project CodeNet [paper](https://arxiv.org/abs/2105.12655v2), v2, §5.1 and dataset statistics; [README](https://github.com/IBM/Project_CodeNet/blob/49cb69298cc982131d74b210a559268df20b8b67/README.md), commit `49cb69298cc982131d74b210a559268df20b8b67` | **VERIFIED for CodeNet itself:** The paper says its Aizu/AtCoder submissions were collected from online judging systems; it retained public, non-empty submissions without metadata errors and reports Accepted, Wrong Answer, and other rejected statuses. The README documents anonymized submission/problem/user IDs, date, language, status and resource fields. This is evidence that CodeNet’s source records can have judge-derived outcomes and a submission frame with metadata. | **UNKNOWN for CodeContests entries:** the flattened CodeContests solution records contain none of those IDs/status fields and no source-per-solution key. A CodeContests `source` value identifies the problem platform, not the provenance of each solution body. We cannot map its CodeNet-derived entries, inclusion decisions, or verdict cases back to CodeNet records from the inspected schema. |
| Description2Code [README](https://github.com/ethancaballero/description2code/blob/823dd55dc003aa0459d1321390aed928327b2574/README.md), commit `823dd55dc003aa0459d1321390aed928327b2574`; historical collection thread [PR #5](https://github.com/openai/requests-for-research/pull/5) | **VERIFIED:** Its README describes roughly 7,764 challenges scraped from CodeChef, Codeforces and HackerEarth in 2016, with multiple solutions and tests; it points to scraper code and the historical thread. | The README/thread material inspected does not specify correctness-group assignment, the set of submissions eligible for scraping, or per-solution verdict/test provenance. The scraper folder was not fully retrievable in this audit (GitHub content/API access returned errors/rate limiting), so no conclusion about uninspected scraper code is claimed. |
| Codeforces [API submission object documentation](https://codeforces.com/apiHelp/objects), live documentation checked 2026-12-16 | **VERIFIED:** The platform API’s `Submission` object can expose submission ID, contest/problem, author, creation time, language, verdict and passed-test count. This shows relevant provenance can exist at the platform source. | The CodeContests schema does not preserve those per-solution fields. API availability alone does not prove which API or verdict data the AlphaCode collection process used, or recover the missing mapping. |
| Wang et al., [CodeContests+: High-Quality Test Case Generation](https://aclanthology.org/2025.findings-emnlp.299/), Findings of EMNLP 2025 | **VERIFIED as a published report:** The authors evaluate test quality using labeled submissions and report substantial weaknesses in the original CodeContests tests, including many problems with very low correct-submission acceptance under their analysis. | This is not a per-case provenance map or an independent semantic oracle. Their estimates should be attributed to their evaluation method; they do not prove every original test is invalid or resolve the original label/test overlap. |

## A. Original correctness-label provenance

### What the artifacts establish

1. **The archive is pre-labeled.** The protobuf defines two solution collections by correctness class. This is **VERIFIED** as a property of the released schema.
2. **Some source systems record judge results.** CodeNet’s own paper and metadata describe judge statuses for collected public submissions. Codeforces’ API documents a submission verdict and identifiers. This is **VERIFIED** for those source systems, not for each flattened CodeContests solution.
3. **The CodeContests paper reports a mixture of sources.** It does not give a per-record provenance join from a stored solution body to a source submission ID or a complete class-assignment recipe. The exact individual label provenance is therefore **UNKNOWN**.
4. **Description2Code’s documented collection is not a candidate-frame protocol.** Its README establishes scraping and source platforms, not the inclusion probability or label assignment of each solution. Those facts are **UNKNOWN** from the inspected public documentation.

### Candidate frame conclusion

The union of the two arrays is a valid description of the **finite list of solution bodies retained in this released dataset**, if one selects the entire union without further class-based filtering. It is not shown to be an exhaustive or outcome-independent frame of natural submissions from the named platforms. The released archive has already separated entries by correctness, and the process that chose which source submissions entered either array is not fully documented. Consequently:

- **Outcome-independent selection into the underlying archive:** **UNKNOWN**.
- **A claim that the union represents all, or a probability sample of, natural submissions:** **NOT ESTABLISHED**.
- **A retrospective, fixed-archive target comprising every listed body:** possible as a narrowly defined finite collection, but selection/label provenance still limits generalization.
- **Distinct submissions/authors:** **UNKNOWN** from CodeContests. Distinct body hashes, if later computed, would establish only textual distinction, not distinct authorship or submission events.

The AlphaCode temporal split is about when **problems** appeared in train versus validation/test. It does not show that candidate submissions for one problem were randomly divided or that each candidate was included independently of its correctness class.

## B. Diagnostic and held-out test independence

| Candidate partition | Evidence | Independence assessment |
|---|---|---|
| `public_tests` as diagnostics | They are described as available before submission, commonly in the problem statement. | They may be suitable as observable inputs in a behavioral study, but they are not held out from historical solvers; they are inappropriate as an independent correctness outcome for those submissions. |
| `private_tests` as held-out outcomes | They are not visible before submission according to the schema. Original platform verdicts may use hidden tests, but no CodeContests record maps a particular stored label to an exact set of private cases. | Hidden from a contestant is not equivalent to independent of the historical label. Their role in each stored label is **UNKNOWN**; do not assume independence. |
| `generated_tests` as held-out outcomes | Both proto and paper document generation by modifying public/private tests and validating output consensus with known-correct solutions. | Their ancestry is explicitly dependent on public/private inputs. The parent test, mutation, and oracle lineage are not recorded per case. Their independence from labels, original candidate selection, or the “known-correct” solution roster is **UNKNOWN**. |
| Dataset `train`/`validation`/`test` split | The AlphaCode paper describes chronological splits of problems. | This prevents certain problem-level temporal leakage in the AlphaCode benchmark; it is not a within-problem split of diagnostic cases and held-out outcomes for the same candidate population. |

### Label and test overlap

The required mapping is absent: for each stored solution, we would need to know the source of its `solutions`/`incorrect_solutions` membership and the exact judge or test evidence that produced that status. The CodeContests proto has no such fields, and the audited public procedure does not provide a join key or case-level label log.

As a result, the following remain **UNKNOWN**:

- Whether each incorrect class came from an original platform verdict, CodeContests’ own execution, a source dataset label, manual annotation, or a mixture.
- Whether a particular private test was used to reject a particular stored submission.
- Whether generated cases overlap exactly or approximately with other stored tests, or which public/private parent they descend from.
- Whether any candidate in the stored “correct” group was used as a known-correct oracle when generating the cases proposed as its held-out outcomes.
- Whether source platforms’ test sets changed over time and whether archived tests match the version that generated the original verdict.

Different field names, split names, or test strings do not establish independent evidence. Exact duplicate detection could be performed on the data if separately authorized, but no corpus scan or duplicate analysis occurred here; near-duplicate/semantic ancestry would require more than string hashing.

## C. What a held-out failure would mean

| Outcome definition | Defensible interpretation | Not implied |
|---|---|---|
| Failure on a frozen finite diagnostic or held-out test partition | The program failed that specified input/output check under the specified runner and comparison rule. This is a finite-suite behavioral outcome. | Universal incorrectness, a defect mechanism, or failure on all legal inputs. A faulty/invalid expected output can also create a false failure. |
| Original platform rejection or acceptance | A platform-specific judgment under that platform’s tests, checker, compiler/runtime, time and memory limits, and historical rules, if that provenance is established for the candidate. | Semantic truth independent of the platform, or equivalence to a rerun in CodeContests’ execution environment. The CodeContests README explicitly warns that environment differences can change behavior. |
| Semantic incorrectness | A claim that the implementation violates the specification on at least one legal input, supported by a valid counterexample or other sound semantic evidence. | It cannot be inferred merely from failing an unvalidated finite test suite; passing a finite suite alone does not prove correctness. |

The CodeContests+ paper additionally reports material weaknesses in the original test suite, based on its labeled-submission evaluation. That is a reason to validate test validity and expected outputs before using failures; it is not a license to treat its labels as ground truth for every candidate.

## D. Feasibility verdict and requirements

### Verdict: `POSSIBLE BUT REQUIRES NEW INDEPENDENT EVIDENCE`

**Why:** The source contains multiple solution bodies grouped by correctness and per-problem input/output tests, so it has ingredients for a bounded retrospective cohort. But the existing artifacts do not establish outcome-independent inclusion, the original class-assignment procedure for every solution, or independence of any available diagnostic/held-out split. In particular, the generated tests are derived from public/private inputs, and the private-test-to-label relationship is not documented at candidate level.

This verdict is not a scientific GO and does not authorize execution. The route would require, at minimum:

1. Freeze a precisely defined finite candidate roster before measuring new outcomes; document that no candidates are filtered based on the new held-out result. State that the target is this archive roster unless a defensible source-population frame is recovered.
2. Obtain or reconstruct candidate-level source lineage and historical label/test provenance, or explicitly avoid using the historical class labels as the study outcome and bound the estimand to new measured outcomes on the frozen roster.
3. Define diagnostic cases separately from newly authored/collected held-out cases whose lineage is not derived from the diagnostic set; record case IDs, ancestry, generation, oracle validation, and freeze time.
4. Establish valid expected outputs and a fixed runner/contract for both partitions. The held-out construct should be called finite-suite performance unless stronger semantic evidence is available.
5. Before any execution, verify the project’s required runtime safeguards. The control statuses supplied with this task remain: memory enforcement **NOT VERIFIED**; output capture **BLOCKED**; timeout/memory outcome policy **ADOPTED BUT UNIMPLEMENTED**. They were not independently re-audited here.
6. Only after separately authorized measurement, establish that there are distinct candidate bodies and enough within-problem variation in diagnostic failures/concentration to support the intended comparison. No such contrast is established by this documentary audit.

### Major-claim status register

| Claim | Status | Basis |
|---|---|---|
| CodeContests stores two correctness-group arrays and public/private/generated test arrays | **VERIFIED** | Pinned protobuf schema. |
| CodeContests stores the platform submission ID, author, timestamp, and verdict for each solution body | **UNKNOWN / not represented in inspected schema** | `Solution` contains only language and code body. |
| CodeNet itself preserves public-submission metadata and judge status | **VERIFIED** | CodeNet paper §5.1 and its dataset README. |
| Each CodeContests solution can be mapped to its upstream CodeNet/Codeforces/Description2Code record and original verdict | **UNKNOWN** | No per-solution source key or lineage in CodeContests schema; not supplied by inspected docs. |
| The whole union of the two arrays is an outcome-independent sample of platform submissions | **UNKNOWN** | No complete frame or inclusion/sampling procedure documented. |
| Public tests are independent held-out outcomes for historical submissions | **NOT SUPPORTED** | They were visible before submission. |
| Private tests are independent of historical labels | **UNKNOWN** | Candidate-level label/test mapping absent. |
| Generated tests are independent of public/private diagnostics | **NOT SUPPORTED by ancestry as a general assumption** | They are generated by modifying public/private inputs; no per-case lineage. |
| Existing data has per-program/per-test failure vectors | **UNKNOWN / absent from inspected census** | PR #42 report says no such matrix was produced; this audit did not execute candidates or scan data. |
| Existing data establishes equal-total-failure/different-concentration contrasts | **UNKNOWN** | No failure vectors were generated. |
| A future fixed-roster study with genuinely new held-out tests is possible in principle | **POSSIBLE, conditional** | Would require new test/oracle/lineage evidence, safeguards, and separate authorization. |
| Existing CodeContests evidence establishes semantic correctness | **NOT ESTABLISHED** | Finite tests/platform classes are not a semantic proof; test quality and runtime equivalence are concerns. |

## What remains unknowable from inspected public artifacts

1. For each `solutions` and `incorrect_solutions` body, its originating platform, source-dataset row, unique submission/author ID, collection time, and exact inclusion rule.
2. Whether stored group membership is an original judge verdict, a later re-evaluation, a source-dataset label, or a mixture—and the exact tests/checkers/resource settings used.
3. The complete population of submissions from which CodeContests selected its bodies and whether any outcome-conditioned filtering/sampling occurred.
4. A candidate-by-test label matrix, original test ancestry graph, generated-test mutation seed/rules, and direct mapping between cases and original verdicts.
5. Exact/near-duplicate and semantically related test counts, and whether specific candidate programs were used as the “known-correct” generation oracle.
6. Distinct source-body, behavioral, author, and submission counts in the corpus, and empirical within-problem support for the proposed concentration comparison.
7. Whether a future independent test suite can provide enough valid, discriminating cases per problem; that requires new evidence and potentially execution, neither performed nor authorized here.

Recovering these facts may require original collection logs, platform/source-dataset metadata joins, contest test provenance, and new independent test/oracle validation. A text summary or the current flattened parquet/protobuf fields cannot substitute for those artifacts.

## Activity and limitations

- Read PR #42’s report and the first-party CodeContests schema, README, test-generation issue, pinned Hugging Face card, AlphaCode paper, CodeNet paper/README, Description2Code README, Codeforces API documentation, and CodeContests+ paper/abstract.
- Upstream revisions inspected: CodeContests `fa7a4f8139aab08362503f3344778eb86901709a`; Hugging Face `802411c3010cb00d1b05bad57ca77365a3c699d6`; CodeNet README `49cb69298cc982131d74b210a559268df20b8b67`; Description2Code README `823dd55dc003aa0459d1321390aed928327b2574`; CodeNet paper `2105.12655v2`; AlphaCode paper `2203.07814v2`.
- The Description2Code README points to a scraper directory and historical thread; individual scraper files were not verified because repository content endpoints returned errors/rate limits. This is an explicit coverage limit, not evidence that the files do not exist.
- No CodeContests corpus file was downloaded, no data shard queried or scanned, no candidate source fetched, compiled, or executed, no diagnostics or test bank created, and no model, effect, or permutation analysis performed.
- No scientific specification, B1/P1 record, README, census notebook, or unrelated local change was modified. The supplied operational-control statuses were carried forward without independent verification.