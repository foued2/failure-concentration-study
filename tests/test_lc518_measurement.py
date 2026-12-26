from __future__ import annotations

from fractions import Fraction
from itertools import product
import random
import copy
import json
import math
import hashlib
from pathlib import Path
import unittest

from lc518_measurement.concentration import (
    ConcentrationInputError,
    apply_allocation,
    concentration_envelope,
    observed_concentration,
)
from lc518_measurement.support import (
    SupportInputError,
    VersionDiagnostics,
    audit_b1_support,
)
from lc518_measurement.outcomes import (
    FAIL,
    NOT_OBSERVED,
    PASS,
    UNRESOLVED,
    _manifest_roster,
    _resource_pass_evidence_issues,
    classify_verified_exact_int_return,
    validate_status_record,
    validate_y_coverage,
)
from lc518_measurement.verify_source_archive import (
    SourceArchiveAuditError,
    _validate_rejection_sidecar,
)


def brute_bounds(f, u):
    values = []
    for x in product(*(range(ui + 1) for ui in u)):
        value = apply_allocation(f, x)
        if value is not None:
            values.append((value, x))
    if not values:
        return None
    return min(v for v, _ in values), max(v for v, _ in values)


def row(version, parent, f, u=(0,) * 8, q="Q1", z="Z1"):
    return VersionDiagnostics(version, parent, q, z, tuple(f), tuple(u))


def valid_result_evidence(return_value=3, oracle_value=3, return_type_identity="CPYTHON_BUILTIN_INT"):
    return {
        "receipt_sha256": "a" * 64,
        "worker_envelope_sha256": "b" * 64,
        "oracle_sha256": "c" * 64,
        "source_sha256": "d" * 64,
        "input_sha256": "e" * 64,
        "runtime_build_sha256": "f" * 64,
        "adapter_build_sha256": "1" * 64,
        "worker_build_sha256": "2" * 64,
        "candidate_child_process_instance": "candidate-child-001",
        "candidate_job_object_instance": "candidate-job-001",
        "terminal_attempt_id": "attempt-001",
        "execution_boundary_id": "boundary-001",
        "return_type_identity": return_type_identity,
        "return_value": return_value,
        "oracle_value": oracle_value,
        "candidate_execution_returned": True,
        "child_exit_state": "NORMAL",
        "protected_boundary_coverage_complete": True,
        "boundary_coverage_sha256": "d" * 64,
        "stdout_capture_complete": True,
        "stderr_capture_complete": True,
        "writer_handle_audit_complete": True,
        "memory_evidence_disposition": "VERIFIED_NO_MEMORY_BUDGET_BREACH",
    }


def fixture_manifest():
    rows = []
    for i in range(78):
        pair_ids = ["H6-P01"] if i == 76 else (["H6-P02"] if i == 77 else [])
        raw_input_ids = (
            ["H057", "H058"] if i == 76
            else (["H059", "H060"] if i == 77 else [f"H{i+1:03d}"])
        )
        rows.append({
            "canonical_id": f"C-{i:064x}",
            "raw_input_ids": raw_input_ids,
            "pair_ids": pair_ids,
            "stratum": "H6" if pair_ids else "H1",
            "oracle_answer_integer": 3,
            "oracle_answer_is_binary_label": False,
        })
    return {"rows": rows}


class ConcentrationTests(unittest.TestCase):
    def test_observed_exact_and_zero_convention(self):
        self.assertEqual(observed_concentration([3, 1, 0, 0, 0, 0, 0, 0]), Fraction(3, 4))
        self.assertIsNone(observed_concentration([0] * 8))

    def test_exact_type_and_shape_validation(self):
        with self.assertRaises(ConcentrationInputError):
            observed_concentration([True] + [0] * 7)
        with self.assertRaises(ConcentrationInputError):
            observed_concentration([0] * 7)
        with self.assertRaises(ConcentrationInputError):
            observed_concentration(None)
        with self.assertRaises(ConcentrationInputError):
            observed_concentration({0, 1, 2, 3, 4, 5, 6, 7})

    def test_envelope_matches_full_cartesian_oracle_on_small_grids(self):
        cases = [
            ((0,) * 8, (1,) * 8),
            ((2, 0, 1, 0, 0, 0, 0, 0), (1, 2, 0, 0, 0, 0, 0, 0)),
            ((1, 1, 0, 0, 0, 0, 0, 0), (2, 1, 1, 0, 0, 0, 0, 0)),
            ((0, 3, 0, 0, 0, 0, 0, 0), (0, 0, 2, 1, 0, 0, 0, 0)),
            ((1, 0, 0, 0, 0, 0, 0, 0), (0, 2, 2, 0, 0, 0, 0, 0)),
        ]
        for f, u in cases:
            expected = brute_bounds(f, u)
            got = concentration_envelope(f, u)
            if expected is None:
                self.assertIsNone(got)
            else:
                self.assertIsNotNone(got)
                self.assertEqual((got.lower, got.upper), expected)
                self.assertEqual(apply_allocation(f, got.lower_witness), got.lower)
                self.assertEqual(apply_allocation(f, got.upper_witness), got.upper)

    def test_envelope_exhaustive_two_strata_full_capacity(self):
        # Every feasible (f,u) pair in one 8-record stratum has f+u<=8:
        # 45 pairs per stratum, hence 45^2=2,025 two-active-stratum vectors.
        # The oracle checks every possible unresolved allocation for each vector.
        one_stratum_states = [
            (failure_count, unresolved_count)
            for failure_count in range(9)
            for unresolved_count in range(9 - failure_count)
        ]
        self.assertEqual(len(one_stratum_states), 45)
        for (f1, u1), (f2, u2) in product(one_stratum_states, repeat=2):
            f = (f1, f2, 0, 0, 0, 0, 0, 0)
            u = (u1, u2, 0, 0, 0, 0, 0, 0)
            expected = brute_bounds(f, u)
            got = concentration_envelope(f, u)
            if expected is None:
                self.assertIsNone(got)
            else:
                self.assertIsNotNone(got)
                self.assertEqual((got.lower, got.upper), expected, (f, u))
                self.assertEqual(apply_allocation(f, got.lower_witness), got.lower)
                self.assertEqual(apply_allocation(f, got.upper_witness), got.upper)

    def test_envelope_matches_full_eight_stratum_brute_force_randomized(self):
        # Each case checks the analytic envelope against every unresolved
        # allocation across all eight strata. Failure/unresolved totals may
        # reach the full eight-record capacity in any stratum.
        rng = random.Random(20261225)
        checked = 0
        while checked < 200:
            f = tuple(rng.randint(0, 8) for _ in range(8))
            u = tuple(rng.randint(0, min(3, 8 - fi)) for fi in f)
            if math.prod(ui + 1 for ui in u) > 16000:
                continue
            expected = brute_bounds(f, u)
            got = concentration_envelope(f, u)
            if expected is None:
                self.assertIsNone(got)
            else:
                self.assertIsNotNone(got)
                self.assertEqual((got.lower, got.upper), expected, (f, u))
                self.assertEqual(apply_allocation(f, got.lower_witness), got.lower)
                self.assertEqual(apply_allocation(f, got.upper_witness), got.upper)
            checked += 1

    def test_stratum_capacity_and_joint_failure_unresolved_capacity(self):
        with self.assertRaises(ConcentrationInputError):
            observed_concentration([9, 0, 0, 0, 0, 0, 0, 0])
        with self.assertRaises(ConcentrationInputError):
            concentration_envelope([8, 0, 0, 0, 0, 0, 0, 0], [1, 0, 0, 0, 0, 0, 0, 0])

    def test_envelope_none_when_no_possible_failure(self):
        self.assertIsNone(concentration_envelope([0] * 8, [0] * 8))

    def test_zero_failure_resolution_is_exposed_as_undefined(self):
        envelope = concentration_envelope([0] * 8, [1] * 8)
        self.assertIsNotNone(envelope)
        self.assertTrue(envelope.zero_failure_possible)
        self.assertEqual((envelope.lower, envelope.upper), (Fraction(1, 8), Fraction(1, 1)))
        self.assertIsNone(apply_allocation([0] * 8, [0] * 8))

    def test_explicit_allocation_cannot_exceed_stratum_capacity(self):
        with self.assertRaises(ConcentrationInputError):
            apply_allocation([8, 0, 0, 0, 0, 0, 0, 0], [1, 0, 0, 0, 0, 0, 0, 0])


