# LC518 Rev11 C2 Replacement Selection Protocol v0.10 — GitHub Publication Timing Amendment (Draft)

**Status: GPT-PREPARED PROPOSAL. NOT INDEPENDENTLY REVIEWED, NOT APPROVED, NOT ADOPTED, NOT LOCKED. THIS DRAFT AUTHORIZES NO DRAW.**  
**Date:** 2026-11-27  
**Prepared by:** GPT; no Claude review or verdict is claimed.  
**Base:** the exact reviewed v0.7 protocol, SHA-256 `05f432c1d6caa5eefcf4f8c0d76954aa769e04d1f10f72473daa832855485f3c`.  
**Supersedes as a proposal:** v0.9, SHA-256 `21f3342ff3ef9d43908188735ce844929adf4afdae4432d2e15454e4016e7ae9`.  
**Purpose:** correct v0.9 publication-verification defects while preserving the reviewed v0.7 selection mathematics and the seven-hour buffered target concept.

## 1. Scope, composition, and precedence

This document is a timing and publication-verification amendment only. It does not change v0.7 §§1–6, including the pinned beacon identity, relay verification sequence, pair universe, digest framing, rejection sampling, mapping, test vectors, or scientific scope. The historical v0.7 attempt and exclusions in §2 below remain in force.

If this amendment is reviewed and adopted, the governing protocol is the exact v0.7 text identified above, composed with these replacements:

| v0.7 provision | Treatment in the adopted composite |
|---|---|
| §7, in full | Replaced by §§3–4 of this amendment. |
| §8 item 1 | Retained unchanged: preserve prior versions and all existing staged, unstaged, and untracked work. |
| §8 item 2 | Replaced: review the exact composite (v0.7 base plus this exact amendment) and its cited evidence. |
| §8 item 3 | Retained as to reviewer identity and explicit verdict: Claude must issue a scoped `PASS` or `NOT PASS`; its review scope is the exact composite, not v0.7 alone. This amendment does not substitute GPT or another reviewer for Claude. |
| §8 item 4 | Replaced: after that scoped `PASS`, the owner may adopt the exact composite using the one-use publication record in §3; no manually entered timestamp is the lock time. |
| §8 item 5 | Replaced: a valid adoption event and target under §§3–4 authorize exactly one selection, with no downstream construction or experiment. |

All other v0.7 clauses remain unchanged. If this composition cannot be assembled unambiguously from the two exact identified files, do not adopt or use it. A GPT review, a review of this amendment alone, or the earlier v0.7 `PASS` does not satisfy the retained Claude review requirement. If Claude is unavailable, the process remains blocked unless the owner makes a separate, explicit process disposition; this amendment does not make that substitution.

The previous v0.8 TSA proposal and v0.9 proposal are not adopted and are not incorporated. No TSA is selected or required here. The exact v0.7 file and this amendment are separate inputs; the adoption record must name both SHA-256 values. The effective text is the composition specified in the table, not an informal summary.

## 2. Historical v0.7 attempt

The attempted v0.7 adoption record entered `2026-11-27T16:41:47Z`; its formula named round `34331448`, scheduled at `2026-11-27T16:41:48Z`. The commit's committer timestamp was `2026-11-27T16:41:59Z`, but that is not a GitHub push-receipt timestamp. No matching GitHub `PushEvent` was preserved for the attempt, so pre-target publication was not established. The attempt remains **VOID FOR PRODUCTION USE**; this does not establish that GitHub received it late. Preserve the original record and history. Rounds `34331448` and `34323983` remain excluded; neither was queried for production selection.

## 3. Publication commitment and event verification

### 3.1 Preconditions and one-use branch

Before a production adoption publication:

1. A scoped Claude `PASS` must cover the exact composite described in §1 and the cited evidence. The owner then decides whether to adopt; no publication is authorized by this draft or by a review verdict alone.
2. In a disposable, publicly readable test branch, demonstrate the exact branch creation and one-commit push workflow described below. Preserve the raw GitHub responses. The test must confirm the documented `PushEvent` fields `repository_id`, `push_id`, `ref`, `before`, and `head`, and that the pushed commit can independently be shown to have the intended sole parent and file change. The test must not depend on `payload.size`, `payload.distinct_size`, or a `commits` array. The test branch/event is not production evidence and must not be used for selection. If the workflow is not demonstrated, stop.
3. Let `H` be the lowercase hexadecimal SHA-256 of this exact amendment. The only eligible production branch ref is `refs/heads/lc518-c2-lock-<H>`, where `<H>` is all 64 hex characters. This deterministic ref prevents choosing among alternate branches. Before creating it, verify and preserve that the ref does not exist and that base commit `B` is the current public `master` tip. If either condition is false, abort; do not choose another branch or base for this amendment hash.
4. Create that one-use ref at `B`, then publish exactly one adoption-record commit `A`. The adoption record must state: owner adoption; the exact v0.7 base SHA-256; this amendment's exact SHA-256; the exact full branch ref; base commit `B`; and the exact adoption-record path. The commit `A` must have `B` as its sole parent and change only that adoption-record path. The record must not contain a manually entered time treated as the lock time. `A` is identified by the GitHub event's `head`; it is not self-referenced in its own committed contents.
5. The expected lock push is exactly the transition `B → A` on the deterministic ref. Branch creation at `B` is not the lock event. Never push to, delete, recreate, or reuse the ref. No other branch is eligible for this amendment hash; a second branch or adoption attempt must never be treated as an alternative. If more than one attempted adoption for this amendment hash is discovered, or any second `PushEvent` for the one-use ref is found, abort without selection.

