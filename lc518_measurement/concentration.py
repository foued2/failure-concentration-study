"""Exact concentration calculations for the LC518 D1-D8 diagnostic vector.

This module is deterministic and does not execute solver code.  It distinguishes
observed Berger-Parker concentration from an envelope over unresolved outcomes.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Sequence

N_STRATA = 8
RECORDS_PER_STRATUM = 8


class ConcentrationInputError(ValueError):
    """Raised when a diagnostic count vector is malformed."""


def _counts(values: Sequence[int], name: str) -> tuple[int, ...]:
    if (
        not isinstance(values, Sequence)
        or isinstance(values, (str, bytes))
        or len(values) != N_STRATA
    ):
        raise ConcentrationInputError(
            f"{name} must be a sequence containing exactly {N_STRATA} counts"
        )
    out: list[int] = []
    for i, value in enumerate(values):
        if type(value) is not int:
            raise ConcentrationInputError(f"{name}[{i}] must have exact type int")
        if value < 0:
            raise ConcentrationInputError(f"{name}[{i}] must be non-negative")
        if value > RECORDS_PER_STRATUM:
            raise ConcentrationInputError(
                f"{name}[{i}] cannot exceed {RECORDS_PER_STRATUM} records in one stratum"
            )
        out.append(value)
    return tuple(out)


def observed_concentration(failures: Sequence[int]) -> Fraction | None:
    """Return max(f_j)/sum(f_j), exactly; return None when k_fail is zero."""
    f = _counts(failures, "failures")
    total = sum(f)
    if total == 0:
        return None
    return Fraction(max(f), total)


@dataclass(frozen=True)
class ConcentrationEnvelope:
    """Sharp attainable bounds over unresolved-to-FAIL allocations.

    Witnesses are eight-element allocations x_j, 0 <= x_j <= unresolved_j.
    The final failure vector is failures_j + x_j. Bounds are exact Fractions.
    """

    lower: Fraction
    upper: Fraction
    lower_witness: tuple[int, ...]
    upper_witness: tuple[int, ...]
    zero_failure_possible: bool


def concentration_envelope(
    failures: Sequence[int], unresolved: Sequence[int]
) -> ConcentrationEnvelope | None:
    """Compute sharp C_D bounds over all integer unresolved-to-FAIL allocations.

    For a fixed final maximum M, the lower endpoint maximizes the denominator
    with x_j=min(u_j, M-f_j). For the upper endpoint it is sufficient to check
    the observed allocation and allocations assigning all unresolved failures
    to one stratum at a time. See the package README for the exact formulas.

    Returns None only when no definite or unresolved failures exist.
    """
    f = _counts(failures, "failures")
    u = _counts(unresolved, "unresolved")
    for i, (failure_count, unresolved_count) in enumerate(zip(f, u)):
        if failure_count + unresolved_count > RECORDS_PER_STRATUM:
            raise ConcentrationInputError(
                f"failures[{i}] + unresolved[{i}] cannot exceed "
                f"{RECORDS_PER_STRATUM} diagnostic records"
            )
    k = sum(f)
    max_initial = max(f)
    max_possible = max(fi + ui for fi, ui in zip(f, u))

    if max_possible == 0:
        return None

    lower: Fraction | None = None
    lower_witness: tuple[int, ...] | None = None
    first_m = max(1, max_initial)
    for m in range(first_m, max_possible + 1):
        x = tuple(min(ui, m - fi) for fi, ui in zip(f, u))
        final = tuple(fi + xi for fi, xi in zip(f, x))
        if max(final) != m:
            continue
        denominator = k + sum(x)
        if denominator == 0:
            continue
        value = Fraction(m, denominator)
        if lower is None or value < lower:
            lower, lower_witness = value, x

    if lower is None or lower_witness is None:
        raise AssertionError("positive possible failure count but no lower-bound witness")

    upper: Fraction | None = None
    upper_witness: tuple[int, ...] | None = None
    if k > 0:
        upper = Fraction(max_initial, k)
        upper_witness = (0,) * N_STRATA

    for j, uj in enumerate(u):
        if uj == 0:
            continue
        x_list = [0] * N_STRATA
        x_list[j] = uj
        x = tuple(x_list)
        final = tuple(fi + xi for fi, xi in zip(f, x))
        value = Fraction(max(final), k + uj)
        if upper is None or value > upper:
            upper, upper_witness = value, x

    if upper is None or upper_witness is None:
        raise AssertionError("positive possible failure count but no upper-bound witness")
    if lower > upper:
        raise AssertionError("internal error: lower concentration exceeds upper")

    return ConcentrationEnvelope(
        lower=lower,
        upper=upper,
        lower_witness=lower_witness,
        upper_witness=upper_witness,
        zero_failure_possible=(k == 0),
    )


def apply_allocation(
    failures: Sequence[int], unresolved_as_failures: Sequence[int]
) -> Fraction | None:
    """Evaluate C_D for one explicit unresolved-to-FAIL allocation."""
    f = _counts(failures, "failures")
    x = _counts(unresolved_as_failures, "unresolved_as_failures")
    for i, (failure_count, allocated_count) in enumerate(zip(f, x)):
        if failure_count + allocated_count > RECORDS_PER_STRATUM:
            raise ConcentrationInputError(
                f"failures[{i}] + unresolved_as_failures[{i}] cannot exceed "
                f"{RECORDS_PER_STRATUM} diagnostic records"
            )
    final = tuple(fi + xi for fi, xi in zip(f, x))
    total = sum(final)
    if total == 0:
        return None
    return Fraction(max(final), total)
