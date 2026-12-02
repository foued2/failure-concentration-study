# LC518 Rev11 C2 Replacement Selection Protocol v0.9 — GitHub Publication Timing Amendment (Draft)

**Status: GPT-PREPARED PROPOSAL. NOT INDEPENDENTLY REVIEWED, NOT APPROVED, NOT ADOPTED, NOT LOCKED. THIS DRAFT AUTHORIZES NO DRAW.**  
**Date:** 2026-11-27  
**Prepared by:** GPT; no Claude review or verdict is claimed.  
**Amends:** the exact reviewed v0.7 protocol, SHA-256 `05f432c1d6caa5eefcf4f8c0d76954aa769e04d1f10f72473daa832855485f3c`.  
**Purpose:** replace only v0.7's manually timestamped, immediate-next-round lock procedure with a public GitHub publication-and-commitment procedure using a fixed future-round buffer.

## 1. Scope and precedence

This is a timing-only amendment. If reviewed and adopted, it replaces v0.7 §7 and the v0.7 §8 clauses that specify the adoption/lock timestamp, its evidence, and target-round authorization. Every other v0.7 requirement remains unchanged, including the pinned beacon identity and verification, selection algorithm, test vectors, and restrictions on downstream work. The exact v0.7 protocol remains preserved byte-for-byte; this amendment does not revise or broaden its prior technical review.

The previous v0.8 draft is not adopted or approved and is not incorporated here. In particular, this proposal does not require an RFC 3161 TSA, does not select Sectigo or another TSA, and does not claim that a TSA token exists. No other selection infrastructure is proposed.

For any future adoption, the owner’s adoption record must identify both this amendment’s exact SHA-256 and the exact v0.7 base SHA-256 above. The resulting governing text is exactly that v0.7 base with only the specified timing clauses replaced by this amendment. This v0.9 proposal itself is not an adoption or draw authorization.

## 2. Historical v0.7 attempt

The attempted v0.7 adoption record entered `2026-11-27T16:41:47Z`; its formula named round `34331448`, scheduled at `2026-11-27T16:41:48Z`. The commit’s committer timestamp was `2026-11-27T16:41:59Z`, but that is not a GitHub push-receipt timestamp. No matching GitHub `PushEvent` was preserved for the attempt, so pre-target publication was not established. The attempt remains **VOID FOR PRODUCTION USE**; this does not establish that GitHub received it late. Preserve the original record and history. Round `34331448` and the earlier stopped round `34323983` remain excluded; neither was queried for production selection.

## 3. Proposed publication and target procedure

### 3.1 Lock publication record

1. Before any production adoption publication, demonstrate the exact branch-creation and adoption-push workflow on a disposable, publicly readable test branch. Preserve the raw PushEvent response and show that GitHub emits an event with the fields and relationships required below for a single adoption commit whose parent is the established branch base. The test branch and test event are not production evidence and must not be used for selection. If this behavior is not demonstrated, do not use this procedure.
2. For production, establish and record a known base commit `B`. Create a unique, previously unused dedicated branch pointing to `B`. Publish exactly one adoption/lock-record commit `A` to that branch; `A` must have `B` as its sole parent and change only the adoption-record path. The record must state the owner’s adoption and the exact hashes of the v0.7 base and this timing amendment. It must not contain a manually entered time treated as the lock time. Never push to or reuse this branch again. The expected adoption push is the one transition `B → A`; a separate branch-creation event is not the adoption event.
3. Retrieve the public repository events over HTTPS from `https://api.github.com/repos/foued2/failure-concentration-study/events?per_page=100`. Follow the actual absolute URL in each response’s `Link: rel="next"` relation; do not synthesize page numbers or assume a pagination sequence. Validate that pagination URLs remain on the expected HTTPS GitHub API origin and repository-events path. Respect `X-Poll-Interval` and all rate-limit instructions. The event timeline exposes at most 300 recent events, and events older than 30 days are unavailable; event publication latency is variable. If the matching event is absent, truncated, aged out, or otherwise not retrievable, abort. Never treat exhaustion of the visible feed as proof that no event occurred.
4. Accept exactly one matching event. Require all of the following: `type` is exactly `PushEvent`; nonempty `id`; `public = true`; `repo.id = 1418677606`; `payload.repository_id = repo.id`; `repo.name = foued2/failure-concentration-study`; actor is `foued2`; `payload.push_id` is present and nonempty; `payload.ref` is exactly the recorded `refs/heads/<one-use-branch>`; `payload.before = B`; `payload.head = A`; `payload.size = payload.distinct_size = 1`; and the event’s commit list contains exactly `A`. Preserve the event ID and push ID and reject duplicate identifiers associated with different event records. Repeated appearances of the same event across pagination may be deduplicated only when the event ID and complete relevant contents are identical; conflicting copies, multiple distinct events matching the expected publication, or any missing or inconsistent required field fail closed. Fetch and verify the adoption commit and record bytes: `A` must have sole parent `B`, its only changed path must be the adoption-record path, and the record must name the exact v0.7 and timing-amendment hashes. Recheck the repository identity and public visibility.
5. The matching event’s whole-second UTC `created_at` is `t_event`, the GitHub-reported publication-time anchor. Use `t_event + 1 second` as the conservative event-time bound for whole-second precision. Do not substitute commit author/committer dates, a typed timestamp, a local clock, or an HTTP `Date` header for `t_event`. The event is a publicly checkable GitHub record, not a cryptographically signed timestamp; this procedure makes no claim of independent TSA certification.
6. Preserve the unmodified event response, event ID, push ID, request URL, HTTP status and headers, pagination links, retrieval times, repository and commit evidence, adoption-record bytes, validation output, synchronized-clock evidence, and a SHA-256 manifest. The event response establishes source evidence; the separately synchronized UTC verification clock establishes only when the verifier completed its checks.