This precondition, record structure, and event match are requirements for a future attempt only. They do not authorize creating a branch now.

### 3.2 Pinned GitHub REST request and complete event scan

Use the unauthenticated public GitHub REST API over HTTPS. Pin these request headers on the events, ref, commit, compare, and contents requests:

```text
Accept: application/vnd.github+json
X-GitHub-Api-Version: 2026-03-10
User-Agent: LC518-C2-Selection-Verifier/1
```

Do not send conditional-cache headers. Do not silently change the API version, media type, endpoint, or authentication mode. If the pinned API version is unsupported or the response is not a valid successful response, abort; do not fall back to another version or transport.

Start each events-feed scan at:

`https://api.github.com/repos/foued2/failure-concentration-study/events?per_page=100`

Follow the actual absolute URL in each response's `Link: rel="next"` relation; do not construct page numbers. Require each pagination URL to remain on `https://api.github.com` and the same repository-events path, and retain every URL and response. Inspect every page in the scan before deciding whether a unique match exists. `per_page=100` is the pinned page size. Because the feed can change while pages are being read, a qualifying scan requires two consecutive complete scans, separated by the server-permitted poll interval, with identical ordered event IDs and byte-identical raw JSON objects for each ID. If the scans differ, discard both and repeat; if another compliant scan cannot start before the cutoff, abort.

Respect `X-Poll-Interval` and all primary and secondary rate-limit instructions. A poll cycle follows all `rel="next"` pages; do not start another cycle before the server-permitted interval. If the response lacks a valid required poll interval, or the next permitted poll would begin at or after `T_cutoff`, abort. For a `403`, `429`, or rate-limit response, obey the applicable reset/retry instructions; if the next permitted request would be at or after the cutoff, abort. Do not poll in violation of server instructions.

The repository event timeline is limited to 300 events and 30 days. Count raw event objects returned across the complete scan, including repeated appearances across pages. If the scan reaches 300 objects, abort: the capped feed cannot establish completeness. If the matching event is absent, unavailable, aged out, truncated, or the scan cannot be completed before the cutoff, abort. Never interpret feed exhaustion as proof about events outside the available timeline.

The procedure depends only on the documented common event fields and documented `PushEvent` payload fields. It must not require or infer from undocumented `payload.size`, `payload.distinct_size`, or `payload.commits` fields.

### 3.3 Event acceptance and commit verification

After the complete scan, accept exactly one matching event. Require:

- common event `type` exactly `PushEvent`, a nonempty event `id`, `public` exactly `true`, `repo.id` exactly `1418677606`, `repo.name` exactly `foued2/failure-concentration-study`, `actor.login` exactly `foued2`, and a `created_at` value that passes §3.4;
- documented payload `repository_id` equal to `repo.id`, positive integer `push_id`, `ref` exactly the deterministic one-use ref, `before` exactly `B`, and `head` exactly `A`;
- exactly one matching `PushEvent` for the one-use ref in the complete scan, and no second push event for that ref.

Preserve the event ID and push ID. If an event ID or push ID is repeated with different event contents, abort. The same event appearing more than once in pagination may be deduplicated only if the complete raw JSON object is byte-identical; count all raw objects for the 300-object cap. Multiple distinct matching events, any missing or inconsistent required field, or any ambiguity fails closed.

Independently fetch and verify the referenced repository, branch ref, commits `B` and `A`, and the adoption-record bytes through the pinned API. Require the repository to remain public and have the pinned repository ID. Require the branch ref to point to `A`; require commit `A` to have exactly one parent, `B`; and require `GET /repos/foued2/failure-concentration-study/compare/B...A` to report `status = ahead`, `ahead_by = 1`, `behind_by = 0`, and exactly one changed file, the recorded adoption-record path, with status `added`. Read that file at `A` and verify its raw bytes contain the exact required record fields and both protocol hashes. The `before = B`, `head = A`, and sole-parent relationship establish a one-commit transition without relying on an event commit list.

