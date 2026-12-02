# LC518 Rev11 C2 Replacement Selection Protocol v0.8 — Publication-Buffer Amendment (Draft)

**Status: GPT-PREPARED PROPOSAL. GPT-ONLY ANALYSIS; NO CLAUDE REVIEW OR VERDICT. NOT APPROVED, NOT ADOPTED, NOT LOCKED. THIS DRAFT AUTHORIZES NO DRAW.**  
**Date:** 2026-11-27  
**Prepared by:** GPT; this is not an independent review or approval.  
**Amends:** `reviews/LC518_R2_C2_SELECTION_PROTOCOL_v0.7_2026-11-27.md`, exact reviewed SHA-256 `05f432c1d6caa5eefcf4f8c0d76954aa769e04d1f10f72473daa832855485f3c`.  
**Purpose:** correct v0.7’s lock-to-round timing rule after its attempted adoption failed the required pre-target publication condition.

## 1. Scope and precedence

This is a narrowly scoped amendment to the reviewed v0.7 protocol. If this amendment is later reviewed, adopted, and locked, it replaces v0.7 §7 and the v0.7 §8 clauses that define the adoption/lock timestamp, its evidence, and its target-round authorization. For every other requirement—including the pinned Quicknet identity, relay validation, ordered rejection stages, pair universe, digest framing, rejection sampling, two-stage pair mapping, synthetic conformance vectors, and limits on downstream work—the exact v0.7 text remains unchanged and is incorporated by reference.

This amendment does not alter the selection mathematics or retroactively validate the failed v0.7 attempt. Claude’s scoped PASS on v0.7 does not cover this v0.8 amendment. No target round is derived under this draft, and no beacon, seed, or pair selection is authorized.

## 2. Failed v0.7 timing attempt

