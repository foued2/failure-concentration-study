"""LC518 deterministic measurement and design-validation components."""

from .concentration import (
    ConcentrationEnvelope,
    ConcentrationInputError,
    apply_allocation,
    concentration_envelope,
    observed_concentration,
)
from .support import (
    CellSupport,
    FoldAudit,
    FoldCellSupport,
    SupportAudit,
    SupportInputError,
    VersionDiagnostics,
    audit_b1_support,
)
from .outcomes import (
    FAIL,
    NOT_OBSERVED,
    PASS,
    UNRESOLVED,
    Issue,
    OutcomeValidation,
    classify_verified_exact_int_return,
    validate_status_record,
    validate_y_coverage,
)

__all__ = [
    "ConcentrationEnvelope", "ConcentrationInputError", "apply_allocation",
    "concentration_envelope", "observed_concentration", "CellSupport",
    "FoldAudit", "FoldCellSupport", "SupportAudit", "SupportInputError",
    "VersionDiagnostics", "audit_b1_support", "FAIL", "NOT_OBSERVED",
    "PASS", "UNRESOLVED", "Issue", "OutcomeValidation",
    "classify_verified_exact_int_return", "validate_status_record",
    "validate_y_coverage",
]
