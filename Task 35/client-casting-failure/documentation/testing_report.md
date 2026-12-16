# Testing & Validation Report

**Project:** Smart Warranty Claim Management and Weekly Casting Failure Analysis System for Pump Manufacturers  
**Test Suite:** `warranty_claim_system/tests/test_app.py` + Live Browser Verification (`msedge` CDP) + Weekly Report CLI  
**Environment:** Windows 11, Python 3.14.3, Flask 3.1.3, SQLite 3, ReportLab 5.1.3, Pytest 9.2.0  

---

## 1. Automated Pytest Execution Summary

**Command Run (after final code edit):**
```bash
pytest "Task 35\client-casting-failure\warranty_claim_system\tests\test_app.py" -v
```
**Result:** **10 passed, 0 failed** in 2.36s.

---

## 2. Detailed Test Cases & Observed Results

| Test ID | Verification Scope | Expected Result | Actual Result Observed | Status |
|---|---|---|---|---|
| `TC-01` (`test_01_homepage_and_database_seed`) | Application startup, `/` route HTTP 200, SQLite auto-initialization, and seeding of 28 `SYNTHETIC DEMONSTRATION DATA` records | HTTP 200; homepage renders; DB has 28 synthetic records | HTTP 200; `28` claims verified in SQLite; synthetic badge visible | **PASS** |
| `TC-02` (`test_02_submit_claim_form_renders`) | Dealer Warranty Claim Form renders all 18 required fields (`dealer_name` through `photos`) | HTTP 200; all 18 input/select/textarea/file names present | HTTP 200; all 18 fields verified in HTML response | **PASS** |
| `TC-03` (`test_03_submit_valid_claim_with_multiple_photos`) | Valid 18-field POST with 2 image files (PNG & JPEG), unique Claim ID generation, confirmation redirect, and file persistence | Redirect to `/claim-submitted/WC-2026-0029`; 2 files stored safely in `uploads/` | Redirect HTTP 200; `WC-2026-0029` displayed with both filenames; 2 UUID-prefixed files saved | **PASS** |
| `TC-04` (`test_04_required_field_and_serial_validation`) | Missing `dealer_name` and malformed `serial_number` (`INVALID-SN`) rejected | HTTP 400 with field-level validation messages | HTTP 400; `"Dealer name is required"` and `"Serial number must match IH-YYYY-NNNN"` returned | **PASS** |
| `TC-05` (`test_05_date_order_and_invalid_file_upload_rejected`) | Chronological validation (`installation_date < manufacturing_date`) and corrupt PNG payload rejected | HTTP 400; chronological error rendered; invalid file not saved | HTTP 400; `"Installation date cannot be earlier than manufacturing date"` displayed | **PASS** |
| `TC-06` (`test_06_non_image_file_rejected`) | Uploading unsupported `.txt` file rejected by extension allowlist | HTTP 400 with unsupported file type error | HTTP 400; `"Unsupported file type"` returned | **PASS** |
| `TC-07` (`test_07_search_and_filter_claims`) | Search by serial number (`IH-2026-00319`), search by Claim ID (`WC-2026-0025`), and multi-filter (`status`, `severity`, date range) | Matching claims returned accurately | Repeat serial returned `WC-2026-0017` & `WC-2026-0022`; filtered view returned `WC-2026-0025` & `WC-2026-0027` | **PASS** |
| `TC-08` (`test_08_update_claim_status`) | Status update (`Submitted` -> `Inspection Required`), verified cost update, and audit history entry | Redirect HTTP 200; status & reviewer notes updated | Status updated to `Inspection Required`; reviewer note persisted in audit trail | **PASS** |
| `TC-09` (`test_09_dashboard_reflects_live_db_changes`) | Live database-driven dashboard calculations before and after submitting a new claim (`/dashboard` and `/api/dashboard`) | Total claims increments from 28 to 29; live count increments to 1 | JSON & HTML reflected `total_claims == 29` and `live_count == 1` | **PASS** |
| `TC-10` (`test_10_weekly_report_calculations_csv_and_pdf`) | Weekly comparison (`2026-12-08 to 2026-12-14` vs prior week), web view `/reports`, CSV download `/reports/csv`, and PDF download `/reports/pdf` | 4 current vs 3 prior claims (+1); valid CSV rows with `data_label`; valid `%PDF-` bytes > 5 KB | Exact counts verified; 4 CSV rows parsed cleanly; valid PDF binary (> 5 KB) returned | **PASS** |

---

## 3. Additional CLI & Live Browser Verification Executed

| Check | Command / Action | Observed Outcome | Status |
|---|---|---|---|
| **Standalone Weekly Report CLI** | `python "Task 35\client-casting-failure\reports\weekly_failure_report.py" --start 2026-12-08 --end 2026-12-14` | Generated `sample_weekly_failure_report.pdf`, `sample_weekly_failure_export.csv`, and `sample_failure_data.csv` with exit code `0` | **PASS** |
| **Live Browser End-to-End & Screenshots** | Started Flask server on `http://127.0.0.1:5055`, drove headless Microsoft Edge via CDP: filled 18 fields, attached 2 PNG files (verified `FileReader` previews), submitted `WC-2026-0029`, inspected Chart.js rendering on `/dashboard`, verified `/claims`, `/reports`, and rendered PDF in Edge viewer | All 8 PNG screenshots saved in `screenshots/` and visually inspected | **PASS** |