class SupportTests(unittest.TestCase):
    @staticmethod
    def design_rows():
        full = (2, 0, 0, 0, 0, 0, 0, 0)   # k=2, C_D=1
        split = (1, 1, 0, 0, 0, 0, 0, 0)  # k=2, C_D=1/2
        return [
            row("v1", "P1", full), row("v2", "P2", full),
            row("v3", "P3", split), row("v4", "P4", split),
        ]

    def test_b1_cell_and_lopo_estimability(self):
        audit = audit_b1_support(self.design_rows())
        self.assertEqual(len(audit.cells), 1)
        self.assertTrue(audit.cells[0].eligible)
        self.assertEqual((audit.cells[0].parent_count, audit.cells[0].concentration_count), (4, 2))
        self.assertEqual(audit.scored_parent_ids, ("P1", "P2", "P3", "P4"))
        self.assertTrue(all(fold.scored for fold in audit.folds))
        self.assertTrue(all(fc.estimable for fold in audit.folds for fc in fold.fold_cells))

    def test_exclusion_when_held_out_parent_removes_within_train_variation(self):
        f1 = (2, 0, 0, 0, 0, 0, 0, 0)
        f2 = (1, 1, 0, 0, 0, 0, 0, 0)
        audit = audit_b1_support([
            row("a", "P1", f1), row("b", "P2", f2), row("c", "P3", f2)
        ])
        by_parent = {fold.held_out_parent: fold for fold in audit.folds}
        self.assertFalse(by_parent["P1"].scored)
        self.assertIn("FEWER_THAN_2_TRAINING_C_D_VALUES", by_parent["P1"].fold_cells[0].reasons)
        self.assertEqual(by_parent["P1"].test_version_ids, ())

    def test_full_population_support_failures(self):
        same = (2, 0, 0, 0, 0, 0, 0, 0)
        audit = audit_b1_support([row("a", "P1", same), row("b", "P2", same)])
        self.assertFalse(audit.cells[0].eligible)
        self.assertIn("FEWER_THAN_3_DISTINCT_PARENTS", audit.cells[0].reasons)
        self.assertIn("FEWER_THAN_2_DISTINCT_C_D_VALUES", audit.cells[0].reasons)

    def test_audit_key_excludes_support_magnitudes_but_tracks_decisions(self):
        rows = [
            row("v1", "P1", (4, 0, 0, 0, 0, 0, 0, 0)),
            row("v2", "P2", (4, 0, 0, 0, 0, 0, 0, 0)),
            row("v3", "P3", (2, 2, 0, 0, 0, 0, 0, 0)),
            row("v4", "P4", (2, 2, 0, 0, 0, 0, 0, 0)),
        ]
        changed_dispersion = [
            row("v1", "P1", (4, 0, 0, 0, 0, 0, 0, 0)),
            row("v2", "P2", (4, 0, 0, 0, 0, 0, 0, 0)),
            row("v3", "P3", (3, 1, 0, 0, 0, 0, 0, 0)),
            row("v4", "P4", (3, 1, 0, 0, 0, 0, 0, 0)),
        ]
        first = audit_b1_support(rows)
        second = audit_b1_support(changed_dispersion)
        self.assertNotEqual(
            first.folds[0].fold_cells[0].within_cell_sum_squares,
            second.folds[0].fold_cells[0].within_cell_sum_squares,
        )
        self.assertEqual(first.audit_key, second.audit_key)
        self.assertEqual(first.audit_key_sha256, second.audit_key_sha256)

    def test_mapping_rejects_outcome_fields(self):
        with self.assertRaises(SupportInputError):
            VersionDiagnostics.from_mapping({
                "version_id": "v", "parent_id": "p", "q_id": "q", "z_id": "z",
                "failures": [0] * 8, "unresolved": [0] * 8, "Y": 1,
            })

    def test_support_rows_reject_impossible_per_stratum_counts(self):
        with self.assertRaises(SupportInputError):
            row("v", "P", (8, 0, 0, 0, 0, 0, 0, 0), (1, 0, 0, 0, 0, 0, 0, 0))


