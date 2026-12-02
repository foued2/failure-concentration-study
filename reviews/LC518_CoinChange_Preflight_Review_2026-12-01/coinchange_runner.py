"""D64/H80 Coin Change II bank audit and fixture-only scorer.

This module deliberately has no Gemini-generation code and never evaluates a
generated candidate.  The bank loader reads the pinned public archive; the
scoring functions accept already-classified PASS/FAIL/UNRESOLVED rows.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable

from execution_status import run_self_tests as run_execution_status_fixtures
from generation_response_audit import run_self_tests as run_generation_response_fixtures
from source_identity import run_self_tests


ARCHIVE_SHA256 = "6e6d60c1cb703ed80c1d4fc8191ad764a81b3c06517caeff9db15bf52db2bbe2"
ARCHIVE_BYTES = 75_523
DEFAULT_ARCHIVE = Path(
    r"C:\Users\pakla\Downloads\lc518-bank-run-41591572358-1-preserved-2026-11-21.zip"
)
MEMBER_HASHES = {
    "bank/diagnostic_bank.json": "13f2e435552b2aa1e0ba88104300b0a1dbc4bb5f8c5061d78a01fe90fc52bc92",
    "bank/diagnostic_oracle_outputs.json": "93eb393c0f56a7ed13a8ef4f1a29286c3aadcc6e5dc76fa59378bb0c1358214e",
    "bank/heldout_bank.json": "b273c053e874f212f060ff23791f9be445a48203cbbde0ca1b285192093d26d6",
    "bank/heldout_oracle_outputs.json": "eaae81040424881cc9939e7415a8a5a0328fa870bd2a790d0b4409babd03e244",
}
STRATA = tuple(f"D{i}" for i in range(1, 9))
STATUSES = frozenset({"PASS", "FAIL", "UNRESOLVED"})


class EvidenceError(ValueError):
    """Raised when input or captured evidence is incomplete or inconsistent."""


def canonical_id(amount: int, coins: list[int]) -> str:
    payload = json.dumps(
        {"amount": amount, "coins": sorted(coins)},
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return "C-" + hashlib.sha256(payload).hexdigest()


def change_reference(amount: int, coins: list[int]) -> int:
    """Local exact DP reference for the documented Coin Change II domain."""
    if not isinstance(amount, int) or isinstance(amount, bool) or not 0 <= amount <= 5000:
        raise ValueError("amount outside the frozen bank domain")
    if not coins or len(coins) > 300 or len(set(coins)) != len(coins):
        raise ValueError("coins must be a nonempty distinct list")
    if any(not isinstance(coin, int) or isinstance(coin, bool) or not 1 <= coin <= 5000 for coin in coins):
        raise ValueError("coin outside the frozen bank domain")

    ways = [0] * (amount + 1)
    ways[0] = 1
    for coin in coins:
        for subtotal in range(coin, amount + 1):
            ways[subtotal] += ways[subtotal - coin]
    return ways[amount]


def _read_json_member(archive: zipfile.ZipFile, name: str) -> tuple[bytes, Any]:
    try:
        raw = archive.read(name)
    except KeyError as exc:
        raise EvidenceError(f"missing archive member: {name}") from exc
    actual = hashlib.sha256(raw).hexdigest()
    if actual != MEMBER_HASHES[name]:
        raise EvidenceError(f"member SHA-256 mismatch: {name} ({actual})")
    try:
        return raw, json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise EvidenceError(f"invalid JSON member: {name}") from exc


def _validate_records(name: str, records: Any, expected_count: int) -> list[dict[str, Any]]:
    if not isinstance(records, list) or len(records) != expected_count:
        raise EvidenceError(f"{name} must be a list of {expected_count} records")
    required = {"amount", "canonical_id", "coins", "input_id", "record_sha256", "stratum"}
    seen_input_ids: set[str] = set()
    for index, record in enumerate(records):
        if not isinstance(record, dict) or not required.issubset(record):
            raise EvidenceError(f"{name}[{index}] has missing required fields")
        input_id = record["input_id"]
        if not isinstance(input_id, str) or not input_id or input_id in seen_input_ids:
            raise EvidenceError(f"{name}[{index}] has a missing or duplicate input_id")
        seen_input_ids.add(input_id)
        amount, coins = record["amount"], record["coins"]
        if not isinstance(coins, list):
            raise EvidenceError(f"{name}[{index}].coins must be a list")
        change_reference(amount, coins)
        if record["canonical_id"] != canonical_id(amount, coins):
            raise EvidenceError(f"{name}[{index}] canonical_id does not match its input")
    return records


def _oracle_map(name: str, rows: Any, expected_count: int) -> dict[str, dict[str, Any]]:
    if not isinstance(rows, list) or len(rows) != expected_count:
        raise EvidenceError(f"{name} must contain {expected_count} canonical oracle rows")
    result: dict[str, dict[str, Any]] = {}
    for index, row in enumerate(rows):
        if not isinstance(row, dict) or not {"amount", "canonical_id", "coins", "oracle_answer"}.issubset(row):
            raise EvidenceError(f"{name}[{index}] has missing fields")
        key = row["canonical_id"]
        if not isinstance(key, str) or key in result:
            raise EvidenceError(f"{name}[{index}] has a missing or duplicate canonical_id")
        if key != canonical_id(row["amount"], row["coins"]):
            raise EvidenceError(f"{name}[{index}] canonical_id does not match its input")
        answer = row["oracle_answer"]
        if not isinstance(answer, int) or isinstance(answer, bool) or not 0 <= answer <= 2_147_483_647:
            raise EvidenceError(f"{name}[{index}] oracle_answer is outside the nonnegative signed-int32 domain")
        if answer != change_reference(row["amount"], row["coins"]):
            raise EvidenceError(f"{name}[{index}] disagrees with the local reference DP")
        result[key] = row
    return result


def validate_bank_archive(path: Path = DEFAULT_ARCHIVE) -> dict[str, Any]:
    raw_archive = path.read_bytes()
    archive_hash = hashlib.sha256(raw_archive).hexdigest()
    if len(raw_archive) != ARCHIVE_BYTES or archive_hash != ARCHIVE_SHA256:
        raise EvidenceError("bank archive identity mismatch")

    with zipfile.ZipFile(path) as archive:
        corrupt_member = archive.testzip()
        if corrupt_member is not None:
            raise EvidenceError(f"ZIP CRC failure in {corrupt_member}")
        diagnostic_raw, diagnostic_json = _read_json_member(archive, "bank/diagnostic_bank.json")
        diagnostic_oracle_raw, diagnostic_oracle_json = _read_json_member(
            archive, "bank/diagnostic_oracle_outputs.json"
        )
        heldout_raw, heldout_json = _read_json_member(archive, "bank/heldout_bank.json")
        heldout_oracle_raw, heldout_oracle_json = _read_json_member(
            archive, "bank/heldout_oracle_outputs.json"
        )

    diagnostic = _validate_records("diagnostic_bank", diagnostic_json, 64)
    heldout = _validate_records("heldout_bank", heldout_json, 80)
    diagnostic_oracles = _oracle_map("diagnostic_oracle_outputs", diagnostic_oracle_json, 60)
    heldout_oracles = _oracle_map("heldout_oracle_outputs", heldout_oracle_json, 78)

    def validate_links(
        label: str, records: list[dict[str, Any]], oracle_rows: dict[str, dict[str, Any]], oracle_file_hash: str
    ) -> tuple[Counter[str], Counter[str]]:
        record_canonicals = {record["canonical_id"] for record in records}
        if record_canonicals != set(oracle_rows):
            raise EvidenceError(f"{label}: bank and oracle canonical sets differ")
        canonical_counts = Counter(record["canonical_id"] for record in records)
        input_counts = Counter(record["stratum"] for record in records)
        for record in records:
            if record.get("oracle_output_file_sha256") != oracle_file_hash:
                raise EvidenceError(f"{label}: record references a different oracle member hash")
            oracle = oracle_rows[record["canonical_id"]]
            if (record["amount"], sorted(record["coins"])) != (oracle["amount"], sorted(oracle["coins"])):
                raise EvidenceError(f"{label}: oracle row input differs from bank record")
        return canonical_counts, input_counts

    diagnostic_canonicals, diagnostic_strata = validate_links(
        "diagnostic", diagnostic, diagnostic_oracles, hashlib.sha256(diagnostic_oracle_raw).hexdigest()
    )
    heldout_canonicals, heldout_strata = validate_links(
        "heldout", heldout, heldout_oracles, hashlib.sha256(heldout_oracle_raw).hexdigest()
    )
    if len(diagnostic_canonicals) != 60 or len(heldout_canonicals) != 78:
        raise EvidenceError("unexpected canonical exposure count")
    if set(diagnostic_canonicals) & set(heldout_canonicals):
        raise EvidenceError("diagnostic and held-out banks share canonical inputs")
    if diagnostic_strata != Counter({stratum: 8 for stratum in STRATA}):
        raise EvidenceError("diagnostic exposure is not exactly eight records in each D1-D8 stratum")
    expected_heldout_strata = Counter(
        {"H1": 12, "H2": 12, "H3": 8, "H4": 8, "H5": 10, "H6": 10, "H7": 8, "H8": 12}
    )
    if heldout_strata != expected_heldout_strata:
        raise EvidenceError("held-out raw-presentation stratum counts differ from the pinned archive")
    diagnostic_duplicates = sum(count > 1 for count in diagnostic_canonicals.values())
    heldout_duplicates = sum(count > 1 for count in heldout_canonicals.values())
    if diagnostic_duplicates != 4 or heldout_duplicates != 2:
        raise EvidenceError("unexpected repeated-canonical group counts")

    return {
        "archive_bytes": len(raw_archive),
        "archive_sha256": archive_hash,
        "zip_crc": "PASS",
        "diagnostic": {
            "records": len(diagnostic),
            "canonical_inputs": len(diagnostic_canonicals),
            "duplicate_canonical_groups": diagnostic_duplicates,
            "stratum_counts": dict(sorted(diagnostic_strata.items())),
            "oracle_rows": len(diagnostic_oracles),
            "oracle_reference_matches": len(diagnostic_oracles),
            "member_hashes": {
                "bank/diagnostic_bank.json": hashlib.sha256(diagnostic_raw).hexdigest(),
                "bank/diagnostic_oracle_outputs.json": hashlib.sha256(diagnostic_oracle_raw).hexdigest(),
            },
        },
        "heldout": {
            "raw_presentations": len(heldout),
            "canonical_inputs": len(heldout_canonicals),
            "duplicate_canonical_groups": heldout_duplicates,
            "raw_stratum_counts": dict(sorted(heldout_strata.items())),
            "oracle_rows": len(heldout_oracles),
            "oracle_reference_matches": len(heldout_oracles),
            "member_hashes": {
                "bank/heldout_bank.json": hashlib.sha256(heldout_raw).hexdigest(),
                "bank/heldout_oracle_outputs.json": hashlib.sha256(heldout_oracle_raw).hexdigest(),
            },
        },
        "cross_bank_canonical_overlap": 0,
    }


def _index_outcomes(records: list[dict[str, Any]], outcomes: Iterable[dict[str, str]]) -> dict[str, str]:
    indexed: dict[str, str] = {}
    for outcome in outcomes:
        input_id, status = outcome.get("input_id"), outcome.get("status")
        if not isinstance(input_id, str) or status not in STATUSES or input_id in indexed:
            raise EvidenceError("outcomes require unique input_id and PASS/FAIL/UNRESOLVED status")
        indexed[input_id] = status
    expected = {record["input_id"] for record in records}
    if set(indexed) != expected:
        missing, extra = expected - set(indexed), set(indexed) - expected
        raise EvidenceError(f"outcome coverage mismatch (missing={len(missing)}, extra={len(extra)})")
    return indexed


def score_diagnostic(records: list[dict[str, Any]], outcomes: Iterable[dict[str, str]]) -> dict[str, Any]:
    """Count pre-classified record outcomes; unresolved never enters C_D."""
    if len(records) != 64 or any(record.get("stratum") not in STRATA for record in records):
        raise EvidenceError("D64 scorer accepts only the 64 frozen D1-D8 records")
    indexed = _index_outcomes(records, outcomes)
    per_stratum: dict[str, dict[str, int]] = {}
    for stratum in STRATA:
        members = [record for record in records if record["stratum"] == stratum]
        counts = Counter(indexed[record["input_id"]] for record in members)
        per_stratum[stratum] = {
            "records": len(members),
            "pass": counts["PASS"],
            "fail": counts["FAIL"],
            "unresolved": counts["UNRESOLVED"],
        }
    if any(row["records"] != 8 for row in per_stratum.values()):
        raise EvidenceError("D64 scorer requires the frozen eight-record D1-D8 exposure")
    failures = [per_stratum[stratum]["fail"] for stratum in STRATA]
    unresolved = [per_stratum[stratum]["unresolved"] for stratum in STRATA]
    k_fail, k_unresolved = sum(failures), sum(unresolved)
    no_observed_failures = k_fail == 0
    return {
        "basis": "64 record-level diagnostic inputs",
        "strata": per_stratum,
        "f": failures,
        "u": unresolved,
        "k_fail": k_fail,
        "k_unresolved": k_unresolved,
        "C_D": 0.0 if no_observed_failures else max(failures) / k_fail,
        "zero_failure_label": "NO OBSERVED FAILURES" if no_observed_failures else None,
    }


def score_heldout_raw(records: list[dict[str, Any]], outcomes: Iterable[dict[str, str]]) -> dict[str, Any]:
    """Report raw H80 presentation scores; deliberately does not collapse H6 pairs."""
    if len(records) != 80:
        raise EvidenceError("H80 scorer requires all 80 raw held-out presentations")
    indexed = _index_outcomes(records, outcomes)
    counts = Counter(indexed[record["input_id"]] for record in records)
    resolved = counts["PASS"] + counts["FAIL"]
    canonical_counts = Counter(record["canonical_id"] for record in records)
    return {
        "basis": "80 raw held-out presentations (exploratory; no canonical aggregation)",
        "raw_presentations": len(records),
        "canonical_inputs": len(canonical_counts),
        "duplicate_canonical_groups": sum(count > 1 for count in canonical_counts.values()),
        "pass": counts["PASS"],
        "fail": counts["FAIL"],
        "unresolved": counts["UNRESOLVED"],
        "resolved_accuracy": counts["PASS"] / resolved if resolved else None,
        "unresolved_recode": "none",
        "h6_aggregation": "not performed; raw presentations retained",
    }


def make_outcomes(records: list[dict[str, Any]], status_for_index: Any) -> list[dict[str, str]]:
    return [
        {"input_id": record["input_id"], "status": status_for_index(index, record)}
        for index, record in enumerate(records)
    ]


def classify_completed_output(value: Any, expected: int) -> str:
    """Classify a completed fixture result; runtime/harness failures are separate inputs."""
    if type(value) is not int:
        return "FAIL"
    return "PASS" if value == expected else "FAIL"


def correct_fixture(amount: int, coins: list[int]) -> int:
    return change_reference(amount, coins)


def deliberately_wrong_fixture(amount: int, coins: list[int]) -> int:
    del amount, coins
    return -1


def run_scoring_fixtures(diagnostic: list[dict[str, Any]], heldout: list[dict[str, Any]]) -> list[str]:
    passed: list[str] = []

    fixture_input = {"amount": 5, "coins": [1, 2, 5]}
    expected = 4
    assert classify_completed_output(correct_fixture(**fixture_input), expected) == "PASS"
    assert classify_completed_output(deliberately_wrong_fixture(**fixture_input), expected) == "FAIL"
    assert classify_completed_output(True, 1) == "FAIL"
    passed.append("known-correct, deliberately-wrong, and bool-return fixture classification")

    no_fail = score_diagnostic(diagnostic, make_outcomes(diagnostic, lambda _i, _r: "PASS"))
    assert no_fail["k_fail"] == 0 and no_fail["C_D"] == 0.0
    assert no_fail["zero_failure_label"] == "NO OBSERVED FAILURES"
    passed.append("D64 zero-failure convention and label")

    all_fail = score_diagnostic(diagnostic, make_outcomes(diagnostic, lambda _i, _r: "FAIL"))
    assert all_fail["k_fail"] == 64 and all_fail["C_D"] == 0.125
    passed.append("D64 all-failure vector and concentration")

    def profile_a(index: int, record: dict[str, Any]) -> str:
        within = sum(1 for prior in diagnostic[:index] if prior["stratum"] == record["stratum"])
        if record["stratum"] in {"D1", "D2"} and within < 2:
            return "FAIL"
        if record["stratum"] == "D8" and within == 0:
            return "UNRESOLVED"
        return "PASS"

    def profile_b(index: int, record: dict[str, Any]) -> str:
        within = sum(1 for prior in diagnostic[:index] if prior["stratum"] == record["stratum"])
        if record["stratum"] == "D1" and within < 4:
            return "FAIL"
        if record["stratum"] == "D8" and within == 0:
            return "UNRESOLVED"
        return "PASS"

    result_a = score_diagnostic(diagnostic, make_outcomes(diagnostic, profile_a))
    result_b = score_diagnostic(diagnostic, make_outcomes(diagnostic, profile_b))
    assert (result_a["k_fail"], result_a["k_unresolved"], result_a["C_D"]) == (4, 1, 0.5)
    assert (result_b["k_fail"], result_b["k_unresolved"], result_b["C_D"]) == (4, 1, 1.0)
    assert result_a["u"] == result_b["u"] and result_a["f"] != result_b["f"]
    passed.append("D64 eight-stratum f/u arithmetic; unresolved excluded from C_D; equal-k fixture contrast")

    heldout_good = score_heldout_raw(heldout, make_outcomes(heldout, lambda _i, _r: "PASS"))
    heldout_bad = score_heldout_raw(heldout, make_outcomes(heldout, lambda _i, _r: "FAIL"))
    assert heldout_good["raw_presentations"] == 80 and heldout_good["canonical_inputs"] == 78
    assert heldout_good["pass"] == 80 and heldout_good["resolved_accuracy"] == 1.0
    assert heldout_bad["fail"] == 80 and heldout_bad["resolved_accuracy"] == 0.0
    passed.append("H80 raw-presentation correct and deliberately-wrong scoring fixtures")

    by_canonical: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for record in heldout:
        by_canonical[record["canonical_id"]].append(record)
    duplicate_groups = [group for group in by_canonical.values() if len(group) > 1]
    assert len(duplicate_groups) == 2 and all(len(group) == 2 for group in duplicate_groups)
    h6_statuses = {record["input_id"]: "PASS" for record in heldout}
    h6_statuses[duplicate_groups[0][1]["input_id"]] = "FAIL"
    h6_statuses[duplicate_groups[1][1]["input_id"]] = "UNRESOLVED"
    heldout_h6 = score_heldout_raw(
        heldout, [{"input_id": input_id, "status": status} for input_id, status in h6_statuses.items()]
    )
    assert (heldout_h6["pass"], heldout_h6["fail"], heldout_h6["unresolved"]) == (78, 1, 1)
    assert heldout_h6["h6_aggregation"].startswith("not performed")
    passed.append("H80 H6 duplicate presentations retained separately; unresolved remains explicit")

    unresolved_only = score_diagnostic(
        diagnostic, make_outcomes(diagnostic, lambda _i, _r: "UNRESOLVED")
    )
    assert unresolved_only["k_fail"] == 0 and unresolved_only["k_unresolved"] == 64
    assert unresolved_only["C_D"] == 0.0 and all(value == 8 for value in unresolved_only["u"])
    passed.append("D64 unresolved-only vector accepted without failure recoding")
    return passed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bank-zip", type=Path, default=DEFAULT_ARCHIVE)
    args = parser.parse_args()
    summary = validate_bank_archive(args.bank_zip)
    with zipfile.ZipFile(args.bank_zip) as archive:
        diagnostic = json.loads(archive.read("bank/diagnostic_bank.json"))
        heldout = json.loads(archive.read("bank/heldout_bank.json"))
    tests = run_scoring_fixtures(diagnostic, heldout)
    summary["fixture_tests"] = {"passed": len(tests), "failed": 0, "names": tests}
    source_tests = run_self_tests()
    summary["source_identity_fixture_tests"] = {
        "passed": len(source_tests),
        "failed": 0,
        "names": source_tests,
    }
    execution_tests = run_execution_status_fixtures()
    summary["raw_execution_status_fixture_tests"] = {
        "passed": len(execution_tests),
        "failed": 0,
        "names": execution_tests,
        "policy_status": "PROPOSED; NOT AN ADOPTED REV11/B1 AMENDMENT",
    }
    generation_tests = run_generation_response_fixtures()
    summary["generation_model_version_fixture_tests"] = {
        "passed": len(generation_tests),
        "failed": 0,
        "names": generation_tests,
        "network_requests": 0,
        "candidate_generation": False,
    }
    summary["scope"] = "fixture-only; no candidate generation, solver evaluation, or Y matrix"
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())