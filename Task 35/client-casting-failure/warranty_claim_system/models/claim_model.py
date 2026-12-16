"""Claim domain constants, validation rules, and cost estimation helpers."""

import re
from datetime import datetime
from typing import Any, Dict, List, Tuple

CLAIM_STATUSES: List[str] = [
    "Submitted",
    "Under Review",
    "Inspection Required",
    "Approved",
    "Rejected",
    "Resolved",
]

FAILURE_SEVERITIES: List[str] = [
    "Critical",
    "High",
    "Medium",
    "Low",
]

FAILURE_LOCATIONS: List[str] = [
    "Outlet Flange / Neck",
    "Outlet Volute Tongue",
    "Discharge Nozzle Root",
    "Suction Casing Wall",
    "Mounting Foot Junction",
    "Impeller Eye Ring",
]

OPERATING_CONDITIONS: List[str] = [
    "Continuous Agricultural Borewell",
    "High-Head Municipal Water Supply",
    "Industrial Coolant Circulation",
    "Intermittent Farm Irrigation",
    "High-Pressure Booster Duty",
]

PUMP_MODELS: List[Dict[str, Any]] = [
    {"code": "CMP-150-3HP", "name": "Coimbatore Monoblock 3HP (150mm)", "base_cost_inr": 24000.0, "synthetic_units_dispatched": 420},
    {"code": "CMP-200-5HP", "name": "Coimbatore Monoblock 5HP (200mm)", "base_cost_inr": 29500.0, "synthetic_units_dispatched": 360},
    {"code": "CMP-250-7.5HP", "name": "Coimbatore Heavy Duty 7.5HP (250mm)", "base_cost_inr": 36000.0, "synthetic_units_dispatched": 240},
    {"code": "VMP-100-2HP", "name": "Vertical Submersible Openwell 2HP", "base_cost_inr": 21000.0, "synthetic_units_dispatched": 310},
    {"code": "SHP-300-10HP", "name": "High-Head Centrifugal 10HP", "base_cost_inr": 44000.0, "synthetic_units_dispatched": 170},
]

PUMP_MODEL_COST_MAP: Dict[str, float] = {m["code"]: m["base_cost_inr"] for m in PUMP_MODELS}
VALID_PUMP_MODELS: List[str] = [m["code"] for m in PUMP_MODELS]

# Serial number format: IH-YYYY-NNNN or IH-YYYY-NNNNN (e.g. IH-2026-04182)
SERIAL_NUMBER_PATTERN = re.compile(r"^IH-(20[1-3]\d)-(\d{4,6})$")
DEALER_ID_PATTERN = re.compile(r"^[A-Z0-9][A-Z0-9\-]{2,19}$")
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_PATTERN = re.compile(r"^(?:\+91[\-\s]?)?[6-9]\d{9}$")

REQUIRED_FIELDS: List[Tuple[str, str]] = [
    ("dealer_name", "Dealer name"),
    ("dealer_id", "Dealer ID"),
    ("contact_number", "Contact number"),
    ("email_address", "Email address"),
    ("customer_name", "Customer name"),
    ("customer_location", "Customer location"),
    ("pump_model", "Pump model"),
    ("serial_number", "Impeller housing serial number"),
    ("manufacturing_date", "Manufacturing date"),
    ("installation_date", "Installation date"),
    ("failure_date", "Failure date"),
    ("failure_location", "Failure location"),
    ("crack_description", "Crack description"),
    ("operating_conditions", "Operating conditions"),
    ("failure_severity", "Failure severity"),
]


class ClaimValidationError(ValueError):
    """Raised when warranty claim input fails business or format validation."""

    def __init__(self, errors: Dict[str, str]):
        self.errors = errors
        super().__init__("; ".join(f"{k}: {v}" for k, v in errors.items()))


def _parse_date(date_str: str) -> datetime:
    return datetime.strptime(date_str.strip(), "%Y-%m-%d")


def compute_operating_duration_months(installation_date: str, failure_date: str) -> float:
    """Return operating duration in months (30.4375 days/month) rounded to 1 decimal."""
    inst = _parse_date(installation_date)
    fail = _parse_date(failure_date)
    days = (fail - inst).days
    return round(max(0.0, days / 30.4375), 1)


def estimate_warranty_cost(pump_model: str, failure_severity: str) -> float:
    """Estimate replacement/warranty handling cost in INR based on model and severity."""
    base = PUMP_MODEL_COST_MAP.get(pump_model, 28000.0)
    multiplier = {
        "Critical": 1.15,
        "High": 1.0,
        "Medium": 0.85,
        "Low": 0.65,
    }.get(failure_severity, 1.0)
    return round(base * multiplier, 2)


