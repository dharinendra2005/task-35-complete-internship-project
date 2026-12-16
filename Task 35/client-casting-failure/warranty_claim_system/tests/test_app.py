"""Automated pytest suite covering warranty form, validation, uploads, search, dashboard, and reports."""

import csv
import io
import os
import sys

import pytest
from PIL import Image

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
WCS_DIR = os.path.dirname(TESTS_DIR)
PROJECT_ROOT = os.path.dirname(WCS_DIR)
REPORTS_DIR = os.path.join(PROJECT_ROOT, "reports")

if WCS_DIR not in sys.path:
    sys.path.insert(0, WCS_DIR)
if REPORTS_DIR not in sys.path:
    sys.path.insert(0, REPORTS_DIR)

from app import create_app  # noqa: E402
from database import get_dashboard_metrics, list_claims  # noqa: E402
from weekly_failure_report import build_weekly_report_data  # noqa: E402


def _make_test_image_bytes(color=(180, 40, 40), fmt="PNG") -> io.BytesIO:
    buf = io.BytesIO()
    img = Image.new("RGB", (320, 240), color=color)
    img.save(buf, format=fmt)
    buf.seek(0)
    return buf


@pytest.fixture()
def client(tmp_path):
    db_file = str(tmp_path / "test_warranty.db")
    upload_dir = str(tmp_path / "uploads")
    app = create_app(
        {
            "TESTING": True,
            "DB_PATH": db_file,
            "UPLOAD_FOLDER": upload_dir,
            "SEED_DEMO": True,
        }
    )
    with app.test_client() as c:
        yield c, app


def _valid_payload():
    return {
        "dealer_name": "Coimbatore Pump Traders",
        "dealer_id": "DLR-CBE-099",
        "contact_number": "9842255667",
        "email_address": "claims@cbe-traders.example",
        "customer_name": "Aravind Coconut Farms",
        "customer_location": "Pollachi, Coimbatore",
        "pump_model": "CMP-200-5HP",
        "serial_number": "IH-2026-08812",
        "manufacturing_date": "2026-03-01",
        "installation_date": "2026-03-20",
        "failure_date": "2026-11-10",
        "operating_duration": "7.7 months",
        "failure_location": "Outlet Flange / Neck",
        "crack_description": "Circumferential 42mm crack along outlet flange neck fillet with steady water leak.",
        "operating_conditions": "Continuous Agricultural Borewell",
        "failure_severity": "Critical",
        "additional_comments": "Test submission for automated QA verification.",
    }


def test_01_homepage_and_database_seed(client):
    c, app = client
    resp = c.get("/")
    assert resp.status_code == 200
    assert b"Smart Warranty Claim" in resp.data
    assert b"SYNTHETIC DEMONSTRATION DATA" in resp.data
    claims = list_claims(db_path=app.config["DB_PATH"])
    assert len(claims) == 28


def test_02_submit_claim_form_renders(client):
    c, _ = client
    resp = c.get("/submit-claim")
    assert resp.status_code == 200
    for field_name in [
        b"dealer_name",
        b"dealer_id",
        b"contact_number",
        b"email_address",
        b"customer_name",
        b"customer_location",
        b"pump_model",
        b"serial_number",
        b"manufacturing_date",
        b"installation_date",
        b"failure_date",
        b"operating_duration",
        b"failure_location",
        b"crack_description",
        b"operating_conditions",
        b"failure_severity",
        b"additional_comments",
        b"photos",
    ]:
        assert field_name in resp.data


def test_03_submit_valid_claim_with_multiple_photos(client):
    c, app = client
    data = _valid_payload()
    data["photos"] = [
        (_make_test_image_bytes((190, 50, 50), "PNG"), "crack_outlet_1.png"),
        (_make_test_image_bytes((50, 90, 190), "JPEG"), "serial_plate_2.jpg"),
    ]
    resp = c.post("/submit-claim", data=data, content_type="multipart/form-data", follow_redirects=True)
    assert resp.status_code == 200
    assert b"WC-2026-0029" in resp.data
    assert b"IH-2026-08812" in resp.data
    assert b"crack_outlet_1.png" in resp.data
    assert b"serial_plate_2.jpg" in resp.data

    # Verify stored files in isolated upload directory
    saved_files = os.listdir(app.config["UPLOAD_FOLDER"])
    assert len(saved_files) == 2


def test_04_required_field_and_serial_validation(client):
    c, _ = client
    bad_data = _valid_payload()
    bad_data["dealer_name"] = ""
    bad_data["serial_number"] = "INVALID-SN"
    bad_data["photos"] = (_make_test_image_bytes(), "photo.png")
    resp = c.post("/submit-claim", data=bad_data, content_type="multipart/form-data")
    assert resp.status_code == 400
    assert b"Dealer name is required" in resp.data
    assert b"Serial number must match IH-YYYY-NNNN" in resp.data