class OutcomeTests(unittest.TestCase):
    def test_exact_int_return_contract_rejects_bool_and_non_int(self):
        self.assertEqual(
            classify_verified_exact_int_return(3, 3, trusted_receipt_prevalidated=True)["status"],
            PASS,
        )
        self.assertEqual(
            classify_verified_exact_int_return(4, 3, trusted_receipt_prevalidated=True)["cause_code"],
            "WRONG_RESULT",
        )
        self.assertEqual(
            classify_verified_exact_int_return(True, 1, trusted_receipt_prevalidated=True)["cause_code"],
            "INVALID_RETURN_TYPE",
        )
        with self.assertRaisesRegex(ValueError, "UNVERIFIED_RECEIPT"):
            classify_verified_exact_int_return(3, 3, trusted_receipt_prevalidated=False)

    def test_status_mapping_and_unresolved_restriction(self):
        provenance = {
            "attempt_ledger_sha256": "a" * 64, "attempt_count": 1, "attempt_limit": 2,
        }
        good_pass = {
            **provenance, "version_id": "v", "canonical_id": "c",
            "status": PASS, "y_value": 1,
            "result_evidence": valid_result_evidence(),
        }
        self.assertIn("RESOURCE_PROFILE_ID_MISSING", {x.code for x in validate_status_record(good_pass)})
        bad_unresolved = {
            **provenance, "version_id": "v", "canonical_id": "c",
            "status": UNRESOLVED, "cause_code": "ARBITRARY_REASON", "y_value": None,
            "adjudication_evidence_sha256": "a" * 64,
        }
        self.assertIn(
            "UNRESOLVED_CAUSE_NOT_PERMITTED",
            {x.code for x in validate_status_record(bad_unresolved)},
        )
        infra = {"version_id": "v", "canonical_id": "c", "status": "INFRASTRUCTURE_FAILURE"}
        self.assertIn("INVALID_CANONICAL_STATUS", {x.code for x in validate_status_record(infra)})

    def test_unresolved_requires_two_prepinned_conflicting_oracle_records(self):
        record = {
            "version_id": "v", "canonical_id": "c", "status": UNRESOLVED,
            "cause_code": "SUPERVISOR_ADJUDICATION_AMBIGUITY", "y_value": None,
            "attempt_ledger_sha256": "a" * 64, "attempt_count": 1, "attempt_limit": 1,
            "adjudication_evidence_sha256": "b" * 64,
            "result_evidence": valid_result_evidence(return_value=3, oracle_value=3),
            "oracle_conflict_evidence": {
                "canonical_id": "c",
                "pre_pinned_before_execution": True,
                "adjudication_record_sha256": "c" * 64,
                "oracle_records": [
                    {
                        "source_id": "oracle-A", "canonical_id": "c",
                        "answer_value": 3, "oracle_sha256": "d" * 64,
                        "pre_pinned_before_execution": True,
                    },
                    {
                        "source_id": "oracle-B", "canonical_id": "c",
                        "answer_value": 4, "oracle_sha256": "e" * 64,
                        "pre_pinned_before_execution": True,
                    },
                ],
            },
        }
        self.assertEqual(validate_status_record(record), ())
        record["oracle_conflict_evidence"]["oracle_records"][1]["answer_value"] = 3
        self.assertIn(
            "ORACLE_CONFLICT_ANSWERS_NOT_CONFLICTING",
            {x.code for x in validate_status_record(record)},
        )
        record["oracle_conflict_evidence"]["oracle_records"][1]["answer_value"] = 4
        record["result_evidence"] = valid_result_evidence(return_value=9, oracle_value=3)
        self.assertIn(
            "ORACLE_CONFLICT_CANDIDATE_VALUE_MATCHES_NEITHER_ORACLE",
            {x.code for x in validate_status_record(record)},
        )

    def test_pass_requires_exact_result_and_complete_boundary_capture(self):
        provenance = {
            "version_id": "v", "canonical_id": "c", "status": PASS,
            "y_value": 1, "cause_code": None,
            "attempt_ledger_sha256": "a" * 64, "attempt_count": 1, "attempt_limit": 2,
        }
        valid = {**provenance, "result_evidence": valid_result_evidence()}
        self.assertIn("RESOURCE_PROFILE_ID_MISSING", {x.code for x in validate_status_record(valid)})

        missing_identity = {
            **provenance,
            "result_evidence": {
                **valid_result_evidence(),
                "source_sha256": "invalid",
            },
        }
        self.assertIn(
            "RESULT_EVIDENCE_SOURCE_SHA256_INVALID",
            {x.code for x in validate_status_record(missing_identity)},
        )

        missing_boundary = {
            **provenance,
            "result_evidence": {
                **valid_result_evidence(),
                "writer_handle_audit_complete": False,
            },
        }
        self.assertIn(
            "WRITER_HANDLE_AUDIT_COMPLETE_NOT_COMPLETE",
            {x.code for x in validate_status_record(missing_boundary)},
        )

        incorrect_value = {
            **provenance,
            "result_evidence": valid_result_evidence(return_value=4, oracle_value=3),
        }
        self.assertIn(
            "PASS_RETURN_DOES_NOT_MATCH_ORACLE",
            {x.code for x in validate_status_record(incorrect_value)},
        )

    def test_synthetic_resource_profile_packet_is_structurally_checked_but_not_production_adopted(self):
        profile = {
            "profile_kind": "SYNTHETIC_TEST_ONLY",
            "limits": {
                "T_WALL": {"threshold": 1000, "units": "milliseconds"},
                "B_OUTPUT": {"threshold": 2048, "units": "bytes"},
                "M_NOTICE": {"threshold": 1024, "units": "bytes"},
            },
        }
        profile_bytes = json.dumps(
            profile, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False,
        ).encode("utf-8")
        profile_sha256 = hashlib.sha256(profile_bytes).hexdigest()
        interval = {"start_monotonic_ns": 100, "end_monotonic_ns": 200}
        digest = "a" * 64
        memory_closeout = {
            "pid_reporting_exception_closure": {
                "complete": True, "route": "PATH_A", "evidence_sha256": digest,
                "all_descendant_creation_routes_covered": True,
                "candidate_work_blocked_until_pid_registration": True,
            },
            "monitoring_continuity": {
                "complete": True, "evidence_sha256": digest,
                "initialized_before_candidate_start": True,
                "continuously_healthy_through_termination": True,
                "correct_job_object_correlation": True, "continuity_complete": True,
                "interval_start_ns": 100, "interval_end_ns": 200,
            },
            "full_interval_detector_coverage": {
                "complete": True, "evidence_sha256": digest,
                "full_interval_covered": True, "transient_crossings_covered": True,
                "coverage_route": "PATH_A",
            },
            "job_object_terminal_closeout": {
                "complete": True, "evidence_sha256": digest,
                "notifications_drained": True, "final_limit_violation_queries_valid": True,
                "accounting_valid": True, "process_membership_valid": True,
                "event_correlation_valid": True,
            },
            "peak_current_memory_measurements": {
                "complete": True, "evidence_sha256": digest,
                "peak_measurement_retained": True, "peak_measurement_evaluated": True,
                "current_measurements_retained": True, "source": "synthetic-test-counter",
                "job_object_handle_correlation": "synthetic-job-handle",
                "units": "bytes", "scope": "candidate-job",
                "lifecycle_reset_state": "no-reset", "interval_start_ns": 100,
                "interval_end_ns": 200, "peak_value": 10, "current_value": 8,
            },
            "positive_no_memory_event": {
                "complete": True, "evidence_sha256": digest,
                "affirmative_no_memory_event": True, "no_m_notice_crossing": True,
                "no_m_hard_refusal": True, "no_uncaught_memory_error": True,
                "no_guest_commit_exhaustion": True, "no_other_memory_event": True,
                "no_peak_counter_discrepancy": True, "telemetry_valid": True,
                "full_interval": True,
            },
        }
        evidence = {
            "resource_profile_id": "synthetic-profile",
            "resource_profile_sha256": profile_sha256,
            "execution_interval": interval,
            "resource_limit_evidence": {
                "T_WALL": {
                    "limit_id": "T_WALL", "threshold": 1000, "units": "milliseconds",
                    "observed_value": 500, "observation_start_ns": 100,
                    "observation_end_ns": 200, "coverage_complete": True,
                    "sample_count": 2, "source_id": "synthetic-wall-monitor",
                    "evidence_sha256": digest,
                },
                "B_OUTPUT": {
                    "limit_id": "B_OUTPUT", "threshold": 2048, "units": "bytes",
                    "observed_value": 128, "observation_start_ns": 100,
                    "observation_end_ns": 200, "coverage_complete": True,
                    "sample_count": 2, "source_id": "synthetic-output-monitor",
                    "evidence_sha256": digest,
                },
                "M_NOTICE": {
                    "limit_id": "M_NOTICE", "threshold": 1024, "units": "bytes",
                    "observed_value": 10, "observation_start_ns": 100,
                    "observation_end_ns": 200, "coverage_complete": True,
                    "sample_count": 2, "source_id": "synthetic-memory-monitor",
                    "evidence_sha256": digest,
                },
            },
            "memory_closeout": memory_closeout,
            "candidate_child_process_instance": "child-1",
            "candidate_job_object_instance": "job-1",
            "terminal_attempt_id": "attempt-1",
            "execution_boundary_id": "boundary-1",
            "child_exit_state": "NORMAL",
            "candidate_execution_returned": True,
            "terminal_closeout": {
                "candidate_child_process_instance": "child-1",
                "candidate_job_object_instance": "job-1",
                "attempt_id": "attempt-1", "execution_boundary_id": "boundary-1",
                "child_exit_state": "NORMAL", "candidate_execution_returned": True,
                "end_monotonic_ns": 200, "closeout_sha256": digest,
            },
        }
        issues = _resource_pass_evidence_issues(
            evidence,
            profile_registry={"synthetic-profile": profile},
            allow_synthetic_test_profile=True,
        )
        self.assertEqual(issues, [])

        # The same synthetic profile cannot be used by the production PASS path.
        record = {
            "version_id": "v", "canonical_id": "c", "status": PASS, "y_value": 1,
            "cause_code": None, "attempt_ledger_sha256": "a" * 64,
            "attempt_count": 1, "attempt_limit": 1,
            "result_evidence": {**valid_result_evidence(), **evidence},
        }
        self.assertIn(
            "RESOURCE_PROFILE_NOT_ADOPTED",
            {item.code for item in validate_status_record(record)},
        )

        for section in memory_closeout:
            altered = {**evidence, "memory_closeout": dict(memory_closeout)}
            del altered["memory_closeout"][section]
            codes = set(_resource_pass_evidence_issues(
                altered,
                profile_registry={"synthetic-profile": profile},
                allow_synthetic_test_profile=True,
            ))
            self.assertIn(f"MEMORY_CLOSEOUT_FIELD_MISSING:{section}", codes)

        # Delete every required §8.C field independently, not merely whole sections.
        for section, section_values in memory_closeout.items():
            for field_name in tuple(section_values):
                altered_closeout = copy.deepcopy(memory_closeout)
                del altered_closeout[section][field_name]
                altered = {**evidence, "memory_closeout": altered_closeout}
                codes = set(_resource_pass_evidence_issues(
                    altered,
                    profile_registry={"synthetic-profile": profile},
                    allow_synthetic_test_profile=True,
                ))
                self.assertTrue(
                    codes,
                    f"Deleting §8.C field {section}.{field_name} must block PASS",
                )

                if section_values[field_name] is True:
                    false_closeout = copy.deepcopy(memory_closeout)
                    false_closeout[section][field_name] = False
                    altered_false = {**evidence, "memory_closeout": false_closeout}
                    false_codes = set(_resource_pass_evidence_issues(
                        altered_false,
                        profile_registry={"synthetic-profile": profile},
                        allow_synthetic_test_profile=True,
                    ))
                    self.assertIn(
                        f"MEMORY_CLOSEOUT_CONDITION_FALSE:{section}:{field_name}",
                        false_codes,
                    )

        # Every per-limit evidence field and every required profile limit is
        # independently necessary for a complete PASS packet.
        for limit_id, limit_record in evidence["resource_limit_evidence"].items():
            missing_record = {
                **evidence,
                "resource_limit_evidence": copy.deepcopy(evidence["resource_limit_evidence"]),
            }
            del missing_record["resource_limit_evidence"][limit_id]
            self.assertIn(
                f"RESOURCE_LIMIT_EVIDENCE_MISSING:{limit_id}",
                set(_resource_pass_evidence_issues(
                    missing_record,
                    profile_registry={"synthetic-profile": profile},
                    allow_synthetic_test_profile=True,
                )),
            )
            for field_name in tuple(limit_record):
                changed_limits = copy.deepcopy(evidence["resource_limit_evidence"])
                del changed_limits[limit_id][field_name]
                missing_field = {**evidence, "resource_limit_evidence": changed_limits}
                codes = set(_resource_pass_evidence_issues(
                    missing_field,
                    profile_registry={"synthetic-profile": profile},
                    allow_synthetic_test_profile=True,
                ))
                self.assertTrue(
                    any(code.startswith(f"RESOURCE_LIMIT_FIELDS_MISSING:{limit_id}:") for code in codes),
                    f"Deleting per-limit field {limit_id}.{field_name} must block PASS",
                )

        # Terminal closeout is required field-by-field and must remain bound
        # to the result receipt and measured interval.
        for field_name in tuple(evidence["terminal_closeout"]):
            changed_terminal = copy.deepcopy(evidence["terminal_closeout"])
            del changed_terminal[field_name]
            altered = {**evidence, "terminal_closeout": changed_terminal}
            self.assertIn(
                "RESOURCE_TERMINAL_CLOSEOUT_FIELDS_MISSING:",
                next(
                    (code for code in _resource_pass_evidence_issues(
                        altered,
                        profile_registry={"synthetic-profile": profile},
                        allow_synthetic_test_profile=True,
                    ) if code.startswith("RESOURCE_TERMINAL_CLOSEOUT_FIELDS_MISSING:")),
                    "",
                ),
            )

        exceeded = {**evidence, "resource_limit_evidence": dict(evidence["resource_limit_evidence"])}
        exceeded["resource_limit_evidence"]["B_OUTPUT"] = {
            **exceeded["resource_limit_evidence"]["B_OUTPUT"], "observed_value": 2049,
        }
        self.assertIn(
            "RESOURCE_LIMIT_EXCEEDED:B_OUTPUT",
            set(_resource_pass_evidence_issues(
                exceeded,
                profile_registry={"synthetic-profile": profile},
                allow_synthetic_test_profile=True,
            )),
        )
        def checked_evidence(evidence_variant, profile_variant=profile):
            profile_bytes = json.dumps(
                profile_variant, sort_keys=True, separators=(",", ":"),
                ensure_ascii=False, allow_nan=False,
            ).encode("utf-8")
            changed = copy.deepcopy(evidence_variant)
            changed["resource_profile_sha256"] = hashlib.sha256(profile_bytes).hexdigest()
            return set(_resource_pass_evidence_issues(
                changed,
                profile_registry={"synthetic-profile": profile_variant},
                allow_synthetic_test_profile=True,
            ))

        missing_m_notice_profile = copy.deepcopy(profile)
        del missing_m_notice_profile["limits"]["M_NOTICE"]
        missing_m_notice_evidence = copy.deepcopy(evidence)
        del missing_m_notice_evidence["resource_limit_evidence"]["M_NOTICE"]
        self.assertIn(
            "RESOURCE_PROFILE_M_NOTICE_REQUIRED",
            checked_evidence(missing_m_notice_evidence, missing_m_notice_profile),
        )

        for invalid_peak in (1024, 10**15):
            changed = copy.deepcopy(evidence)
            changed["memory_closeout"]["peak_current_memory_measurements"]["peak_value"] = invalid_peak
            changed["resource_limit_evidence"]["M_NOTICE"]["observed_value"] = invalid_peak
            self.assertIn("MEMORY_PEAK_AT_OR_ABOVE_M_NOTICE", checked_evidence(changed))

        mismatched_memory_reading = copy.deepcopy(evidence)
        mismatched_memory_reading["resource_limit_evidence"]["M_NOTICE"]["observed_value"] = 9
        self.assertIn(
            "M_NOTICE_READING_PEAK_MISMATCH",
            checked_evidence(mismatched_memory_reading),
        )

        current_above_peak = copy.deepcopy(evidence)
        current_above_peak["memory_closeout"]["peak_current_memory_measurements"]["current_value"] = 11
        self.assertIn(
            "MEMORY_CURRENT_ABOVE_PEAK",
            checked_evidence(current_above_peak),
        )

        wrong_memory_units = copy.deepcopy(evidence)
        wrong_memory_units["memory_closeout"]["peak_current_memory_measurements"]["units"] = "bananas"
        self.assertIn(
            "MEMORY_CLOSEOUT_MEMORY_UNITS_NOT_BYTES",
            checked_evidence(wrong_memory_units),
        )

        wrong_m_notice_units = copy.deepcopy(evidence)
        wrong_m_notice_units["resource_limit_evidence"]["M_NOTICE"]["units"] = "kilobytes"
        self.assertIn(
            "M_NOTICE_LIMIT_UNITS_NOT_BYTES",
            checked_evidence(wrong_m_notice_units),
        )

        wrong_profile_memory_units = copy.deepcopy(profile)
        wrong_profile_memory_units["limits"]["M_NOTICE"]["units"] = "bananas"
        self.assertIn(
            "M_NOTICE_PROFILE_UNITS_NOT_BYTES",
            checked_evidence(evidence, wrong_profile_memory_units),
        )

        invalid_memory_threshold = copy.deepcopy(profile)
        invalid_memory_threshold["limits"]["M_NOTICE"]["threshold"] = 0
        self.assertIn(
            "M_NOTICE_PROFILE_THRESHOLD_INVALID",
            checked_evidence(evidence, invalid_memory_threshold),
        )

        mismatched_memory_threshold = copy.deepcopy(evidence)
        mismatched_memory_threshold["resource_limit_evidence"]["M_NOTICE"]["threshold"] = 512
        self.assertIn(
            "M_NOTICE_LIMIT_THRESHOLD_MISMATCH",
            checked_evidence(mismatched_memory_threshold),
        )

        negative_memory_reading = copy.deepcopy(evidence)
        negative_memory_reading["resource_limit_evidence"]["M_NOTICE"]["observed_value"] = -1
        self.assertIn(
            "M_NOTICE_LIMIT_READING_INVALID",
            checked_evidence(negative_memory_reading),
        )

        negative_wall_time = copy.deepcopy(evidence)
        negative_wall_time["resource_limit_evidence"]["T_WALL"]["observed_value"] = -1
        self.assertIn(
            "RESOURCE_LIMIT_VALUE_NEGATIVE:T_WALL",
            checked_evidence(negative_wall_time),
        )

        negative_peak = copy.deepcopy(evidence)
        negative_peak["memory_closeout"]["peak_current_memory_measurements"]["peak_value"] = -1
        self.assertIn(
            "MEMORY_CLOSEOUT_MEASUREMENT_VALUE_INVALID:peak_value",
            checked_evidence(negative_peak),
        )

        negative_current = copy.deepcopy(evidence)
        negative_current["memory_closeout"]["peak_current_memory_measurements"]["current_value"] = -1
        self.assertIn(
            "MEMORY_CLOSEOUT_MEASUREMENT_VALUE_INVALID:current_value",
            checked_evidence(negative_current),
        )


    def test_pass_requires_explicit_resource_profile_and_memory_closeout_fields(self):
        provenance = {
            "version_id": "v", "canonical_id": "c", "status": PASS,
            "y_value": 1, "cause_code": None,
            "attempt_ledger_sha256": "a" * 64, "attempt_count": 1, "attempt_limit": 2,
        }
        evidence = valid_result_evidence()
        missing_profile_id = {**provenance, "result_evidence": dict(evidence)}
        self.assertIn(
            "RESOURCE_PROFILE_ID_MISSING",
            {x.code for x in validate_status_record(missing_profile_id)},
        )

        for field, code in (
            ("resource_profile_sha256", "RESOURCE_PROFILE_SHA256_MISSING_OR_INVALID"),
            ("execution_interval", "RESOURCE_EXECUTION_INTERVAL_MISSING_OR_INVALID"),
            ("resource_limit_evidence", "RESOURCE_LIMIT_EVIDENCE_MISSING_OR_INVALID"),
            ("memory_closeout", "RESOURCE_MEMORY_CLOSEOUT_MISSING_OR_INVALID"),
            ("terminal_closeout", "RESOURCE_TERMINAL_CLOSEOUT_MISSING_OR_INVALID"),
        ):
            changed = {**evidence}
            changed[field] = None
            record = {**provenance, "result_evidence": changed}
            self.assertIn(code, {x.code for x in validate_status_record(record)})

    def test_y_coverage_binds_result_receipts_to_manifest_oracle_answers(self):
        manifest = fixture_manifest()
        rows = [
            {
                "version_id": "v1", "canonical_id": item["canonical_id"],
                "status": PASS, "y_value": 1, "cause_code": None,
                "attempt_ledger_sha256": "a" * 64, "attempt_count": 1, "attempt_limit": 1,
                "result_evidence": valid_result_evidence(return_value=3, oracle_value=3),
            }
            for item in manifest["rows"]
        ]
        # The record remains locally self-consistent: it compares candidate 9
        # with its own supplied oracle value 9. The manifest says this ID's
        # pinned oracle answer is 3, so fixed-78 coverage must reject it.
        rows[0]["result_evidence"] = valid_result_evidence(return_value=9, oracle_value=9)
        report = validate_y_coverage(manifest, {"v1": rows})
        self.assertIn("OUTCOME_ORACLE_VALUE_MISMATCH", {x.code for x in report.issues})

    def test_result_based_failures_require_correct_result_receipt_semantics(self):
        provenance = {
            "version_id": "v", "canonical_id": "c", "status": FAIL, "y_value": 0,
            "attempt_ledger_sha256": "a" * 64, "attempt_count": 1, "attempt_limit": 2,
        }
        wrong = {
            **provenance, "cause_code": "WRONG_RESULT",
            "result_evidence": valid_result_evidence(return_value=4, oracle_value=3),
        }
        self.assertEqual(validate_status_record(wrong), ())
        not_wrong = {
            **provenance, "cause_code": "WRONG_RESULT",
            "result_evidence": valid_result_evidence(return_value=3, oracle_value=3),
        }
        self.assertIn(
            "WRONG_RESULT_VALUES_NOT_DIFFERENT_EXACT_INTS",
            {x.code for x in validate_status_record(not_wrong)},
        )
        invalid_type = {
            **provenance, "cause_code": "INVALID_RETURN_TYPE",
            "result_evidence": valid_result_evidence(return_value=True, return_type_identity="CPYTHON_BUILTIN_BOOL"),
        }
        self.assertEqual(validate_status_record(invalid_type), ())

    def test_not_observed_retains_attempt_ledger_and_phase(self):
        record = {
            "version_id": "v", "canonical_id": "c", "status": NOT_OBSERVED,
            "y_value": None, "infrastructure_phase": "PRE_RELEASE",
            "reason_code": "RETRY_BUDGET_EXHAUSTED",
            "attempt_ledger_sha256": "a" * 64, "attempt_count": 2, "attempt_limit": 2,
        }
        self.assertEqual(validate_status_record(record), ())

    def test_resource_fail_needs_direct_telemetry_shape(self):
        record = {
            "version_id": "v", "canonical_id": "c", "status": FAIL,
            "cause_code": "MEMORY_NOTICE_LIMIT", "y_value": 0,
            "attempt_ledger_sha256": "a" * 64, "attempt_count": 1, "attempt_limit": 2,
            "resource_evidence": {
                "candidate_attributable": True,
                "candidate_owned_resource": "candidate-child-job",
                "frozen_limit_id": "M_NOTICE",
                "limit_value": 134217728,
                "measured_value": 134250000,
                "units": "bytes",
                "telemetry_source": "trusted-job-object-monitor",
                "event_id": "evt-001",
                "evidence_sha256": "b" * 64,
                "candidate_source_sha256": "c" * 64,
                "input_sha256": "d" * 64,
                "candidate_child_process_instance": "child-instance-001",
                "candidate_job_object_instance": "job-instance-001",
                "attempt_id": "attempt-001",
                "execution_boundary_id": "boundary-001",
                "event_code": "JOB_OBJECT_MSG_NOTIFICATION_LIMIT",
                "event_sequence": 12,
                "event_monotonic_timestamp_ns": 123456789,
                "resource_scope": "candidate-job-commit",
                "supervisor_identity": "trusted-supervisor-001",
                "monitor_identity": "trusted-job-object-monitor-001",
                "resource_profile_sha256": "e" * 64,
                "cause_taxonomy_sha256": "f" * 64,
            },
        }
        self.assertEqual(validate_status_record(record), ())
        record["resource_evidence"]["measured_value"] = 134217728
        self.assertIn(
            "RESOURCE_BREACH_MEASUREMENT_NOT_ABOVE_LIMIT",
            {x.code for x in validate_status_record(record)},
        )
        record["resource_evidence"]["measured_value"] = 134250000
        record["cause_code"] = "MEMORY_BUDGET_LIMIT"
        self.assertIn("FAIL_CAUSE_INVALID", {x.code for x in validate_status_record(record)})
        record["cause_code"] = "ACTIVE_PROCESS_LIMIT"
        record["resource_evidence"]["frozen_limit_id"] = "ACTIVE_PROCESS_LIMIT"
        self.assertIn(
            "RESOURCE_CAUSE_FROZEN_LIMIT_ID_MISMATCH",
            {x.code for x in validate_status_record(record)},
        )
        record["resource_evidence"]["frozen_limit_id"] = "P_MAX"
        self.assertIn(
            "RESOURCE_EVIDENCE_UNITS_DO_NOT_MATCH_LIMIT",
            {x.code for x in validate_status_record(record)},
        )
        record["resource_evidence"]["units"] = "processes"
        self.assertEqual(validate_status_record(record), ())
        record["resource_evidence"]["units"] = "bytes"
        del record["resource_evidence"]["candidate_child_process_instance"]
        self.assertIn(
            "RESOURCE_EVIDENCE_FIELDS_MISSING:candidate_child_process_instance",
            {x.code for x in validate_status_record(record)},
        )
        record["resource_evidence"]["candidate_child_process_instance"] = "child-instance-001"
        del record["resource_evidence"]
        self.assertIn(
            "RESOURCE_FAIL_MISSING_TELEMETRY_EVIDENCE",
            {x.code for x in validate_status_record(record)},
        )

    def test_candidate_crash_requires_process_attempt_and_boundary_provenance(self):
        record = {
            "version_id": "v", "canonical_id": "c", "status": FAIL,
            "cause_code": "CANDIDATE_CRASH", "y_value": 0,
            "attempt_ledger_sha256": "a" * 64, "attempt_count": 1, "attempt_limit": 1,
            "candidate_crash_evidence": {
                "event_id": "crash-1", "evidence_sha256": "b" * 64,
                "source_sha256": "c" * 64, "input_sha256": "d" * 64,
                "runtime_build_sha256": "e" * 64,
                "candidate_job_object_instance": "job-1",
                "candidate_child_process_instance": "child-1",
                "attempt_id": "attempt-1", "execution_boundary_id": "boundary-1",
                "event_sequence": 14, "event_monotonic_timestamp_ns": 123456789,
                "exit_code": -1073741819, "termination_source": "candidate-process-crash",
            },
        }
        self.assertEqual(validate_status_record(record), ())
        del record["candidate_crash_evidence"]["candidate_job_object_instance"]
        self.assertIn(
            "CANDIDATE_CRASH_FIELDS_MISSING:candidate_job_object_instance",
            {x.code for x in validate_status_record(record)},
        )

    def test_uncaught_memory_error_requires_exact_same_boundary_refusal(self):
        provenance = {
            "version_id": "v", "canonical_id": "c", "status": FAIL,
            "cause_code": "UNCAUGHT_MEMORY_ERROR", "y_value": 0,
            "attempt_ledger_sha256": "a" * 64, "attempt_count": 1, "attempt_limit": 2,
            "memory_evidence_disposition": "VERIFIED_HARD_LIMIT",
        }
        common = {
            "execution_boundary_id": "boundary-001",
            "candidate_child_process_instance": "child-instance-001",
            "candidate_job_object_instance": "job-instance-001",
            "attempt_id": "attempt-001",
        }
        record = {
            **provenance,
            "uncaught_memory_error_evidence": {
                **common,
                "runtime_build_sha256": "a" * 64,
                "execution_phase": "CANDIDATE_ENTRYPOINT",
                "event_sequence": 14,
                "event_monotonic_timestamp_ns": 123456789,
                "causal_link_sha256": "c" * 64,
                "causal_link_verified": True,
                "exception_receipt": {
                    **common, "event_id": "exception-1",
                    "evidence_sha256": "d" * 64, "signature_sha256": "e" * 64,
                    "event_sequence": 13, "event_monotonic_timestamp_ns": 123456700,
                    "exception_type_identity": "CPYTHON_BUILTIN_MEMORYERROR",
                },
                "m_hard_refusal": {
                    **common, "event_id": "refusal-1",
                    "evidence_sha256": "f" * 64, "signature_sha256": "1" * 64,
                    "event_sequence": 12, "event_monotonic_timestamp_ns": 123456600,
                    "limit_id": "M_HARD",
                },
            },
        }
        self.assertEqual(validate_status_record(record), ())
        record["uncaught_memory_error_evidence"]["exception_receipt"]["execution_boundary_id"] = "other-boundary"
        self.assertIn(
            "UNCAUGHT_MEMORY_ERROR_SAME_EXECUTION_BOUNDARY_ID_BINDING_FAILED",
            {x.code for x in validate_status_record(record)},
        )
        record["uncaught_memory_error_evidence"]["exception_receipt"]["execution_boundary_id"] = "boundary-001"
        record["uncaught_memory_error_evidence"]["exception_receipt"]["exception_type_identity"] = "USER_DEFINED_MEMORYERROR"
        self.assertIn(
            "UNCAUGHT_MEMORY_ERROR_TYPE_IDENTITY_NOT_EXACT_BUILTIN",
            {x.code for x in validate_status_record(record)},
        )
        record["uncaught_memory_error_evidence"]["exception_receipt"]["exception_type_identity"] = "CPYTHON_BUILTIN_MEMORYERROR"
        record["memory_evidence_disposition"] = "VERIFIED_NOTICE_LIMIT"
        self.assertIn(
            "UNCAUGHT_MEMORY_ERROR_M_HARD_DISPOSITION_MISSING",
            {x.code for x in validate_status_record(record)},
        )
        record["memory_evidence_disposition"] = "PEAK_COUNTER_DISCREPANCY_UNRESOLVED"
        self.assertIn(
            "UNCAUGHT_MEMORY_ERROR_M_HARD_DISPOSITION_MISSING",
            {x.code for x in validate_status_record(record)},
        )
        record["memory_evidence_disposition"] = "VERIFIED_HARD_LIMIT"
        record["uncaught_memory_error_evidence"]["m_hard_refusal"]["event_sequence"] = 15
        self.assertIn(
            "UNCAUGHT_MEMORY_ERROR_REFUSAL_AFTER_EXCEPTION_SEQUENCE",
            {x.code for x in validate_status_record(record)},
        )

    def test_multiple_simultaneous_causes_validates_each_event_evidence(self):
        common = {
            "version_id": "v", "canonical_id": "c", "status": FAIL, "y_value": 0,
            "cause_code": "MULTIPLE_SIMULTANEOUS_CAUSES",
            "attempt_ledger_sha256": "a" * 64, "attempt_count": 1, "attempt_limit": 1,
        }
        exception_evidence = {
            "event_id": "exception-1", "receipt_sha256": "a" * 64,
            "signature_sha256": "b" * 64, "runtime_build_sha256": "c" * 64,
            "source_sha256": "d" * 64, "input_sha256": "e" * 64,
            "candidate_job_object_instance": "job-1",
            "candidate_child_process_instance": "child-1",
            "attempt_id": "attempt-1", "execution_boundary_id": "boundary-1",
            "execution_boundary_state": "OPEN",
            "execution_phase": "CANDIDATE_ENTRYPOINT", "thread_identity": "thread-1",
            "event_sequence": 13, "event_monotonic_timestamp_ns": 123456789,
            "exception_type_identity": "CPYTHON_BUILTIN_VALUEERROR",
        }
        record = {
            **common,
            "concurrent_events": [
                {
                    "cause_code": "WRONG_RESULT", "event_id": "result-1",
                    "evidence_sha256": "e" * 64, "execution_boundary_id": "boundary-1",
                    "result_evidence": valid_result_evidence(return_value=4, oracle_value=3),
                },
                {
                    "cause_code": "CANDIDATE_EXCEPTION", "event_id": "exception-1",
                    "evidence_sha256": "f" * 64, "execution_boundary_id": "boundary-1",
                    "candidate_exception_evidence": exception_evidence,
                },
            ],
        }
        self.assertEqual(validate_status_record(record), ())

        missing_event_evidence = {
            **common,
            "concurrent_events": [
                {"cause_code": "WRONG_RESULT", "event_id": "r1",
                 "evidence_sha256": "1" * 64, "execution_boundary_id": "b1"},
                {"cause_code": "CANDIDATE_EXCEPTION", "event_id": "e1",
                 "evidence_sha256": "2" * 64, "execution_boundary_id": "b1"},
            ],
        }
        self.assertIn(
            "MULTIPLE_CAUSES_COMPOSITION_INVALID",
            {x.code for x in validate_status_record(missing_event_evidence)},
        )

        duplicate_event_code = {
            **record,
            "concurrent_events": [record["concurrent_events"][0], record["concurrent_events"][0]],
        }
        self.assertIn(
            "MULTIPLE_CAUSES_COMPOSITION_INVALID",
            {x.code for x in validate_status_record(duplicate_event_code)},
        )

    def test_fixed_78_coverage_hard_blocks_unadopted_h6(self):
        manifest = fixture_manifest()
        rows = []
        for item in manifest["rows"]:
            rows.append({
                "version_id": "v1", "canonical_id": item["canonical_id"],
                "status": PASS, "y_value": 1,
                "attempt_ledger_sha256": "a" * 64, "attempt_count": 1, "attempt_limit": 2,
                "result_evidence": valid_result_evidence(),
            })
        report = validate_y_coverage(manifest, {"v1": rows})
        self.assertFalse(report.analysis_ready)
        self.assertEqual(report.common_identity_count, 78)
        self.assertEqual(report.h6_pair_count, 2)
        self.assertIn("H6_POLICY_NOT_ADOPTED", {x.code for x in report.issues})
        self.assertFalse(report.as_dict()["y_matrix_created"])

    def test_live_repository_manifest_pin_when_available(self):
        repo_root = Path(__file__).resolve().parents[1]
        manifest_path = (
            repo_root / "reviews" / "analytical-validity-2026-11-18"
            / "B1_78_CANONICAL_ID_MANIFEST_2026-11-21_v3.json"
        )
        if not manifest_path.is_file():
            self.skipTest("live 78-ID manifest is only present when tests run from the repository")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        expected_ids, paired_ids, issues = _manifest_roster(manifest)
        self.assertEqual(len(expected_ids), 78)
        self.assertEqual(len(paired_ids), 2)
        self.assertEqual(issues, [])

    def test_live_manifest_detects_payload_and_raw_mapping_tampering(self):
        repo_root = Path(__file__).resolve().parents[1]
        manifest_path = (
            repo_root / "reviews" / "analytical-validity-2026-11-18"
            / "B1_78_CANONICAL_ID_MANIFEST_2026-11-21_v3.json"
        )
        if not manifest_path.is_file():
            self.skipTest("live 78-ID manifest is only present when tests run from the repository")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

        empty_raw_tamper = json.loads(json.dumps(manifest))
        empty_raw_tamper["rows"][0]["raw_input_ids"] = []
        empty_raw_tamper["rows"][0]["raw_bank_array_positions_1based"] = []
        _, _, empty_raw_issues = _manifest_roster(empty_raw_tamper)
        self.assertIn(
            "MANIFEST_RAW_INPUT_IDS_INVALID",
            {x.code for x in empty_raw_issues},
        )

        raw_tamper = json.loads(json.dumps(manifest))
        raw_tamper["rows"][0]["raw_input_ids"][0] = "H080"
        _, _, raw_issues = _manifest_roster(raw_tamper)
        raw_codes = {x.code for x in raw_issues}
        self.assertIn("MANIFEST_RAW_ID_POSITION_MISMATCH", raw_codes)
        self.assertIn("MANIFEST_RAW_ID_SET_MISMATCH", raw_codes)

        payload_tamper = json.loads(json.dumps(manifest))
        payload_tamper["rows"][0]["canonical_payload"]["amount"] += 1
        _, _, payload_issues = _manifest_roster(payload_tamper)
        payload_codes = {x.code for x in payload_issues}
        self.assertIn("MANIFEST_CANONICAL_ID_PAYLOAD_MISMATCH", payload_codes)
        self.assertIn("MANIFEST_CANONICAL_PAYLOAD_HASH_MISMATCH", payload_codes)

        oracle_tamper = json.loads(json.dumps(manifest))
        oracle_tamper["rows"][0]["oracle_answer_is_binary_label"] = True
        oracle_tamper["rows"][0]["oracle_array_position_1based"] = 78
        _, _, oracle_issues = _manifest_roster(oracle_tamper)
        oracle_codes = {x.code for x in oracle_issues}
        self.assertIn("MANIFEST_ORACLE_ANSWER_MISLABELED_AS_Y", oracle_codes)
        self.assertIn("MANIFEST_ORACLE_POSITION_CANONICAL_ORDINAL_MISMATCH", oracle_codes)

        pair_content_tamper = json.loads(json.dumps(manifest))
        pair_content_tamper["h6_measurement_status"]["pairs"][0]["raw_orders"][0][0] += 1
        _, _, pair_content_issues = _manifest_roster(pair_content_tamper)
        self.assertIn("MANIFEST_H6_RAW_ORDERS_INVALID", {x.code for x in pair_content_issues})

        pair_tamper = json.loads(json.dumps(manifest))
        pair_tamper["h6_measurement_status"]["pairs"].append(
            json.loads(json.dumps(pair_tamper["h6_measurement_status"]["pairs"][0]))
        )
        _, _, pair_issues = _manifest_roster(pair_tamper)
        self.assertIn("MANIFEST_H6_PAIR_IDENTITIES_MISMATCH", {x.code for x in pair_issues})

    def test_missing_identity_and_duplicate_are_reported(self):
        manifest = fixture_manifest()
        rows = [
            {
                "version_id": "v1", "canonical_id": item["canonical_id"],
                "status": PASS, "y_value": 1,
                "attempt_ledger_sha256": "a" * 64, "attempt_count": 1, "attempt_limit": 2,
                "result_evidence": valid_result_evidence(),
            }
            for item in manifest["rows"][:-1]
        ]
        rows.append(dict(rows[0]))
        report = validate_y_coverage(manifest, {"v1": rows})
        codes = {x.code for x in report.issues}
        self.assertIn("DUPLICATE_CANONICAL_OUTCOME", codes)
        self.assertIn("CANONICAL_OUTCOME_MISSING", codes)


