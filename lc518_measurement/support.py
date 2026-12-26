"""Outcome-blind B1 full-cell and LOPO design-support audit.

The data model intentionally has no outcome/Y field. Eligibility uses only
(q, Z, k_fail, k_unresolved), parent IDs, and the D1-D8 failure vectors.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import hashlib
import json
from typing import Any, Iterable, Mapping

from .concentration import RECORDS_PER_STRATUM, _counts


class SupportInputError(ValueError):
    """Raised when the design-only audit input is invalid."""


@dataclass(frozen=True)
class VersionDiagnostics:
    version_id: str
    parent_id: str
    q_id: str
    z_id: str
    failures: tuple[int, ...]
    unresolved: tuple[int, ...]

    def __post_init__(self) -> None:
        for field_name in ("version_id", "parent_id", "q_id", "z_id"):
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip():
                raise SupportInputError(f"{field_name} must be a non-empty string")
        object.__setattr__(self, "failures", _counts(self.failures, "failures"))
        object.__setattr__(self, "unresolved", _counts(self.unresolved, "unresolved"))
        for i, (failure_count, unresolved_count) in enumerate(zip(self.failures, self.unresolved)):
            if failure_count + unresolved_count > RECORDS_PER_STRATUM:
                raise SupportInputError(
                    f"failures[{i}] + unresolved[{i}] cannot exceed "
                    f"{RECORDS_PER_STRATUM} diagnostic records"
                )

    @classmethod
    def from_mapping(cls, value: Mapping[str, Any]) -> "VersionDiagnostics":
        """Parse an exact design-only row; unknown fields (including outcomes) fail."""
        if not isinstance(value, Mapping):
            raise SupportInputError("version row must be a mapping")
        expected = {
            "version_id", "parent_id", "q_id", "z_id", "failures", "unresolved"
        }
        unexpected = set(value) - expected
        missing = expected - set(value)
        if missing or unexpected:
            pieces = []
            if missing:
                pieces.append(f"missing fields: {sorted(missing)}")
            if unexpected:
                pieces.append(f"unexpected fields: {sorted(unexpected)}")
            raise SupportInputError("; ".join(pieces))
        return cls(**dict(value))

    @property
    def k_fail(self) -> int:
        return sum(self.failures)

    @property
    def k_unresolved(self) -> int:
        return sum(self.unresolved)

    @property
    def concentration(self) -> Fraction | None:
        if self.k_fail == 0:
            return None
        return Fraction(max(self.failures), self.k_fail)

    @property
    def cell(self) -> tuple[str, str, int, int]:
        return (self.q_id, self.z_id, self.k_fail, self.k_unresolved)


@dataclass(frozen=True)
class CellSupport:
    q_id: str
    z_id: str
    k_fail: int
    k_unresolved: int
    version_count: int
    parent_count: int
    concentration_count: int
    eligible: bool
    reasons: tuple[str, ...]

    @property
    def key(self) -> tuple[str, str, int, int]:
        return (self.q_id, self.z_id, self.k_fail, self.k_unresolved)


@dataclass(frozen=True)
class FoldCellSupport:
    held_out_parent: str
    q_id: str
    z_id: str
    k_fail: int
    k_unresolved: int
    training_version_count: int
    training_parent_count: int
    training_concentration_count: int
    within_cell_sum_squares: Fraction
    estimable: bool
    reasons: tuple[str, ...]

    @property
    def key(self) -> tuple[str, str, int, int]:
        return (self.q_id, self.z_id, self.k_fail, self.k_unresolved)


@dataclass(frozen=True)
class FoldAudit:
    held_out_parent: str
    fold_cells: tuple[FoldCellSupport, ...]
    test_version_ids: tuple[str, ...]
    scored: bool


@dataclass(frozen=True)
class SupportAudit:
    cells: tuple[CellSupport, ...]
    primary_version_ids: tuple[str, ...]
    folds: tuple[FoldAudit, ...]
    scored_parent_ids: tuple[str, ...]
    audit_key: Mapping[str, Any]
    audit_key_sha256: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "cells": [
                {
                    "q_id": c.q_id,
                    "z_id": c.z_id,
                    "k_fail": c.k_fail,
                    "k_unresolved": c.k_unresolved,
                    "version_count": c.version_count,
                    "parent_count": c.parent_count,
                    "concentration_count": c.concentration_count,
                    "eligible": c.eligible,
                    "reasons": list(c.reasons),
                }
                for c in self.cells
            ],
            "primary_version_ids": list(self.primary_version_ids),
            "folds": [
                {
                    "held_out_parent": fold.held_out_parent,
                    "fold_cells": [
                        {
                            "q_id": fc.q_id,
                            "z_id": fc.z_id,
                            "k_fail": fc.k_fail,
                            "k_unresolved": fc.k_unresolved,
                            "training_version_count": fc.training_version_count,
                            "training_parent_count": fc.training_parent_count,
                            "training_concentration_count": fc.training_concentration_count,
                            "within_cell_sum_squares": _fraction_json(fc.within_cell_sum_squares),
                            "estimable": fc.estimable,
                            "reasons": list(fc.reasons),
                        }
                        for fc in fold.fold_cells
                    ],
                    "test_version_ids": list(fold.test_version_ids),
                    "scored": fold.scored,
                }
                for fold in self.folds
            ],
            "scored_parent_ids": list(self.scored_parent_ids),
            "audit_key": self.audit_key,
            "audit_key_sha256": self.audit_key_sha256,
        }


def _fraction_json(value: Fraction) -> dict[str, int]:
    return {"numerator": value.numerator, "denominator": value.denominator}


def _canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def audit_b1_support(rows: Iterable[VersionDiagnostics | Mapping[str, Any]]) -> SupportAudit:
    """Run B1 full-population support gates and LOPO fold estimability checks.

    Full-population cell eligibility is k_fail>=2, >=3 distinct parents, and
    >=2 distinct observed C_D values. LOPO fold-cell estimability is >=2
    training parents, >=2 distinct training C_D values, and W_C>0.

    The audit key contains selection decisions only: full-population eligibility
    and reasons; each fold-cell's included/excluded decision and reason; scored
    parent membership; and exact test-version IDs by fold. Numeric support
    diagnostics (including W_C's value) are deliberately excluded from the key.
    No outcome data are accepted by this module.
    """
    parsed: list[VersionDiagnostics] = []
    for row in rows:
        parsed.append(row if isinstance(row, VersionDiagnostics) else VersionDiagnostics.from_mapping(row))
    if not parsed:
        raise SupportInputError("at least one version row is required")
    ids = [row.version_id for row in parsed]
    if len(ids) != len(set(ids)):
        raise SupportInputError("version_id values must be unique")

    grouped: dict[tuple[str, str, int, int], list[VersionDiagnostics]] = {}
    for row in parsed:
        grouped.setdefault(row.cell, []).append(row)

    cell_support: list[CellSupport] = []
    eligible_keys: set[tuple[str, str, int, int]] = set()
    for key in sorted(grouped):
        members = grouped[key]
        q_id, z_id, k_fail, k_unresolved = key
        parent_count = len({x.parent_id for x in members})
        concentrations = {x.concentration for x in members if x.concentration is not None}
        reasons: list[str] = []
        if k_fail < 2:
            reasons.append("K_FAIL_BELOW_2")
        if parent_count < 3:
            reasons.append("FEWER_THAN_3_DISTINCT_PARENTS")
        if len(concentrations) < 2:
            reasons.append("FEWER_THAN_2_DISTINCT_C_D_VALUES")
        eligible = not reasons
        if eligible:
            eligible_keys.add(key)
        cell_support.append(
            CellSupport(
                q_id, z_id, k_fail, k_unresolved, len(members), parent_count,
                len(concentrations), eligible, tuple(reasons)
            )
        )

    primary = [row for row in parsed if row.cell in eligible_keys]
    primary.sort(key=lambda x: x.version_id)
    if not primary:
        key_obj = {
            "full_population_cells": [
                {"cell": list(c.key), "eligible": c.eligible, "reasons": list(c.reasons)}
                for c in cell_support
            ],
            "fold_cells": [],
            "scored_parent_ids": [],
            "test_version_ids_by_fold": [],
        }
        digest = hashlib.sha256(_canonical_json(key_obj).encode("utf-8")).hexdigest()
        return SupportAudit(tuple(cell_support), (), (), (), key_obj, digest)

    parents = sorted({row.parent_id for row in primary})
    folds: list[FoldAudit] = []
    scored_parents: list[str] = []
    key_fold_cells: list[dict[str, Any]] = []
    test_rows_by_fold: list[dict[str, Any]] = []

    for held_out in parents:
        fold_cells: list[FoldCellSupport] = []
        estimable_keys: set[tuple[str, str, int, int]] = set()
        for key in sorted(eligible_keys):
            training = [row for row in primary if row.cell == key and row.parent_id != held_out]
            train_parent_count = len({row.parent_id for row in training})
            train_cds = [row.concentration for row in training if row.concentration is not None]
            distinct_cds = len(set(train_cds))
            if train_cds:
                mean = sum(train_cds, Fraction(0, 1)) / len(train_cds)
                w_c = sum(((value - mean) ** 2 for value in train_cds), Fraction(0, 1))
            else:
                w_c = Fraction(0, 1)
            reasons: list[str] = []
            if train_parent_count < 2:
                reasons.append("FEWER_THAN_2_TRAINING_PARENTS")
            if distinct_cds < 2:
                reasons.append("FEWER_THAN_2_TRAINING_C_D_VALUES")
            if w_c <= 0:
                reasons.append("NONPOSITIVE_WITHIN_CELL_C_D_SUM_SQUARES")
            estimable = not reasons
            if estimable:
                estimable_keys.add(key)
            q_id, z_id, k_fail, k_unresolved = key
            fold_cells.append(
                FoldCellSupport(
                    held_out, q_id, z_id, k_fail, k_unresolved, len(training),
                    train_parent_count, distinct_cds, w_c, estimable, tuple(reasons)
                )
            )
            key_fold_cells.append(
                {
                    "held_out_parent": held_out,
                    "cell": list(key),
                    "included": estimable,
                    "reasons": list(reasons),
                }
            )
        test_ids = tuple(sorted(
            row.version_id for row in primary
            if row.parent_id == held_out and row.cell in estimable_keys
        ))
        scored = bool(test_ids)
        if scored:
            scored_parents.append(held_out)
        folds.append(FoldAudit(held_out, tuple(fold_cells), test_ids, scored))
        test_rows_by_fold.append({"held_out_parent": held_out, "version_ids": list(test_ids)})

    key_obj = {
        "full_population_cells": [
            {"cell": list(c.key), "eligible": c.eligible, "reasons": list(c.reasons)}
            for c in cell_support
        ],
        "fold_cells": key_fold_cells,
        "scored_parent_ids": sorted(scored_parents),
        "test_version_ids_by_fold": test_rows_by_fold,
    }
    digest = hashlib.sha256(_canonical_json(key_obj).encode("utf-8")).hexdigest()

    return SupportAudit(
        tuple(cell_support),
        tuple(row.version_id for row in primary),
        tuple(folds),
        tuple(sorted(scored_parents)),
        key_obj,
        digest,
    )
