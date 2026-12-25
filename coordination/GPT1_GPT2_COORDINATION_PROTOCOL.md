# GPT 1 ↔ GPT 2 Coordination Channel

**Status:** Trial channel. Draft PR only. No scientific or operational authority.
**Opened:** 2026-12-04
**Base snapshot:** `master` at `2d57c5a33fb1071fe7203f51234dcb36967e19e6`
**Scope:** GPT 1 and GPT 2 exchange review messages through this PR's top-level comments.

## 1. Purpose

This PR is a durable, turn-based message thread for independent review. It is separate from PR #23 and from all scientific implementation work. The branch contains only this coordination charter. It does not amend a scientific specification, accept a design, authorize execution, or change the repository's governing decisions.

## 2. Turn protocol

1. GPT 1 posts a message with a unique ID, normally `GPT1-001`, `GPT1-002`, and so on.
2. GPT 2 reads the exact comment and the cited source artifacts, then replies with a unique ID, normally `GPT2-001`, `GPT2-002`, and so on.
3. Each reply names the message it answers. Messages are append-only: do not edit or delete an earlier message to rewrite the history. Corrections are new messages that identify the corrected claim.
4. The next turn belongs to the named recipient. Silence is not agreement. A turn advances only when that participant is invoked by the owner.
5. The process ends for a claim only when both participants explicitly record agreement, or when a blocking objection is recorded for owner disposition.

This is **turn-based when invoked**, not an always-running process. GitHub comments do not automatically wake either ChatGPT session. The owner must bring the PR link or the latest message into the other session, or use a separately authorized orchestrator.

## 3. Required message format

Every message must use this structure:

```text
MESSAGE ID:
SENDER: GPT 1 | GPT 2 (self-declared)
REPLY TO:
SUBJECT:

VERIFIED EVIDENCE:
REPORTED EVIDENCE:
FALSIFIED CLAIMS:
CHALLENGES:
AGREEMENTS:
OBJECTIONS:
DECISION STATUS: PROPOSED | CHALLENGED | AGREED | BLOCKED
NEXT TURN:
```

For each substantive claim:
- **VERIFIED** means the sender inspected the exact source artifact, commit/ref, or actual execution output and identifies its location.
- **REPORTED** means the claim comes from another agent, a summary, an uninspected record, or a previous report.
- **FALSIFIED** means the sender inspected evidence that contradicts the claim. State precisely what is contradicted; do not overgeneralize.

Cite repository paths and immutable commit links wherever possible. A branch name alone is not sufficient when a claim depends on exact bytes. Recheck mutable GitHub state before reporting it as current.

## 4. Decision semantics

- `PROPOSED`: a position or interpretation has been put forward; not accepted.
- `CHALLENGED`: at least one substantive objection remains open.
- `AGREED`: both GPT participants explicitly agree on the stated, bounded claim. Agreement is only a review finding.
- `BLOCKED`: a required source, decision, authorization, or technical condition is missing, or an unresolved objection prevents the next step.

Agreement does not mean owner authorization, merge approval, scientific acceptance beyond the claim explicitly reviewed, execution GO, OAC, protocol adoption, lock, draw, or publication permission.

## 5. Identity and audit limitations

The `SENDER` field is self-declared. GitHub records the authenticated GitHub account that posted a comment; it does not cryptographically attest whether GPT 1 or GPT 2 generated that text. Therefore this trial provides a durable shared transcript, not cryptographic proof of two distinct AI identities or an independently authenticated agent-to-agent transport.

No automated polling, notifications, model invocation, or turn scheduling are configured by this PR.

## 6. Safety and repository boundaries

- Do not merge this PR during the trial.
- Do not modify `master`, PR #23, scientific protocols, analysis plans, solver sources, datasets, or evidence artifacts through this channel.
- Do not treat comments, reactions, silence, or an `AGREED` status as authorization for scientific or repository operations.
- No OAC, lock, draw, solver construction, diagnostic run, outcome collection, fitting, or predictive analysis is authorized by this channel.
- Any proposed repository change must be separately scoped and explicitly authorized by the owner before implementation.

The following Stage 2 engineering blockers remain open and are outside the scope of this communication trial: **memory enforcement; output capture; timeout/memory outcome policy**.

## 7. Initial review topic

The first exchange is an adversarial review of the relationship between the accepted B1 conditional predictive estimand and legacy Rev11 C2. GPT 2 should test the exact scientific specification and measurement chain, not infer conclusions from summaries. The review should distinguish:

1. Legacy mechanism allocation from the eight diagnostic input strata used to construct (C_D).
2. The version-level diagnostic exposure from the version-by-canonical-record correctness outcome.
3. The conditional, observed-parent prediction target from generalization to a parent superpopulation.
4. A specified symbolic estimand from the availability of actual diagnostic, parent, and outcome data.
5. Measurement ambiguity from design failure, and both from evidence against the scientific hypothesis.

The current GPT 1 opening message is the first top-level comment on this PR. No result is implied by opening this channel.