def validate_claim_payload(form_data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate and normalize warranty claim submission data.

    Raises ClaimValidationError with field-level messages if invalid.
    """
    errors: Dict[str, str] = {}
    cleaned: Dict[str, Any] = {}

    for key, label in REQUIRED_FIELDS:
        val = str(form_data.get(key, "") or "").strip()
        if not val:
            errors[key] = f"{label} is required."
        cleaned[key] = val

    cleaned["additional_comments"] = str(form_data.get("additional_comments", "") or "").strip()

    # Dealer ID format
    if "dealer_id" not in errors:
        dealer_id = cleaned["dealer_id"].upper()
        cleaned["dealer_id"] = dealer_id
        if not DEALER_ID_PATTERN.match(dealer_id):
            errors["dealer_id"] = "Dealer ID must be 3-20 alphanumeric/hyphen characters (e.g., DLR-CBE-001)."

    # Phone validation
    if "contact_number" not in errors:
        phone_normalized = re.sub(r"\s+", "", cleaned["contact_number"])
        if not PHONE_PATTERN.match(phone_normalized):
            errors["contact_number"] = "Enter a valid 10-digit Indian mobile number (e.g., 9842212345 or +91-9842212345)."
        cleaned["contact_number"] = phone_normalized

    # Email validation
    if "email_address" not in errors:
        if not EMAIL_PATTERN.match(cleaned["email_address"]):
            errors["email_address"] = "Enter a valid email address."

    # Pump model validation
    if "pump_model" not in errors and cleaned["pump_model"] not in VALID_PUMP_MODELS:
        errors["pump_model"] = f"Select a valid pump model ({', '.join(VALID_PUMP_MODELS)})."

    # Serial number validation
    if "serial_number" not in errors:
        sn = cleaned["serial_number"].upper()
        cleaned["serial_number"] = sn
        if not SERIAL_NUMBER_PATTERN.match(sn):
            errors["serial_number"] = (
                "Serial number must match IH-YYYY-NNNN (or up to 6 digits), e.g., IH-2026-04182."
            )

    # Severity & Failure location validation
    if "failure_severity" not in errors and cleaned["failure_severity"] not in FAILURE_SEVERITIES:
        errors["failure_severity"] = f"Severity must be one of: {', '.join(FAILURE_SEVERITIES)}."

    if "failure_location" not in errors and cleaned["failure_location"] not in FAILURE_LOCATIONS:
        errors["failure_location"] = "Select a valid housing failure location."

    # Date validations
    mfg_dt = inst_dt = fail_dt = None
    for date_key, label in [
        ("manufacturing_date", "Manufacturing date"),
        ("installation_date", "Installation date"),
        ("failure_date", "Failure date"),
    ]:
        if date_key not in errors:
            try:
                dt = _parse_date(cleaned[date_key])
                if date_key == "manufacturing_date":
                    mfg_dt = dt
                elif date_key == "installation_date":
                    inst_dt = dt
                else:
                    fail_dt = dt
            except ValueError:
                errors[date_key] = f"{label} must be in YYYY-MM-DD format."

    if mfg_dt and inst_dt and inst_dt < mfg_dt:
        errors["installation_date"] = "Installation date cannot be earlier than manufacturing date."

    if inst_dt and fail_dt and fail_dt < inst_dt:
        errors["failure_date"] = "Failure date cannot be earlier than installation date."

    if fail_dt and fail_dt > datetime.now():
        errors["failure_date"] = "Failure date cannot be in the future."

    # Operating duration (auto-computed if omitted or validated if provided)
    raw_duration = str(form_data.get("operating_duration", "") or "").strip()
    if inst_dt and fail_dt and fail_dt >= inst_dt:
        computed_months = compute_operating_duration_months(
            cleaned["installation_date"], cleaned["failure_date"]
        )
    else:
        computed_months = None

    if raw_duration:
        match = re.search(r"(\d+(?:\.\d+)?)", raw_duration)
        if not match:
            errors["operating_duration"] = "Operating duration must contain a numeric value in months."
        else:
            months_val = round(float(match.group(1)), 1)
            if months_val < 0 or months_val > 240:
                errors["operating_duration"] = "Operating duration must be between 0 and 240 months."
            else:
                cleaned["operating_duration_months"] = months_val
                cleaned["operating_duration"] = f"{months_val} months"
    elif computed_months is not None:
        cleaned["operating_duration_months"] = computed_months
        cleaned["operating_duration"] = f"{computed_months} months"
    else:
        errors["operating_duration"] = "Operating duration is required."

    # Crack description minimum length check
    if "crack_description" not in errors and len(cleaned["crack_description"]) < 10:
        errors["crack_description"] = "Please provide at least 10 characters describing the observed crack."

    if errors:
        raise ClaimValidationError(errors)

    cleaned["estimated_cost_inr"] = estimate_warranty_cost(
        cleaned["pump_model"], cleaned["failure_severity"]
    )
    return cleaned
