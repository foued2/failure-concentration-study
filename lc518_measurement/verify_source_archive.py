"""Independent audit of the pinned LC518 D1-D8 and H1-H8 source-bank archive.

This script reads only JSON data members from the pinned ZIP. It never imports,
loads, or executes the generator, launcher, tests, or any candidate solver code.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
import re
from pathlib import Path
import zipfile
from typing import Any, Iterable, Mapping

PINNED_ARTIFACT_ID = 13210063805
PINNED_WORKFLOW_RUN_ID = 41591572358
PINNED_ARCHIVE_SIZE = 75_523
PINNED_ARCHIVE_SHA256 = "6e6d60c1cb703ed80c1d4fc8191ad764a81b3c06517caeff9db15bf52db2bbe2"

# This is the accepted v3 B1 78-canonical-ID sorted-set digest.
EXPECTED_B1_78_CANONICAL_ID_DIGEST = "01bb0e4c8edb2c4a0678d1b6c65c4295bdaf59c9baf2436d793f25c740c3cccd"
EXPECTED_D64_CANONICAL_ID_DIGEST = "e4343480a73cba5af48c19db9fac1698a4a1970ead0d5819d9b22a9274a16e91"

EXPECTED_MEMBER_SHA256 = {
    "diagnostic_bank.json": "13f2e435552b2aa1e0ba88104300b0a1dbc4bb5f8c5061d78a01fe90fc52bc92",
    "diagnostic_bank.rejections.jsonl": "259a2d076c9e533d3f808d1197d90deae920918f03e99e7fefcb0a22c67fde7a",
    "diagnostic_oracle_outputs.json": "93eb393c0f56a7ed13a8ef4f1a29286c3aadcc6e5dc76fa59378bb0c1358214e",
    "heldout_bank.json": "b273c053e874f212f060ff23791f9be445a48203cbbde0ca1b285192093d26d6",
    "heldout_bank.rejections.jsonl": "ef420f4e56bf15f15bc3f1d9c17838fbbee48c344dbab9e2068efe70260a7d92",
    "heldout_oracle_outputs.json": "eaae81040424881cc9939e7415a8a5a0328fa870bd2a790d0b4409babd03e244",
}

EXPECTED_STRATA = {
    "H": {"H1": 12, "H2": 12, "H3": 8, "H4": 8, "H5": 10, "H6": 10, "H7": 8, "H8": 12},
    "D": {f"D{i}": 8 for i in range(1, 9)},
}
EXPECTED_RAW_COUNT = {"H": 80, "D": 64}
EXPECTED_CANONICAL_COUNT = {"H": 78, "D": 60}
EXPECTED_DUPLICATE_PAIRS = {
    "H": {"H6-P01", "H6-P02"},
    "D": {"D6-P01", "D6-P02", "D6-P03", "D6-P04"},
}
EXPECTED_H6_CANONICAL_PAIRS = {
    "H6-P01": ("C-22b6be364c68bfb475d20ac4e6111547c34188805fbee30ef94405471526fc9c", ["H057", "H058"]),
    "H6-P02": ("C-188a2a3c0b6404b5f4b11943eb68e1a6355f45a8d35cbb987f4cca6f3af61a92", ["H059", "H060"]),
}

RECORD_HASH_FIELDS = (
    "input_id",
    "amount",
    "coins",
    "canonical_id",
    "stratum",
    "rule_id",
    "rule_params",
    "int32_guard",
    "oracle_output_file_sha256",
)
RECORD_FIELDS = set(RECORD_HASH_FIELDS) | {"record_sha256"}
ORACLE_FIELDS = {"amount", "canonical_id", "coins", "oracle_answer"}


class SourceArchiveAuditError(ValueError):
    """Raised when a pinned source-bank archive fails an integrity invariant."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise SourceArchiveAuditError(message)


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _canonical_json_bytes(value: Any) -> bytes:
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")


def _canonical_id(amount: int, coins: Iterable[int]) -> str:
    payload = {"amount": amount, "coins": list(sorted(coins))}
    return "C-" + _sha256(_canonical_json_bytes(payload))


def _record_hash(record: Mapping[str, Any]) -> str:
    payload = {key: record[key] for key in RECORD_HASH_FIELDS}
    return _sha256(_canonical_json_bytes(payload))