class SourceArchiveVerifierTests(unittest.TestCase):
    def test_rejection_sidecar_accepts_contiguous_attempts_and_reports_reasons(self):
        rows = [
            {"attempt": 1, "bank": "diagnostic", "candidate_id": "D035",
             "reason": "D5_GREEDY_EQUALS_MINIMUM", "stratum": "D5"},
            {"attempt": 2, "bank": "diagnostic", "candidate_id": "D035",
             "reason": "D5_GREEDY_EQUALS_MINIMUM", "stratum": "D5"},
            {"attempt": 1, "bank": "diagnostic", "candidate_id": "D021",
             "reason": "GCD_DIVIDES_AMOUNT", "stratum": "D3"},
        ]
        payload = ("\n".join(json.dumps(row) for row in rows) + "\n").encode()
        result = _validate_rejection_sidecar("D", payload)
        self.assertEqual(result["rejection_attempt_count"], 3)
        self.assertEqual(result["unique_rejected_candidate_count"], 2)
        self.assertEqual(result["reason_counts"], {
            "D5_GREEDY_EQUALS_MINIMUM": 2,
            "GCD_DIVIDES_AMOUNT": 1,
        })
        self.assertTrue(result["attempts_contiguous_per_candidate"])

    def test_rejection_sidecar_rejects_attempt_gaps(self):
        rows = [
            {"attempt": 1, "bank": "heldout", "candidate_id": "H018",
             "reason": "H2_ORACLE_BELOW_TWO", "stratum": "H2"},
            {"attempt": 3, "bank": "heldout", "candidate_id": "H018",
             "reason": "H2_ORACLE_BELOW_TWO", "stratum": "H2"},
        ]
        payload = ("\n".join(json.dumps(row) for row in rows) + "\n").encode()
        with self.assertRaisesRegex(SourceArchiveAuditError, "not contiguous"):
            _validate_rejection_sidecar("H", payload)

    def test_rejection_sidecar_rejects_reason_stratum_mismatch(self):
        row = {
            "attempt": 1, "bank": "diagnostic", "candidate_id": "D021",
            "reason": "GCD_DIVIDES_AMOUNT", "stratum": "D5",
        }
        with self.assertRaisesRegex(SourceArchiveAuditError, "unrecognized reason/stratum"):
            _validate_rejection_sidecar("D", (json.dumps(row) + "\n").encode())

    def test_rejection_sidecar_rejects_wrong_bank_namespace(self):
        row = {
            "attempt": 1, "bank": "heldout", "candidate_id": "H018",
            "reason": "H2_ORACLE_BELOW_TWO", "stratum": "H2",
        }
        with self.assertRaisesRegex(SourceArchiveAuditError, "wrong bank"):
            _validate_rejection_sidecar("D", (json.dumps(row) + "\n").encode())


if __name__ == "__main__":
    unittest.main(verbosity=2)