The branch must still point to `A` at final publication verification and immediately before the first production beacon request. Recheck it immediately before requesting the second relay response and after collecting both relay responses. If the ref is missing, moved, deleted, recreated, or any additional push to it is found, abort; do not derive or report a pair. Only the deterministic ref is eligible, so a different branch cannot be selected as a substitute.

### 3.4 Event timestamp meaning and strict parsing

GitHub's `created_at` is the GitHub-reported time the event was triggered; it is not the time the event became visible in the public API feed. Call it `t_event`, the **GitHub-reported event-trigger time**. It is not a signed timestamp or a certified bound on push receipt.

Accept only a string matching exactly `YYYY-MM-DDTHH:mm:ssZ`, with a valid Gregorian calendar date/time and no fractional seconds, numeric offset, whitespace, or alternative format. Parse it as an integer Unix second. On any parse ambiguity or unsupported format, abort. The `+1 second` used in §4 is a protocol margin for the whole-second representation; it does not certify the actual server receipt time. Never substitute commit author/committer timestamps, a manually typed time, local wall-clock time, or an HTTP `Date` header for `created_at`.

### 3.5 Evidence retention

Preserve the unmodified raw event response bodies, response headers, status codes, request URLs, pagination links, poll intervals, rate-limit headers, retrieval times, repository/ref/commit/compare/content responses, adoption-record bytes, validation output, clock evidence under §4.3, and a SHA-256 manifest. Record which values are GitHub source evidence and which are local observations. GitHub event data is publicly inspectable but not cryptographically signed; this procedure makes no claim of cryptographic timestamping.

## 4. Deterministic buffered target and cutoff

### 4.1 Target formula

For pinned Quicknet, `scheduled(r) = G + P × (r − 1)`, with `G = 1692803367` and `P = 3` seconds. Set the fixed buffer to `25200` seconds (seven hours). For the strictly parsed whole-second `t_event`, select the smallest integer `r ≥ 1` such that:

`G + P × (r − 1) ≥ t_event + 1 + 25200`

Equivalently:

`r_target = max(1, ceil((t_event + 1 + 25200 − G) / P) + 1)`

Let `T_target = scheduled(r_target)` and `T_cutoff = T_target − 60 seconds`. This is the first scheduled round at or after the event-trigger time plus the one-second representation margin and seven-hour buffer. The formula and v0.7 selection mathematics are unchanged from v0.9's accepted mathematical portion.

### 4.2 Polling and deadline

All event, commit, content, branch, and clock checks required to establish the lock must be complete before `T_cutoff`. If the event/commit is absent or invalid, the scan reaches the 300-event cap, the branch check fails, the clock policy in §4.3 fails, the checks finish too late, or the next permitted API poll would begin at or after the cutoff, abort without querying either relay for the target beacon. Never adjust the target, substitute an event or round, use a different branch, or fall back to Git metadata. The seven-hour buffer is an operational margin, not a guarantee of API availability or event-feed latency.

### 4.3 Fixed operational UTC verification-clock policy

This policy defines a reproducible **operational clock acceptance envelope**, not cryptographic proof of completion time and not a guarantee against a malicious or inaccurate time source. It is fixed here so an operator cannot choose a clock method or tolerance during a production attempt.

Use direct NTPv4 exchanges to these two fixed IPv4 NIST Internet Time Service endpoints, as listed by NIST on 2026-11-27:

| Source | Pinned address |
|---|---|
| `time-a-g.nist.gov` | `129.6.15.28` |
| `time-a-wwv.nist.gov` | `132.163.97.1` |

Use the literal addresses; do not resolve alternate addresses or fail over to another service. The NIST server list and Internet Time Service documentation are referenced in §6. If either source is unavailable or its response is invalid, abort.

For each successful final verification cycle, collect five valid NTPv4 request/response samples from each source immediately before the full event-and-commit scan, and five from each source immediately after all event, commit, and final branch checks finish. The pre-sample batch must finish no more than 60 seconds before the scan begins; the post-sample batch must begin immediately after the checks and finish within 10 seconds. The interval from the end of the pre-sample batch to the end of the post-sample batch must not exceed 10 minutes; otherwise abort and restart the final cycle with fresh samples, subject to the same cutoff. Capture the raw 48-byte NTP request/response packets, source IP, local UTC and monotonic send/receive readings, and server root-delay and root-dispersion fields. Reject unsynchronized leap indicator `LI=3`, invalid mode/version, stratum outside 1–15, invalid timestamps, negative computed delay, or malformed packets.

For each sample `i`, using UTC timestamps in seconds, calculate server-minus-client offset and round-trip delay:

`theta_i = ((T2 − T1) + (T3 − T4)) / 2`

`delta_i = (T4 − T1) − (T3 − T2)`

