#!/usr/bin/env python3
"""Validate the unsigned LC518 C2 registry-ID proposal.

This validator checks syntax and internal unsigned-state consistency. It does
not issue or sign an ID, prove global uniqueness, verify token provenance,
adopt a protocol, or authorize an OAC/lock/draw/solver execution.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import uuid
from pathlib import Path

RECORD_PATH = Path(__file__).with_name("LC518_EXPERIMENT_ID_CANDIDATE_2026-12-03.json")
ID_PREFIX = "LC518-EXPERIMENT-20261203-"
ID_PATTERN = re.compile(r"^LC518-EXPERIMENT-20261203-([0-9A-F]{32})$")
EXPECTED_CANDIDATE_STATUS = "UNSIGNED_CANDIDATE_NOT_ISSUED"
KNOWN_COLLISIONS = {
    "LC518-R2-C2",             # study-purpose key, not an experiment ID
    "TEST-ONLY-REGISTRY-ID",   # explicit test fixture, not a registry ID
    "C2",                      # condition shorthand, not an experiment ID
    "CONDITION-C2-V011",       # condition label, not an experiment ID
}
HASH_PROPERTY_SAMPLES = 65_536
HASH_PROPERTY_DOMAIN = "LC518-HASH-PREFIX-PROPERTY-"
EXPECTED_HASH_PREFIX_ACCEPTED = 1_085
EXPECTED_HASH_PREFIX_SAMPLE_7 = "69BD9A61BE464B1C85A3AC1B471D8FAC"


def valid_candidate_id(value: object) -> bool:
    """Return whether value has the exact namespace/date and UUIDv4 bit shape."""
    if not isinstance(value, str) or value in KNOWN_COLLISIONS:
        return False
    match = ID_PATTERN.fullmatch(value)
    if not match:
        return False
    try:
        parsed = uuid.UUID(hex=match.group(1))
    except (ValueError, AttributeError):
        return False
    return parsed.version == 4 and parsed.variant == uuid.RFC_4122


def valid_unsigned_record_status(record: object) -> bool:
    """Reject a top-level ISSUED status while nested authority is still pending."""
    if not isinstance(record, dict):
        return False
    owner_signature = record.get("owner_signature")
    authority_effects = record.get("authority_effects")
    return (
        record.get("candidate_status") == EXPECTED_CANDIDATE_STATUS
        and isinstance(owner_signature, dict)
        and owner_signature.get("status") == "PENDING"
        and owner_signature.get("signature") is None
        and isinstance(authority_effects, dict)
        and authority_effects.get("valid_registry_issuance") is False
    )


def load_record() -> dict:
    with RECORD_PATH.open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ValueError("record root must be a JSON object")
    return value


def hash_prefix_property_check() -> dict[str, object]:
    """Measure UUIDv4-shaped acceptance of first-128-bit SHA-256 prefixes.

    The test deliberately does not expect all hash-derived IDs to be rejected.
    A raw 128-bit digest prefix has a 1/64 chance of meeting UUIDv4 version and
    RFC 4122 variant bits, so passing this grammar is not a non-derivation proof.
    """
    accepted = 0
    sample_7_digest = ""
    sample_7_token = ""
    sample_7_valid = False

    for index in range(HASH_PROPERTY_SAMPLES):
        message = f"{HASH_PROPERTY_DOMAIN}{index:08d}".encode("ascii")
        digest = hashlib.sha256(message).digest()
        token = digest[:16].hex().upper()
        candidate = ID_PREFIX + token
        if valid_candidate_id(candidate):
            accepted += 1
        if index == 7:
            sample_7_digest = digest.hex().upper()
            sample_7_token = token
            sample_7_valid = valid_candidate_id(candidate)

    expected = HASH_PROPERTY_SAMPLES / 64
    sd = math.sqrt(HASH_PROPERTY_SAMPLES * (1 / 64) * (63 / 64))
    z_score = (accepted - expected) / sd
    return {
        "samples": HASH_PROPERTY_SAMPLES,
        "accepted": accepted,
        "rejected": HASH_PROPERTY_SAMPLES - accepted,
        "acceptance_rate": accepted / HASH_PROPERTY_SAMPLES,
        "expected_rate_under_uniform_128_bit_prefixes": 1 / 64,
        "expected_count": expected,
        "z_score_vs_1_over_64": z_score,
        "sample_7_digest_sha256": sample_7_digest,
        "sample_7_first_128_bits": sample_7_token,
        "sample_7_candidate_id": ID_PREFIX + sample_7_token,
        "sample_7_passes_uuid4_grammar": sample_7_valid,
    }


def run_tests() -> tuple[list[str], dict[str, object]]:
    results: list[str] = []
    record = load_record()

    def check(name: str, condition: bool) -> None:
        results.append(f"{'PASS' if condition else 'FAIL'} {name}")
        if not condition:
            raise AssertionError(name)

    candidate = record["candidate_id"]
    match = ID_PATTERN.fullmatch(candidate)
    check("JSON record parses as an object", isinstance(record, dict))
    check("candidate ID matches dedicated EXPERIMENT namespace and date", match is not None)
    check("candidate ID passes UUIDv4 version and variant-bit grammar",
          valid_candidate_id(candidate))
    check("candidate ID is within the 64-character OAC ID ceiling", len(candidate) <= 64)
    check("candidate ID is distinct from the study-purpose key",
          candidate != record["study_purpose_key"])
    check("candidate namespace prefix is LC518-EXPERIMENT, not a C2 condition label",
          candidate.startswith("LC518-EXPERIMENT-"))

    check("top-level candidate_status is explicitly UNSIGNED_CANDIDATE_NOT_ISSUED",
          record.get("candidate_status") == EXPECTED_CANDIDATE_STATUS)
    check("top-level and nested unsigned authority fields are consistent",
          valid_unsigned_record_status(record))
    bad_status_record = dict(record)
    bad_status_record["candidate_status"] = "ISSUED"
    check("rejects top-level ISSUED status while signature remains pending",
          not valid_unsigned_record_status(bad_status_record))

    check("prior-ID finding is bounded to searched records",
          record["prior_registry_identifier"]["status"]
          == "NO_PRIOR_ID_IDENTIFIED_IN_SEARCHED_RECORDS")
    check("earlier D7B3 proposal is retired and not a registry issuance",
          record["retired_unissued_candidate"]["status"] == "RETIRED_NOT_SIGNABLE")
    check("candidate is an initial-root proposal, not a replacement or successor",
          record["root_registration"]["relation"]
          == "PROPOSED_INITIAL_ROOT_NOT_REPLACEMENT")
    check("initial-root proposal remains unissued and noncanonical",
          record["root_registration"]["status"]
          == "PROPOSAL_ONLY_NOT_ISSUED_NOT_CANONICAL")
    check("token provenance is attributed and explicitly not independently verified",
          record["identifier_construction"]["claim_status"]
          == "REPORTED_NOT_INDEPENDENTLY_VERIFIED"
          and record["identifier_construction"]["independently_verifiable"] is False)
    check("Rev5 protocol association remains proposed and unbound",
          record["first_protocol_binding"]["revision"] == "Revision 5"
          and record["first_protocol_binding"]["binding_status"]
          == "PROPOSED ASSOCIATION ONLY; NOT BOUND")
    check("owner signature is pending and empty",
          record["owner_signature"]["status"] == "PENDING"
          and record["owner_signature"]["signature"] is None)
    check("no adoption, lock, selection, draw, or solver action is authorized",
          not any(record["authority_effects"].values()))

    check("rejects study-purpose-key collision", not valid_candidate_id("LC518-R2-C2"))
    check("rejects TEST-ONLY-REGISTRY-ID fixture collision",
          not valid_candidate_id("TEST-ONLY-REGISTRY-ID"))
    check("rejects condition-C2 label collision", not valid_candidate_id("CONDITION-C2-V011"))
    check("does not reject a valid UUIDv4 token merely because its hex contains C2",
          valid_candidate_id("LC518-EXPERIMENT-20261203-0000000000004C208000000000000000"))
    check("accepts the documented candidate UUIDv4 shape", valid_candidate_id(candidate))

    property_result = hash_prefix_property_check()
    check("65,536-sample SHA-256-prefix property count reproduces 1,085 UUIDv4-shaped prefixes",
          property_result["accepted"] == EXPECTED_HASH_PREFIX_ACCEPTED)
    check("hash-prefix sample 7 reproduces the documented counterexample",
          property_result["sample_7_first_128_bits"] == EXPECTED_HASH_PREFIX_SAMPLE_7
          and property_result["sample_7_passes_uuid4_grammar"] is True)
    check("property experiment does not assert universal rejection of hash-derived IDs",
          property_result["accepted"] > 0 and property_result["rejected"] > 0)

    return results, property_result


if __name__ == "__main__":
    try:
        lines, property_result = run_tests()
    except Exception as exc:
        print(f"FAIL TEST SUITE: {type(exc).__name__}: {exc}")
        raise
    print("\n".join(lines))
    print("\nHASH-PREFIX PROPERTY TEST")
    print(f"samples: {property_result['samples']}")
    print(f"accepted: {property_result['accepted']}")
    print(f"rejected: {property_result['rejected']}")
    print(f"acceptance rate: {property_result['acceptance_rate']:.6%}")
    print(f"expected rate (1/64): {property_result['expected_rate_under_uniform_128_bit_prefixes']:.6%}")
    print(f"expected accepted count: {property_result['expected_count']:.0f}")
    print(f"z-score vs 1/64: {property_result['z_score_vs_1_over_64']:.4f}")
    print(f"sample 7 SHA-256: {property_result['sample_7_digest_sha256']}")
    print(f"sample 7 first 128 bits: {property_result['sample_7_first_128_bits']}")
    print(f"sample 7 UUIDv4 grammar: {'PASS' if property_result['sample_7_passes_uuid4_grammar'] else 'FAIL'}")
    print("interpretation: UUIDv4 bit-shape does not prove non-derivation from a hash")
    print(f"RESULT: {len(lines)}/{len(lines)} PASS; 0 FAIL")