The owner’s corrected adoption/lock record is published at [`LC518_R2_C2_SELECTION_PROTOCOL_v0.7_OWNER_ADOPTION_LOCK_2026-11-27.md`](https://github.com/foued2/failure-concentration-study/blob/review/lc518-c2-v07-corrected-2026-11-27/reviews/LC518_R2_C2_SELECTION_PROTOCOL_v0.7_OWNER_ADOPTION_LOCK_2026-11-27.md). It records:

- The timestamp entered as the attempted lock time: `2026-11-27T16:41:47Z` (`1795797707`).
- Under v0.7 §7, target round `34331448` was scheduled at `2026-11-27T16:41:48Z` (`1795797708`).
- The adoption commit `8cfa2bbfa90d868b12958e0b09ea8a5c3360d58e` has a Git committer timestamp of `2026-11-27T16:41:59Z`. A commit timestamp is commit metadata, not an independently captured server-side push receipt. No matching GitHub `PushEvent` was retrieved for this attempt, so the actual server-side publication time is not established.

The corrected record marks the attempt **VOID FOR PRODUCTION USE**. The manually entered lock time and commit timestamp do not establish that the adoption record was publicly published before the target. The fail-closed disposition stands because pre-target publication was not established; it is not evidence that GitHub received the push 11 seconds late. Round `34331448` is excluded from production use under that attempt; round `34323983` remains permanently excluded. No production beacon was queried, no seed was derived, and no pair was selected. Preserve the original commit and void record as historical evidence; do not rewrite either.

## 3. Replacement lock-publication and target rule

The v0.7 owner-entered timestamp is not an authoritative publication time. If this v0.8 amendment is adopted, use the following rule instead.

### 3.1 Adoption record and publication evidence

1. No v0.8 adoption is authorized by this proposal. The existing workflow requires a scoped technical `PASS` on the exact text before owner adoption; Claude is unavailable, and no v0.8 review or verdict exists. GPT-only analysis does not satisfy or replace that review requirement. If a valid review path is later established, the owner may adopt by publishing one adoption/lock-record commit to a dedicated, publicly readable GitHub review branch. The record must name the exact v0.8 protocol SHA-256, the applicable scoped review disposition, and the owner’s adoption statement. The pushed commit must contain only that adoption/lock record.
2. Before a future adoption push, the lock record must state the exact branch ref and its expected previous head SHA. Locate exactly one matching public GitHub REST `PushEvent` with: `type = PushEvent`; `public = true`; `repository.id = 1418677606`; repository name `foued2/failure-concentration-study`; `actor.login = foued2`; `payload.ref` equal to the exact recorded `refs/heads/<branch>`; `payload.before` equal to the recorded expected previous head; `payload.size = 1`; `payload.distinct_size = 1`; and `payload.head` equal to the pushed adoption/lock commit SHA. The event commit list must contain exactly that commit. The commit object must have exactly the expected previous head as its sole parent and change only the adoption/lock-record path. The public repository ID was verified from `GET /repos/foued2/failure-concentration-study` during preparation of this proposal; every future attempt must recheck the ID and `private = false`. Require anonymous public retrieval and preserve the event `id` and `payload.push_id`; any missing, duplicate, inconsistent, or ambiguous match fails closed. The event’s whole-second UTC `created_at` is `t_event`, the GitHub-reported publication-time anchor. It is not an externally signed timestamp.
3. Retrieve the event using `GET https://api.github.com/repos/foued2/failure-concentration-study/events?per_page=100&page=N` (`N` starts at 1; follow pagination links until the matching event is found or all available pages are exhausted). Use validated HTTPS, `Accept: application/vnd.github+json`, `X-GitHub-Api-Version: 2022-11-28`, `Cache-Control: no-cache`, and `Pragma: no-cache`; do not send conditional headers or authentication credentials. Accept only direct HTTP `200` responses (no redirects), require a valid whole-second UTC `Date` header and `Age` absent or zero, and retain all response headers, including `X-Poll-Interval`. Between event-list polls, wait at least the latest valid `X-Poll-Interval`; also obey any longer `Retry-After` or rate-limit delay. If the required delay would prevent verification by the cutoff, abort rather than poll early. Retrieve the repository metadata, public commit object, and adoption-record content at that commit with the same direct-response, freshness, and evidence-retention rules. The event/commit/content response `Date` values must be valid and no earlier than `t_event`; these HTTP dates establish response ordering/freshness only, not completion time. Preserve exact response-body bytes, headers, request URLs, statuses, retrieval metadata, and event fields; compute SHA-256 over each exact response body.
4. Once all matching, commit, and timing checks are complete, create a closed evidence bundle containing the exact API response bodies and headers, request URLs, the complete commit and adoption record, the deterministic validation output, and a manifest of file hashes. The trusted clock for completion is an RFC 3161 Time-Stamp Authority (TSA): timestamp the SHA-256 of this completed bundle and verify the returned token’s signature, message imprint, signer certificate chain, policy, and declared accuracy. The TSA endpoint, policy, and trust anchors must be fixed in the reviewed protocol before adoption, not selected during an attempt; the token must state an accuracy of at most one second. Define `t_confirm_upper = genTime + accuracy` from the verified token and require `t_confirm_upper < scheduled(r_target) − 60 seconds`. Preserve the exact token and its validation evidence. If the token or required accuracy is absent/invalid, or the upper time bound misses the cutoff, abort. This draft does not yet pin a particular TSA endpoint and therefore is not ready for adoption until that identity and trust policy are added to a reviewed successor.
5. Do **not** substitute a timestamp typed into the record, a workstation clock, the commit’s author or committer date, a local Git log time, a browser display time, an unrelated event, or an HTTP `Date` header for either `t_event` or `t_confirm_upper`. If the matching event, public commit, or trusted timestamp cannot be verified, no production target is established.

### 3.2 Fixed publication buffer and deterministic target

The fixed minimum publication buffer is **25,200 seconds (7 hours)**, measured from a conservative upper bound on the GitHub push-event time. The Events API is not a real-time feed: documented publication latency can range from 30 seconds to six hours, and this range is not a guaranteed service bound. The extra hour is operational slack for poll intervals, retrieval, and validation; it does not guarantee success. `created_at` is recorded to whole-second precision, so define `t_event_upper = parse(t_event) + 1 second`. The target is fixed from `t_event_upper`, not from when someone later chooses to look up the event. The event and commit must be publicly retrievable and verified before the cutoff below; delay can only abort the attempt, never move the target to a later round.

Source for event publication and polling behavior: [GitHub REST API — Events](https://docs.github.com/en/rest/activity/events), including the public-events endpoint and `X-Poll-Interval` guidance (consulted 2026-11-27).

For pinned Quicknet, round `r` is scheduled at:

`scheduled(r) = genesisTime + period × (r − 1)`

with `genesisTime = 1692803367` and `period = 3` seconds. Define `B = 25,200` seconds. The production target is the smallest integer `r ≥ 1` satisfying:

`scheduled(r) ≥ t_event_upper + B`

Equivalently:

`r_target = max(1, ceil((t_event_upper + B − genesisTime) / period) + 1)`

This gives at least seven hours from `t_event_upper` to the scheduled target; rounding to the next three-second boundary can add less than three seconds. The confirmation cutoff is 60 seconds before the target schedule. At the six-hour documented latency edge, the seven-hour buffer leaves approximately 59 minutes after that cutoff margin for a compliant poll, retrieval, and verification. The final completion time is `t_confirm_upper` from the verified RFC 3161 token in §3.1, not from a local clock or API `Date` header. If the event is not publicly visible, the `X-Poll-Interval` prevents a compliant poll, or the full evidence bundle cannot be timestamped before the cutoff, abort; do not shift the target. The seven-hour buffer and 60-second cutoff are fixed in this draft and may not be tuned after seeing a commit time, event, round, or beacon. They are planning margins, not guarantees of GitHub publication or service availability.

Before treating the target as valid, independently verify every event field, repository ID and visibility, expected previous head, public commit, formula, poll interval, and trusted timestamp-token cutoff. Preserve the raw response evidence and completed validation bundle. If the event is unavailable, ambiguous, inconsistent, cached/stale, or the evidence bundle is not time-stamped before the cutoff, abort this attempt. Do not fall back to another clock or substitute a later round under this lock.

Do not use round `1`, round `34323983`, round `34331448`, a synthetic fixture round, or a previously observed round as the production target. Round `34331448` remains excluded even if a future calculation would otherwise name it.

### 3.3 One-selection authorization and abort behavior

Only an owner adoption/lock record published after a scoped technical `PASS` on the exact v0.8 text can authorize one production selection. No such v0.8 review exists; Claude is unavailable, and GPT-only analysis is not a review substitute. The matching GitHub PushEvent, public commit verification, fixed buffer, and confirmation cutoff are all required to establish a target. Neither this draft nor any reviewer PASS alone authorizes a draw. Under the owner’s existing workflow decision, no separate per-draw preregistration or authorization is required once a valid lock is established.

After the derived target is due, query exactly that round from both pinned relay origins and apply every validation stage in the incorporated v0.7 §4. Do not query it before its scheduled time. Any publication-evidence, timing, beacon-verification, or relay-agreement failure aborts the attempt. Never select another round, change labels or the universe, reroll, or manually replace a pair. A failed or interrupted attempt produces no selection; another attempt requires a new owner adoption/lock under an appropriately reviewed protocol version.

Retain the matching publication event and all lock, target, request/response, validation, seed, digest/counter, index, pair, and hash evidence. A successful selection authorizes no R2 adoption, allocation acceptance, parent-source construction, solver construction/evaluation, Rev11 amendment, publication, or scientific claim.

## 4. Required review and decision sequence

1. Preserve v0.5, v0.6, v0.7, the void adoption record, and all existing staged, unstaged, and untracked work. Do not overwrite, stage, reset, stash, clean, or publish them as part of this draft.
2. This is a GPT-prepared proposal receiving GPT-only analytical scrutiny. Claude is unavailable; no Claude review, verdict, approval, or substitute reviewer is claimed. The prior v0.7 PASS does not extend to this v0.8 amendment. The review requirement remains unsatisfied until an authorized review path is explicitly established and the exact v0.8 text receives its required scoped disposition.
3. Only after that review requirement is satisfied may the owner decide whether to adopt the exact v0.8 hash. Any later adoption record must name that exact hash and follow §3.1; no timestamp may be inserted as a substitute for the GitHub PushEvent.
4. No draw or target-round query is authorized by preparing, reviewing, or hashing this draft. If adopted, only the one selection defined by §3 is authorized.

**Current disposition:** v0.8 is a GPT-prepared proposal under GPT-only analysis; Claude is unavailable, and no independent review, verdict, approval, adoption, or lock exists. The v0.7 attempt is void for production use; round `34331448` and the previously stopped round `34323983` remain excluded. No production beacon was queried, no seed was derived, no pair was selected, and no allocation, construction, or solver work is authorized. Original R2 repeat-pair C2 remains **NOT ESTABLISHED**.