### 3.2 Deterministic buffered target

For pinned Quicknet, `scheduled(r) = G + P × (r − 1)`, with `G = 1692803367` and `P = 3` seconds. Set the fixed buffer to `25200` seconds (seven hours). Given whole-second `t_event`, the production target is the smallest integer `r ≥ 1` such that:

`G + P × (r − 1) ≥ t_event + 1 + 25200`

Equivalently:

`r_target = max(1, ceil((t_event + 1 + 25200 − G) / P) + 1)`

Let `T_target = scheduled(r_target)` and define the verification deadline as `T_cutoff = T_target − 60 seconds`. Before this cutoff, the verifier must successfully retrieve and validate both the unique matching PushEvent and adoption commit `A`. Measure completion with a separately specified, synchronized UTC verification clock—not with `t_event`, Git metadata, or a timestamp inferred from the event. Record the clock source, synchronization status, observed UTC time, and stated uncertainty; the conservative verification-time upper bound must be strictly earlier than `T_cutoff`. If synchronization or uncertainty cannot be established, the checks finish at or after the cutoff, either artifact is missing or invalid, or the next poll permitted by `X-Poll-Interval` or rate-limit instructions would occur at or after the cutoff, abort without querying the target beacon. Never adjust the target, substitute another event or round, or poll in violation of GitHub’s instructions.

The target is derived only from the matching event’s `created_at`, never from when someone retrieves the event or chooses to run the selection. GitHub documents event-feed publication delays that may extend to six hours; seven hours leaves an operational margin, but is not a service guarantee. The 300-event and 30-day visibility limits and variable publication latency may make an attempt unusable. If the event cannot be retrieved and validated by the cutoff, abort; do not shift or replace the target.

The adoption commit itself is the public commitment: it binds the owner’s adoption statement to the exact protocol hashes, while the matching `PushEvent` supplies the publication-time anchor. The target is a deterministic function of that event, so no separate evidence commit or timestamp service is required. Preserve the event response and the target calculation with the eventual selection evidence; do not amend the committed adoption record.

If the matching event or adoption commit cannot be verified, the attempt produces no selection. Never use a local timestamp to rescue it, move the target, or fall back to commit metadata. The seven-hour buffer is an operational margin for public event verification, not a guarantee of API availability or event-feed latency.

## 4. One-selection boundary and restrictions

Only an owner adoption/lock record published after a scoped technical `PASS` on the exact amended protocol can authorize one production selection, and only if its matching GitHub event and buffered target satisfy §3. The existing owner decision means no separate per-draw preregistration or authorization is required once a valid lock is established. This proposal, its hash, or a review verdict alone authorizes nothing.

After the derived target round is scheduled, query exactly that round from both pinned relay origins and apply the unchanged validation sequence in v0.7 §4. Any publication-evidence, timing, beacon-verification, or relay-agreement failure aborts. Never substitute another round, change labels or the pair universe, reroll, or manually replace a result. A failed attempt yields no selection; any further attempt requires a new owner adoption/lock under an appropriately reviewed protocol version.

Round `1`, rounds `34323983` and `34331448`, synthetic fixture rounds, and previously observed rounds are not eligible production targets. A successful selection authorizes no R2 adoption, allocation acceptance, parent-source construction, solver construction/evaluation, Rev11 amendment, publication, or scientific claim.

## 5. Review and current disposition

The v0.7 technical `PASS` remains limited to the exact v0.7 text and does not cover this amendment. The required reviewer must assess this exact amendment and its interaction with v0.7 before owner adoption. No reviewer response or approval is claimed here. Any adoption record must identify the exact v0.7 base hash and final amendment hash; no timestamp or hash may be inserted after adoption to change the committed procedure.

**Current disposition:** v0.9 is a GPT-prepared timing proposal only; no independent review, verdict, approval, adoption, or lock exists. No TSA is selected or required by this proposal. No production beacon was queried, no seed was derived, no pair was selected, and no allocation, construction, or solver work is authorized. Original R2 repeat-pair C2 remains **NOT ESTABLISHED**.