def test_05_date_order_and_invalid_file_upload_rejected(client):
    c, _ = client
    bad_data = _valid_payload()
    bad_data["installation_date"] = "2026-02-01"  # earlier than manufacturing_date 2026-03-01
    bad_data["photos"] = (io.BytesIO(b"not-a-real-image-file"), "malware.png")
    resp = c.post("/submit-claim", data=bad_data, content_type="multipart/form-data")
    assert resp.status_code == 400
    assert b"Installation date cannot be earlier than manufacturing date" in resp.data


def test_06_non_image_file_rejected(client):
    c, _ = client
    bad_data = _valid_payload()
    bad_data["photos"] = (io.BytesIO(b"plain text content"), "notes.txt")
    resp = c.post("/submit-claim", data=bad_data, content_type="multipart/form-data")
    assert resp.status_code == 400
    assert b"Unsupported file type" in resp.data


def test_07_search_and_filter_claims(client):
    c, _ = client
    # Search by serial number
    resp = c.get("/claims?q=IH-2026-00319")
    assert resp.status_code == 200
    assert b"WC-2026-0017" in resp.data
    assert b"WC-2026-0022" in resp.data

    # Search by claim ID
    resp_id = c.get("/claims?q=WC-2026-0025")
    assert resp_id.status_code == 200
    assert b"IH-2026-01024" in resp_id.data

    # Filter by status, severity, date range
    resp_filt = c.get("/claims?status=Inspection+Required&severity=Critical&start_date=2026-12-01&end_date=2026-12-15")
    assert resp_filt.status_code == 200
    assert b"WC-2026-0025" in resp_filt.data
    assert b"WC-2026-0027" in resp_filt.data


def test_08_update_claim_status(client):
    c, _ = client
    resp = c.post(
        "/claims/WC-2026-0026/status",
        data={
            "status": "Inspection Required",
            "estimated_cost_inr": "26500",
            "changed_by": "QA Lead Coimbatore",
            "reviewer_notes": "Scheduled ultrasonic wall thickness measurement at outlet neck.",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"updated from Submitted to Inspection Required" in resp.data
    assert b"Scheduled ultrasonic wall thickness measurement" in resp.data


def test_09_dashboard_reflects_live_db_changes(client):
    c, app = client
    before = get_dashboard_metrics(db_path=app.config["DB_PATH"])
    assert before["kpis"]["total_claims"] == 28

    # Submit a new claim
    data = _valid_payload()
    data["photos"] = (_make_test_image_bytes(), "dashboard_check.png")
    c.post("/submit-claim", data=data, content_type="multipart/form-data", follow_redirects=True)

    after = get_dashboard_metrics(db_path=app.config["DB_PATH"])
    assert after["kpis"]["total_claims"] == 29
    assert after["kpis"]["live_count"] == 1

    # Verify /dashboard HTML and /api/dashboard JSON
    dash_resp = c.get("/dashboard")
    assert dash_resp.status_code == 200
    assert b"Factory Admin Dashboard" in dash_resp.data

    api_resp = c.get("/api/dashboard")
    assert api_resp.status_code == 200
    assert api_resp.get_json()["kpis"]["total_claims"] == 29


def test_10_weekly_report_calculations_csv_and_pdf(client):
    c, app = client
    report = build_weekly_report_data(
        start_date="2026-12-08",
        end_date="2026-12-14",
        db_path=app.config["DB_PATH"],
    )
    assert report["total_claims_received"] == 4
    assert report["comparison"]["previous_count"] == 3
    assert report["comparison"]["count_delta"] == 1

    # Web view
    r_html = c.get("/reports?start_date=2026-12-08&end_date=2026-12-14")
    assert r_html.status_code == 200
    assert b"2026-12-08 to 2026-12-14" in r_html.data

    # CSV export
    r_csv = c.get("/reports/csv?start_date=2026-12-08&end_date=2026-12-14")
    assert r_csv.status_code == 200
    assert "text/csv" in r_csv.content_type
    rows = list(csv.DictReader(io.StringIO(r_csv.data.decode("utf-8"))))
    assert len(rows) == 4
    assert rows[0]["data_label"] == "SYNTHETIC DEMONSTRATION DATA"

    # PDF export
    r_pdf = c.get("/reports/pdf?start_date=2026-12-08&end_date=2026-12-14")
    assert r_pdf.status_code == 200
    assert r_pdf.content_type == "application/pdf"
    assert r_pdf.data.startswith(b"%PDF-")
    assert len(r_pdf.data) > 5000