where `T1` and `T4` are local transmit/receive times and `T2` and `T3` are server receive/transmit times. Let `theta_med` be the median of the ten offsets in the batch. Let `root_dispersion_i` and signed `root_delay_i` be the server's corresponding NTP fields, converted to seconds. Define `epsilon_i = root_dispersion_i + max(0, root_delay_i)/2`. Define the batch's protocol uncertainty allowance as:

`U = max_i(|theta_i − theta_med| + delta_i/2 + epsilon_i) + 0.010 seconds`

Require `U ≤ 1.000 second` for both batches, and require the two source-specific median offsets within each batch to differ by no more than `0.500 seconds`. Require the pre/post `theta_med` values to differ by no more than `0.250 seconds`. Capture the verification process's monotonic start/end readings and local UTC readings; if wall-clock elapsed time and monotonic elapsed time differ by more than `0.100 seconds`, or any clock step/restart is observed, abort.

Define verification completion as the end of the successful post-sample batch. Correct its observed local UTC reading by adding the post-batch `theta_med`; call this `T_corrected`. Its conservative protocol upper bound is `T_upper = T_corrected + U_post`. Require `T_upper < T_cutoff` (strictly earlier). Preserve all measurements and calculations. If synchronization evidence, either NIST source, the required sample count, uncertainty, source agreement, stability, or elapsed-time check fails, abort. This envelope assumes the NTP measurements and reported root dispersion are usable; network asymmetry, source error, or malicious interference are not cryptographically excluded. Do not describe the result as an independently certified or cryptographically timestamped completion.

### 4.4 Selection after the cutoff

The lock time anchor is only the matching event's `created_at`; the local clock is used only to establish that verification completed before `T_cutoff`. After the derived target is scheduled, query exactly that target round from both pinned relay origins and apply the unchanged validation sequence in v0.7 §4. Any publication, timing, beacon-verification, branch-continuity, or relay-agreement failure aborts. Never substitute another round, change labels or the pair universe, reroll, or manually replace a result. A failed attempt yields no selection; any further attempt requires a new owner adoption/lock under a newly reviewed protocol version.

Round `1`, rounds `34323983` and `34331448`, synthetic fixture rounds, and previously observed rounds are not eligible production targets. A successful selection authorizes no R2 adoption, allocation acceptance, parent-source construction, solver construction/evaluation, Rev11 amendment, publication, or scientific claim.

## 5. Review sequence and disposition

The v0.7 §8 review sequence is preserved and made specific to the composite:

1. Preserve v0.5, v0.6, v0.7, v0.9, and all existing staged, unstaged, and untracked work; do not overwrite or clean them.
2. Review the exact composite identified in §1, including this amendment and the exact v0.7 base, its event/API/clock procedures, and cited evidence. The review must explicitly check the effective §7 and §8 replacement map.
3. Claude must issue an explicit scoped `PASS` or `NOT PASS` on that exact composite. This GPT-prepared draft and GPT's v0.9 `NOT PASS` are not Claude verdicts and do not satisfy or waive the named requirement. If Claude cannot review, the process remains blocked absent a separate owner disposition.
4. Only after the required scoped `PASS` may the owner decide whether to adopt. Adoption must be an explicit record in commit `A` naming both exact protocol hashes, deterministic branch ref, base commit `B`, and adoption-record path. The event and clock procedure—not a manually supplied time—determine whether the one-use lock is valid.
5. A valid lock authorizes only the one production selection defined in §§3–4. It does not authorize downstream construction, solver execution, candidate adoption, or any experiment.

**Current disposition:** v0.10 is a GPT-prepared proposal only; v0.9 remains NOT PASS and unchanged; the v0.7 review remains limited to its exact text; no review of this composite, approval, adoption, or lock is claimed. No branch was created, no production beacon was queried, no seed or pair was calculated, and no allocation, construction, or solver work is authorized. Original R2 repeat-pair C2 remains **NOT ESTABLISHED**.

## 6. Source references for the proposed operational rules

These references support implementation details; they do not themselves approve this protocol:

- GitHub PushEvent payload fields: <https://docs.github.com/en/rest/using-the-rest-api/github-event-types#pushevent>
- GitHub repository events endpoint and polling: <https://docs.github.com/en/rest/activity/events#list-repository-events>
- GitHub REST API versions: <https://docs.github.com/en/rest/using-the-rest-api/api-versions>
- GitHub pagination: <https://docs.github.com/en/rest/using-the-rest-api/using-pagination>
- GitHub REST API rate limits: <https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api>
- NIST Internet Time Service server list: <https://tf.nist.gov/tf-cgi/servers.cgi>
- NIST Internet Time Service: <https://www.nist.gov/pml/time-and-frequency-division/time-distribution/internet-time-service-its>
- NTP version 4 specification (RFC 5905): <https://www.rfc-editor.org/rfc/rfc5905>