def _combinations_1d(amount: int, coins: Iterable[int]) -> int:
    """Unbounded Coin Change II combinations, amount outer within each coin."""
    denoms = tuple(sorted(coins))
    dp = [0] * (amount + 1)
    dp[0] = 1
    for coin in denoms:
        for total in range(coin, amount + 1):
            dp[total] += dp[total - coin]
    return dp[amount]


def _combinations_2d(amount: int, coins: Iterable[int]) -> int:
    """Independent 2D recurrence for unbounded Coin Change II combinations."""
    denoms = tuple(sorted(coins))
    dp = [[0] * (amount + 1) for _ in range(len(denoms) + 1)]
    dp[0][0] = 1
    for i, coin in enumerate(denoms, start=1):
        for total in range(amount + 1):
            without_coin = dp[i - 1][total]
            with_coin = dp[i][total - coin] if total >= coin else 0
            dp[i][total] = without_coin + with_coin
    return dp[-1][amount]


def _combinations_by_count_vector(
    amount: int,
    coins: Iterable[int],
    *,
    max_search_states: int = 200_000,
) -> int | None:
    """Independent explicit enumeration of every feasible coin-count vector.

    This deliberately does not use either dynamic-programming recurrence. It is
    enabled only when the precomputed Cartesian search space is bounded.
    """
    denoms = tuple(sorted(coins, reverse=True))
    search_states = math.prod(amount // coin + 1 for coin in denoms)
    if search_states > max_search_states:
        return None

    def visit(index: int, remaining: int) -> int:
        if index == len(denoms):
            return 1 if remaining == 0 else 0
        coin = denoms[index]
        maximum_count = remaining // coin
        total = 0
        for count in range(maximum_count + 1):
            total += visit(index + 1, remaining - count * coin)
        return total

    return visit(0, amount)


def _validate_pair_groups(
    prefix: str,
    records: list[dict[str, Any]],
    groups: Mapping[str, list[dict[str, Any]]],
) -> list[dict[str, Any]]:
    expected_pairs = EXPECTED_DUPLICATE_PAIRS[prefix]
    observed_pairs: dict[str, list[dict[str, Any]]] = {}
    for canonical_id, members in groups.items():
        if len(members) == 1:
            params = members[0]["rule_params"]
            _require("pair_id" not in params and "ordering" not in params,
                     f"{members[0]['input_id']}: singleton has pair metadata")
            continue
        _require(len(members) == 2, f"{canonical_id}: repeated canonical group must contain exactly two rows")
        first, second = members
        _require(first["stratum"] == second["stratum"], f"{canonical_id}: pair strata differ")
        _require(first["amount"] == second["amount"], f"{canonical_id}: pair amounts differ")
        _require(sorted(first["coins"]) == sorted(second["coins"]), f"{canonical_id}: pair coin multisets differ")
        _require(first["coins"] != second["coins"], f"{canonical_id}: order pair is an identity permutation")
        first_params, second_params = first["rule_params"], second["rule_params"]
        pair_id = first_params.get("pair_id")
        _require(isinstance(pair_id, str) and pair_id == second_params.get("pair_id"),
                 f"{canonical_id}: pair_id metadata differs")
        _require(first_params.get("ordering") == "original" and second_params.get("ordering") == "permutation",
                 f"{canonical_id}: pair rows must be ordered original then permutation")
        _require(pair_id not in observed_pairs, f"{pair_id}: duplicate pair_id")
        observed_pairs[pair_id] = members
    _require(set(observed_pairs) == expected_pairs,
             f"{prefix}: pair IDs differ: expected {sorted(expected_pairs)}, got {sorted(observed_pairs)}")
    _require(sum(len(v) for v in observed_pairs.values()) == 2 * len(expected_pairs),
             f"{prefix}: duplicated-row count does not equal two per pair")

    if prefix == "H":
        for pair_id, (expected_cid, expected_raw_ids) in EXPECTED_H6_CANONICAL_PAIRS.items():
            members = observed_pairs[pair_id]
            _require(members[0]["canonical_id"] == expected_cid, f"{pair_id}: canonical ID mismatch")
            _require([m["input_id"] for m in members] == expected_raw_ids, f"{pair_id}: raw input ID order mismatch")
            _require(members[0]["stratum"] == "H6", f"{pair_id}: pair not in H6")

    summary = []
    for pair_id in sorted(observed_pairs):
        members = observed_pairs[pair_id]
        summary.append({
            "pair_id": pair_id,
            "canonical_id": members[0]["canonical_id"],
            "raw_input_ids": [m["input_id"] for m in members],
            "stratum": members[0]["stratum"],
            "roles": [m["rule_params"]["ordering"] for m in members],
            "same_amount": members[0]["amount"] == members[1]["amount"],
            "same_coin_multiset": sorted(members[0]["coins"]) == sorted(members[1]["coins"]),
            "distinct_orders": members[0]["coins"] != members[1]["coins"],
        })
    return summary


def _validate_rejection_sidecar(prefix: str, raw_jsonl: bytes) -> dict[str, Any]:
    """Validate the pinned rejection-attempt sidecar without treating attempts as records."""
    expected_bank = "diagnostic" if prefix == "D" else "heldout"
    allowed_reason_strata = (
        {"GCD_DIVIDES_AMOUNT": "D3", "D5_GREEDY_EQUALS_MINIMUM": "D5"}
        if prefix == "D"
        else {"H2_ORACLE_BELOW_TWO": "H2"}
    )
    rows: list[dict[str, Any]] = []
    for line_number, line in enumerate(raw_jsonl.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise SourceArchiveAuditError(
                f"{prefix} rejection sidecar line {line_number} is invalid JSON"
            ) from exc
        _require(
            isinstance(row, dict)
            and set(row) == {"attempt", "bank", "candidate_id", "reason", "stratum"},
            f"{prefix} rejection sidecar line {line_number} has an unexpected schema",
        )
        _require(row["bank"] == expected_bank,
                 f"{prefix} rejection sidecar line {line_number} names the wrong bank")
        _require(type(row["attempt"]) is int and row["attempt"] >= 1,
                 f"{prefix} rejection sidecar line {line_number} has an invalid attempt number")
        _require(
            isinstance(row["candidate_id"], str)
            and re.fullmatch(rf"{prefix}[0-9]{{3}}", row["candidate_id"]) is not None,
            f"{prefix} rejection sidecar line {line_number} has an invalid candidate_id",
        )
        expected_stratum = allowed_reason_strata.get(row["reason"])
        _require(
            expected_stratum is not None and row["stratum"] == expected_stratum,
            f"{prefix} rejection sidecar line {line_number} has an unrecognized reason/stratum pair",
        )
        rows.append(row)

    by_candidate: dict[str, list[int]] = defaultdict(list)
    for row in rows:
        by_candidate[row["candidate_id"]].append(row["attempt"])
    for candidate_id, attempts in by_candidate.items():
        _require(
            len(attempts) == len(set(attempts)),
            f"{candidate_id}: duplicate rejection attempt number",
        )
        _require(
            sorted(attempts) == list(range(1, len(attempts) + 1)),
            f"{candidate_id}: rejection attempt numbers are not contiguous from 1",
        )

    return {
        "rejection_attempt_count": len(rows),
        "unique_rejected_candidate_count": len(by_candidate),
        "reason_counts": dict(sorted(Counter(row["reason"] for row in rows).items())),
        "stratum_counts": dict(sorted(Counter(row["stratum"] for row in rows).items())),
        "attempts_contiguous_per_candidate": True,
    }


def _validate_bank(
    prefix: str,
    records: list[dict[str, Any]],
    oracle_rows: list[dict[str, Any]],
    oracle_file_sha256: str,
) -> dict[str, Any]:
    _require(len(records) == EXPECTED_RAW_COUNT[prefix],
             f"{prefix}: raw record count {len(records)} != {EXPECTED_RAW_COUNT[prefix]}")
    _require(len(oracle_rows) == EXPECTED_CANONICAL_COUNT[prefix],
             f"{prefix}: oracle row count {len(oracle_rows)} != {EXPECTED_CANONICAL_COUNT[prefix]}")

    expected_record_ids = [f"{prefix}{i:03d}" for i in range(1, EXPECTED_RAW_COUNT[prefix] + 1)]
    actual_record_ids = [r.get("input_id") for r in records]
    _require(actual_record_ids == expected_record_ids, f"{prefix}: raw input IDs/order do not match the frozen 1..N sequence")

    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    strata = Counter()
    for index, record in enumerate(records, start=1):
        _require(set(record) == RECORD_FIELDS, f"{prefix}{index:03d}: source-record fields differ from the closed schema")
        _require(type(record.get("amount")) is int and record["amount"] >= 0,
                 f"{record['input_id']}: amount must be a nonnegative exact integer")
        coins = record.get("coins")
        _require(
            isinstance(coins, list)
            and bool(coins)
            and all(type(c) is int and c > 0 for c in coins)
            and len(set(coins)) == len(coins),
            f"{record['input_id']}: coins must be nonempty, distinct, positive exact integers",
        )
        _require(record.get("canonical_id") == _canonical_id(record["amount"], coins),
                 f"{record['input_id']}: canonical ID does not hash its amount/coin payload")
        _require(record.get("stratum") in EXPECTED_STRATA[prefix],
                 f"{record['input_id']}: unknown stratum")
        _require(record.get("rule_id") == record.get("stratum"),
                 f"{record['input_id']}: rule_id differs from stratum")
        strata[record["stratum"]] += 1

        guard = record.get("int32_guard")
        _require(isinstance(guard, dict) and set(guard) == {"status", "redraws"},
                 f"{record['input_id']}: int32_guard has the wrong schema")
        _require(type(guard["redraws"]) is int and guard["redraws"] >= 0,
                 f"{record['input_id']}: invalid int32 redraw count")
        _require(guard["status"] == "accepted" and guard["redraws"] == 0,
                 f"{record['input_id']}: pinned source record is not a first-draw int32 acceptance")

        _require(record.get("oracle_output_file_sha256") == oracle_file_sha256,
                 f"{record['input_id']}: oracle-output file digest mismatch")
        _require(record.get("record_sha256") == _record_hash(record),
                 f"{record['input_id']}: raw record SHA-256 mismatch")
        groups[record["canonical_id"]].append(record)

    _require(dict(sorted(strata.items())) == EXPECTED_STRATA[prefix],
             f"{prefix}: stratum quotas differ: {dict(sorted(strata.items()))}")
    _require(len(groups) == EXPECTED_CANONICAL_COUNT[prefix],
             f"{prefix}: canonical identity count mismatch")

    pair_summary = _validate_pair_groups(prefix, records, groups)
    first_occurrence_ids = list(groups.keys())
    oracle_ids = [row.get("canonical_id") for row in oracle_rows]
    _require(oracle_ids == first_occurrence_ids,
             f"{prefix}: oracle rows do not match the unique canonical first-occurrence order")
    _require(len(set(oracle_ids)) == len(oracle_ids),
             f"{prefix}: oracle canonical IDs are duplicated")

    one_d_answers = []
    two_d_answers = []
    explicit_answers = []
    for oracle in oracle_rows:
        _require(set(oracle) == ORACLE_FIELDS, f"{prefix}: oracle row has unexpected/missing fields")
        cid = oracle["canonical_id"]
        raw = groups[cid][0]
        _require(oracle["amount"] == raw["amount"], f"{cid}: oracle amount does not match bank input")
        _require(oracle["coins"] == sorted(raw["coins"]), f"{cid}: oracle coin payload is not canonical")
        _require(type(oracle["oracle_answer"]) is int and oracle["oracle_answer"] >= 0,
                 f"{cid}: oracle answer must be a nonnegative exact integer")
        one_d = _combinations_1d(oracle["amount"], oracle["coins"])
        two_d = _combinations_2d(oracle["amount"], oracle["coins"])
        _require(one_d == two_d, f"{cid}: independent 1D/2D oracle implementations disagree")
        _require(one_d == oracle["oracle_answer"], f"{cid}: stored oracle answer differs from both DP implementations")
        explicit = _combinations_by_count_vector(oracle["amount"], oracle["coins"])
        if explicit is not None:
            _require(
                explicit == oracle["oracle_answer"],
                f"{cid}: stored oracle answer differs from explicit coin-count-vector enumeration",
            )
            explicit_answers.append(explicit)
        one_d_answers.append(one_d)
        two_d_answers.append(two_d)

    sorted_id_digest = _sha256(("\n".join(sorted(groups)) + "\n").encode("utf-8"))
    if prefix == "H":
        _require(sorted_id_digest == EXPECTED_B1_78_CANONICAL_ID_DIGEST,
                 "H bank canonical-ID set does not match the adopted B1 v3 78-ID set")
    else:
        _require(sorted_id_digest == EXPECTED_D64_CANONICAL_ID_DIGEST,
                 "D bank canonical-ID set does not match its pinned D64 identity set")

    return {
        "raw_record_count": len(records),
        "canonical_identity_count": len(groups),
        "oracle_row_count": len(oracle_rows),
        "stratum_raw_record_counts": dict(sorted(strata.items())),
        "sorted_canonical_id_sha256": sorted_id_digest,
        "raw_record_sha256_all_match": True,
        "canonical_id_recomputation_all_match": True,
        "oracle_join_is_exact_and_first_occurrence_ordered": True,
        "oracle_1d_dp_matches_all_rows": len(one_d_answers) == len(oracle_rows),
        "oracle_2d_dp_matches_all_rows": len(two_d_answers) == len(oracle_rows),
        "independent_dp_methods_agree": True,
        "explicit_count_vector_enumeration_matches_subset": True,
        "explicit_count_vector_enumeration_row_count": len(explicit_answers),
        "duplicate_pairs": pair_summary,
    }


def _crosscheck_b1_manifest(
    manifest: Mapping[str, Any],
    heldout_records: list[dict[str, Any]],
    heldout_oracle_rows: list[dict[str, Any]],
) -> dict[str, Any]:
    """Tie every B1 v3 canonical row to its raw source records and oracle row."""
    _require(
        manifest.get("status") == "IDENTITY RECONSTRUCTION VERIFIED; H6 PRIMARY OUTCOME RULE NOT DECIDED",
        "B1 identity manifest is not in the expected H6-unselected state",
    )
    manifest_rows = manifest.get("rows")
    _require(isinstance(manifest_rows, list) and len(manifest_rows) == 78,
             "B1 manifest must have exactly 78 rows")
    manifest_by_id = {
        row.get("canonical_id"): row
        for row in manifest_rows if isinstance(row, Mapping)
    }
    _require(len(manifest_by_id) == 78 and None not in manifest_by_id,
             "B1 manifest canonical IDs are missing or duplicated")

    source_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    raw_position_by_id: dict[str, int] = {}
    for position, raw in enumerate(heldout_records, start=1):
        source_groups[raw["canonical_id"]].append(raw)
        raw_position_by_id[raw["input_id"]] = position
    _require(set(manifest_by_id) == set(source_groups),
             "B1 manifest canonical-ID set differs from the pinned held-out source bank")

    oracle_position_by_id = {
        row["canonical_id"]: index
        for index, row in enumerate(heldout_oracle_rows, start=1)
    }
    oracle_by_id = {row["canonical_id"]: row for row in heldout_oracle_rows}
    expected_hash_rule = (
        'C- + SHA256(UTF-8(json.dumps({"amount": amount, "coins": sorted(coins)}, '
        'sort_keys=True, separators=(",", ":"), ensure_ascii=False)))'
    )
    reporting_indices: list[int] = []
    verified_oracle_records: dict[str, dict[str, Any]] = {}
    for ordinal, canonical_id in enumerate(source_groups, start=1):
        source_rows = source_groups[canonical_id]
        manifest_row = manifest_by_id[canonical_id]
        first = source_rows[0]
        raw_ids = [row["input_id"] for row in source_rows]
        raw_hashes = [row["record_sha256"] for row in source_rows]
        raw_positions = [raw_position_by_id[raw_id] for raw_id in raw_ids]
        raw_roles = [
            row["rule_params"].get("ordering", "singleton")
            for row in source_rows
        ]
        pair_ids = (
            [source_rows[0]["rule_params"]["pair_id"]]
            if len(source_rows) == 2 else []
        )
        coins_sorted = sorted(first["coins"])
        canonical_payload = {"amount": first["amount"], "coins": coins_sorted}
        canonical_compact_json = _canonical_json_bytes(canonical_payload).decode("utf-8")
        canonical_payload_sha256 = _sha256(canonical_compact_json.encode("utf-8"))
        oracle_position = oracle_position_by_id[canonical_id]
        oracle = oracle_by_id[canonical_id]

        comparisons = {
            "canonical_payload": manifest_row.get("canonical_payload") == canonical_payload,
            "canonical_payload_compact_json": manifest_row.get("canonical_payload_compact_json") == canonical_compact_json,
            "canonical_payload_sha256": manifest_row.get("canonical_payload_sha256") == canonical_payload_sha256,
            "canonical_id_hash_rule": manifest_row.get("canonical_id_hash_rule") == expected_hash_rule,
            "canonical_ordinal": manifest_row.get("bank_first_canonical_ordinal_1based") == ordinal,
            "first_raw_position": manifest_row.get("bank_first_raw_array_position_1based") == min(raw_positions),
            "raw_positions": manifest_row.get("raw_bank_array_positions_1based") == raw_positions,
            "raw_ids": manifest_row.get("raw_input_ids") == raw_ids,
            "raw_roles": manifest_row.get("raw_ordering_roles") == raw_roles,
            "raw_hashes": manifest_row.get("raw_record_sha256s") == raw_hashes,
            "raw_row_count": manifest_row.get("raw_row_count") == len(source_rows),
            "pair_ids": manifest_row.get("pair_ids") == pair_ids,
            "stratum": manifest_row.get("stratum") == first["stratum"],
            "rule_id": manifest_row.get("rule_id") == first["rule_id"],
            "amount": manifest_row.get("amount") == first["amount"],
            "coins_sorted": manifest_row.get("coins_sorted") == coins_sorted,
            "oracle_position": manifest_row.get("oracle_array_position_1based") == oracle_position,
            "oracle_answer": manifest_row.get("oracle_answer_integer") == oracle["oracle_answer"],
            "oracle_not_binary_label": manifest_row.get("oracle_answer_is_binary_label") is False,
        }
        failed = [name for name, matched in comparisons.items() if not matched]
        _require(not failed,
                 f"{canonical_id}: B1 manifest/source/oracle join mismatch in {failed}")

        reporting_index = manifest_row.get("B1_identity_reporting_index")
        _require(type(reporting_index) is int and 1 <= reporting_index <= 78,
                 f"{canonical_id}: invalid B1 identity reporting index")
        reporting_indices.append(reporting_index)
        verified_oracle_records[canonical_id] = {
            "canonical_id": canonical_id,
            "answer": oracle["oracle_answer"],
            "source_input_ids": raw_ids,
            "source_record_sha256s": raw_hashes,
            "canonical_payload_sha256": canonical_payload_sha256,
            "oracle_record_sha256": _sha256(_canonical_json_bytes(oracle)),
        }

    _require(set(reporting_indices) == set(range(1, 79)) and len(set(reporting_indices)) == 78,
             "B1 identity reporting indices must cover 1..78 exactly once")

    counts = manifest.get("counts", {})
    _require(
        isinstance(counts, Mapping)
        and counts.get("raw_bank_records") == 80
        and counts.get("unique_raw_input_ids") == 80
        and counts.get("canonical_ids") == 78
        and counts.get("oracle_rows") == 78
        and counts.get("canonical_groups_singleton") == 76
        and counts.get("canonical_groups_pair") == 2,
        "B1 manifest summary counts differ from the pinned source archive",
    )
    source_archive = manifest.get("source_archive")
    _require(
        isinstance(source_archive, Mapping)
        and source_archive.get("size_bytes") == PINNED_ARCHIVE_SIZE
        and source_archive.get("sha256") == PINNED_ARCHIVE_SHA256
        and source_archive.get("artifact_sha256") == PINNED_ARCHIVE_SHA256
        and str(source_archive.get("github_actions_run")) == str(PINNED_WORKFLOW_RUN_ID)
        and str(source_archive.get("github_artifact_id")) == str(PINNED_ARTIFACT_ID),
        "B1 manifest source-archive identity differs from the pinned GitHub artifact",
    )
    h6_status = manifest.get("h6_measurement_status")
    _require(
        isinstance(h6_status, Mapping)
        and h6_status.get("status") == "OWNER DECISION REQUIRED / NOT SELECTED",
        "B1 manifest no longer records H6 as unselected",
    )
    h6_pair_records = h6_status.get("pairs")
    _require(isinstance(h6_pair_records, list) and len(h6_pair_records) == 2,
             "B1 manifest must contain exactly two H6 pair metadata rows")
    for pair_record in h6_pair_records:
        pair_id = pair_record.get("pair_id")
        _require(pair_id in EXPECTED_H6_CANONICAL_PAIRS,
                 f"Unexpected H6 pair metadata ID: {pair_id!r}")
        expected_canonical_id = EXPECTED_H6_CANONICAL_PAIRS[pair_id][0]
        source_pair = source_groups[expected_canonical_id]
        expected_orders = [raw["coins"] for raw in source_pair]
        expected_raw_ids = [raw["input_id"] for raw in source_pair]
        _require(pair_record.get("canonical_id") == expected_canonical_id,
                 f"{pair_id}: H6 metadata canonical ID differs from source bank")
        _require(pair_record.get("raw_input_ids") == expected_raw_ids,
                 f"{pair_id}: H6 metadata raw input IDs differ from source bank")
        _require(pair_record.get("roles") == ["original", "permutation"],
                 f"{pair_id}: H6 metadata roles differ from source order")
        _require(pair_record.get("amount") == source_pair[0]["amount"],
                 f"{pair_id}: H6 metadata amount differs from source bank")
        _require(pair_record.get("coins_sorted") == sorted(source_pair[0]["coins"]),
                 f"{pair_id}: H6 metadata coin multiset differs from source bank")
        _require(pair_record.get("raw_orders") == expected_orders,
                 f"{pair_id}: H6 metadata raw-order arrays differ from source bank")
    return {
        "status": "PASS",
        "manifest_canonical_rows": 78,
        "raw_presentation_joins": 80,
        "raw_record_hashes_matched": 80,
        "oracle_rows_joined": 78,
        "canonical_payloads_recomputed": 78,
        "identity_reporting_indices_unique": 78,
        "h6_outcome_selection": "NOT SELECTED",
        "all_canonical_rows_joined_to_raw_and_oracle": True,
        "verified_oracle_records": verified_oracle_records,
    }


def verify_source_archive(
    archive_path: str | Path,
    manifest_path: str | Path | None = None,
) -> dict[str, Any]:
    path = Path(archive_path)
    if manifest_path is None:
        manifest_path = (
            Path(__file__).resolve().parents[1]
            / "reviews" / "analytical-validity-2026-11-18"
            / "B1_78_CANONICAL_ID_MANIFEST_2026-11-21_v3.json"
        )
    manifest_file = Path(manifest_path)
    manifest_raw = manifest_file.read_bytes()
    manifest_sha256 = _sha256(manifest_raw)
    manifest = json.loads(manifest_raw.decode("utf-8"))
    raw_zip = path.read_bytes()
    actual_zip_sha = _sha256(raw_zip)
    _require(len(raw_zip) == PINNED_ARCHIVE_SIZE, f"archive size {len(raw_zip)} != pinned {PINNED_ARCHIVE_SIZE}")
    _require(actual_zip_sha == PINNED_ARCHIVE_SHA256,
             f"archive SHA-256 {actual_zip_sha} != pinned artifact digest")

    with zipfile.ZipFile(path, "r") as archive:
        names = set(archive.namelist())
        required_names = {
            "bank/canonical_disjointness_report.json",
            "bank/diagnostic_bank.json",
            "bank/diagnostic_bank.rejections.jsonl",
            "bank/diagnostic_oracle_outputs.json",
            "bank/heldout_bank.json",
            "bank/heldout_bank.rejections.jsonl",
            "bank/heldout_oracle_outputs.json",
        }
        _require(required_names.issubset(names), "archive is missing one or more required bank/oracle members")

        member_hashes = {}
        for filename, expected in EXPECTED_MEMBER_SHA256.items():
            member_name = f"bank/{filename}"
            member_raw = archive.read(member_name)
            actual = _sha256(member_raw)
            _require(actual == expected, f"{filename}: member SHA-256 mismatch")
            member_hashes[filename] = actual

        heldout_raw = archive.read("bank/heldout_bank.json")
        heldout_oracle_raw = archive.read("bank/heldout_oracle_outputs.json")
        heldout_rejections_raw = archive.read("bank/heldout_bank.rejections.jsonl")
        diagnostic_raw = archive.read("bank/diagnostic_bank.json")
        diagnostic_oracle_raw = archive.read("bank/diagnostic_oracle_outputs.json")
        diagnostic_rejections_raw = archive.read("bank/diagnostic_bank.rejections.jsonl")
        report = json.loads(archive.read("bank/canonical_disjointness_report.json"))
        heldout = json.loads(heldout_raw)
        heldout_oracle = json.loads(heldout_oracle_raw)
        diagnostic = json.loads(diagnostic_raw)
        diagnostic_oracle = json.loads(diagnostic_oracle_raw)

        heldout_result = _validate_bank(
            "H", heldout, heldout_oracle, _sha256(heldout_oracle_raw)
        )
        diagnostic_result = _validate_bank(
            "D", diagnostic, diagnostic_oracle, _sha256(diagnostic_oracle_raw)
        )
        manifest_result = _crosscheck_b1_manifest(manifest, heldout, heldout_oracle)
        heldout_rejections = _validate_rejection_sidecar("H", heldout_rejections_raw)
        diagnostic_rejections = _validate_rejection_sidecar("D", diagnostic_rejections_raw)

        heldout_ids = {r["canonical_id"] for r in heldout}
        diagnostic_ids = {r["canonical_id"] for r in diagnostic}
        overlap = sorted(heldout_ids & diagnostic_ids)
        _require(not overlap, f"D/H canonical overlap is nonempty: {overlap}")
        _require(report.get("status") == "PASS", "canonical disjointness report does not say PASS")
        _require(report.get("intersection") == [], "canonical disjointness report lists an intersection")
        _require(report.get("heldout_record_count") == 80, "disjointness report held-out raw count mismatch")
        _require(report.get("heldout_unique_canonical_count") == 78, "disjointness report held-out canonical count mismatch")
        _require(report.get("diagnostic_record_count") == 64, "disjointness report diagnostic raw count mismatch")
        _require(report.get("diagnostic_unique_canonical_count") == 60, "disjointness report diagnostic canonical count mismatch")

    verified_oracle_mapping_base = {
        "schema": "LC518_VERIFIED_ORACLE_MAPPING_V1",
        "manifest_sha256": manifest_sha256,
        "archive_sha256": actual_zip_sha,
        "oracle_member_sha256": member_hashes["heldout_oracle_outputs.json"],
        "records": manifest_result["verified_oracle_records"],
    }
    verified_oracle_mapping = {
        **verified_oracle_mapping_base,
        "mapping_sha256": _sha256(_canonical_json_bytes(verified_oracle_mapping_base)),
    }

    return {
        "status": "PASS",
        "verified_oracle_mapping": verified_oracle_mapping,
        "archive": {
            "artifact_id": PINNED_ARTIFACT_ID,
            "workflow_run_id": PINNED_WORKFLOW_RUN_ID,
            "size_bytes": len(raw_zip),
            "sha256": actual_zip_sha,
        },
        "member_sha256": member_hashes,
        "heldout_bank": heldout_result,
        "diagnostic_bank": diagnostic_result,
        "b1_manifest_crosscheck": manifest_result,
        "heldout_rejections": heldout_rejections,
        "diagnostic_rejections": diagnostic_rejections,
        "cross_bank": {
            "canonical_overlap_count": len(overlap),
            "canonical_overlap": overlap,
            "disjointness_report_status": report["status"],
        },
        "scope": {
            "candidate_code_executed": False,
            "solver_outcomes_consulted": False,
            "Y_matrix_created": False,
            "scientific_inference_performed": False,
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="path to the pinned GitHub Actions source archive ZIP")
    parser.add_argument(
        "--manifest",
        type=Path,
        default=(
            Path(__file__).resolve().parents[1]
            / "reviews" / "analytical-validity-2026-11-18"
            / "B1_78_CANONICAL_ID_MANIFEST_2026-11-21_v3.json"
        ),
        help="B1 v3 canonical identity manifest to cross-check against the held-out source bank",
    )
    args = parser.parse_args(argv)
    try:
        report = verify_source_archive(args.archive, args.manifest)
    except (OSError, zipfile.BadZipFile, KeyError, json.JSONDecodeError, SourceArchiveAuditError) as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}, indent=2, sort_keys=True))
        return 1
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
