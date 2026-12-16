"""Data models and validation helpers for the Warranty Claim System."""

from .claim_model import (
    CLAIM_STATUSES,
    FAILURE_LOCATIONS,
    FAILURE_SEVERITIES,
    OPERATING_CONDITIONS,
    PUMP_MODELS,
    SERIAL_NUMBER_PATTERN,
    ClaimValidationError,
    validate_claim_payload,
    compute_operating_duration_months,
    estimate_warranty_cost,
)

__all__ = [
    "CLAIM_STATUSES",
    "FAILURE_LOCATIONS",
    "FAILURE_SEVERITIES",
    "OPERATING_CONDITIONS",
    "PUMP_MODELS",
    "SERIAL_NUMBER_PATTERN",
    "ClaimValidationError",
    "validate_claim_payload",
    "compute_operating_duration_months",
    "estimate_warranty_cost",
]
