#!/usr/bin/env python3
"""Validate the unsigned LC518 registry experiment-ID candidate.

Standard library only. This validates record structure and the proposed ID
grammar. It does not issue the ID, verify external registry uniqueness, sign
the record, adopt a protocol, or authorize a lock/draw/selection.
"""
from __future__ import annotations

import json
import re
import uuid
from pathlib import Path

RECORD_PATH = Path(__file__).with_name("LC518_EXPERIMENT_ID_CANDIDATE_2026-12-03.json")
ID_PATTERN = re.compile(r"^LC518-EXPERIMENT-20261203-([0-9A-F]{32})$")
KNOWN_COLLISIONS = {
    "LC518-R2-C2",             # study-purpose key, not an experiment ID
    "TEST-ONLY-REGISTRY-ID",   # explicit test fixture, not a registry ID
    "C2",                      # review-condition shorthand
    "CONDITION-C2-V011",       # condition label, not a registry ID
}

# Digest recorded in the Rev5 Claude review request. Used ONLY as a negative
# fixture to prove that a token derived from this protocol hash is rejected.
REV5_PROTOCOL_SHA256 = (
    "8b5c670edc853acb15dab045f174153cc7253efa55d342b48e8184eab59815ea"
).upper()


def valid_candidate_id(value: object) -> bool:
    if not isinstance(value, str) or value in KNOWN_COLLISIONS:
        return False
    match = ID_PATTERN.fullmatch(value)
    if not match:
        return False
    token = match.group(1)
    # Require a UUIDv4 token, not arbitrary hex/hash material.
    parsed = uuid.UUID(hex=token)
    return parsed.version == 4 and parsed.variant == uuid.RFC_4122


def load_record() -> dict:
    with RECORD_PATH.open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ValueError("record root must be a JSON object")
    return value


def run_tests() -> list[str]:
    results: list[str] = []
    record = load_record()

    def check(name: str, condition: bool) -> None:
        results.append(f"{'PASS' if condition else 'FAIL'} {name}")
        if not condition:
            raise AssertionError(name)

    candidate = record["candidate_id"]
    match = ID_PATTERN.fullmatch(candidate)
    assert match is not None

    check("JSON record parses as an object", isinstance(record, dict))
    check("candidate ID matches the dedicated EXPERIMENT grammar", valid_candidate_id(candidate))
    check("candidate ID length is within the 64-character OAC ID ceiling", len(candidate) <= 64)
    parsed_token = uuid.UUID(hex=match.group(1))
    check("UUID token has v4 and RFC 4122 variant bits",
          parsed_token.version == 4 and parsed_token.variant == uuid.RFC_4122)
    check("candidate ID is distinct from study-purpose key",
          candidate != record["study_purpose_key"] and "C2" not in candidate)
    check("prior ID remains UNLOCATED / UNKNOWN",
          record["prior_registry_identifier"]["status"] == "UNLOCATED / UNKNOWN")
    check("supersession is conditional on owner signature",
          record["supersession"]["effect"] == "PROPOSED; EFFECTIVE ONLY UPON OWNER SIGNATURE")
    check("Rev5 protocol binding is proposed, not bound",
          record["first_protocol_binding"]["revision"] == "Revision 5"
          and record["first_protocol_binding"]["binding_status"] == "PROPOSED FIRST ASSOCIATION ONLY; NOT BOUND")
    check("owner signature is still pending",
          record["owner_signature"]["status"] == "PENDING"
          and record["owner_signature"]["signature"] is None)
    check("no adoption, lock, selection, or draw is authorized",
          not any(record["authority_effects"].values()))

    check("rejects LC518-R2-C2 purpose-key collision",
          not valid_candidate_id("LC518-R2-C2"))
    check("rejects TEST-ONLY-REGISTRY-ID fixture collision",
          not valid_candidate_id("TEST-ONLY-REGISTRY-ID"))
    check("rejects condition-C2 label collision",
          not valid_candidate_id("CONDITION-C2-V011"))

    # Deliberately derive the test ID from the actual Rev5 protocol SHA-256.
    # It is rejected because it is not a UUIDv4 token.
    hash_token = REV5_PROTOCOL_SHA256[:32]
    hash_derived_id = f"LC518-EXPERIMENT-20261203-{hash_token}"
    check("rejects ID derived from the Rev5 protocol SHA-256",
          not valid_candidate_id(hash_derived_id))

    return results


if __name__ == "__main__":
    try:
        lines = run_tests()
    except Exception as exc:
        print(f"FAIL TEST SUITE: {type(exc).__name__}: {exc}")
        raise
    print("\n".join(lines))
    print(f"RESULT: {len(lines)}/{len(lines)} PASS; 0 FAIL")
