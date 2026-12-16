# Two-Minute Demonstration Script & Recording Guide

**Project:** Smart Warranty Claim Management and Weekly Casting Failure Analysis System for Pump Manufacturers  
**Estimated Duration:** 2 minutes (120 seconds)

---

## Prerequisites Before Starting the Demo

1. Open a terminal in `Task 35/client-casting-failure/warranty_claim_system/`.
2. Start the Flask server:
   ```bash
   python app.py
   ```
3. Open a browser to `http://127.0.0.1:5000`.
4. Keep two sample test images (e.g., pump housing crack & serial tag) ready on your desktop for live upload preview demonstration.

---

## 2-Minute Spoken Script & Screen Flow

| Time | Screen / Route | What to Show & Say |
|---|---|---|
| **0:00 – 0:20** | **Homepage (`/`)** | Introduce the Coimbatore pump manufacturer scenario: impeller housing cracks at the outlet after 6–10 months costing **₹8,00,000/year (₹66,666.67/month)**. Point out the 28 clearly labeled `SYNTHETIC DEMONSTRATION DATA` records and the three core workflows. |
| **0:20 – 0:50** | **Dealer Claim Form (`/submit-claim`)** | Show how simple the 18-field form is for dealers. Fill in dealer details, select a pump model (`CMP-200-5HP`), enter serial number `IH-2026-04182`, pick manufacturing/installation/failure dates (highlight **Operating Duration auto-calculating** to `7.8 months`), select `Outlet Flange / Neck`, attach 2 photos to show **instant live thumbnail previews**, and submit. |
| **0:50 – 1:05** | **Confirmation & Claim Management (`/claim-submitted/...` -> `/claims`)** | Show the generated unique Claim ID (`WC-2026-0029`). Navigate to **Warranty Claims**, search by serial number `IH-2026-00319` to demonstrate repeat serial tracking, filter by status/severity, and open a claim to show status update + audit trail. |
| **1:05 – 1:35** | **Factory Admin Dashboard (`/dashboard`)** | Show all live SQLite-computed KPIs (total claims updated to 29, monthly cost, field failure rate, pending inspections) and the 4 interactive Chart.js charts (Monthly Trends, Failure Locations highlighting outlet concentration, Pump Model Failures, Severity Distribution) plus Serial Number History. |
| **1:35 – 2:00** | **Weekly Failure Report (`/reports` & PDF)** | Open the Weekly Failure Report, point out the week-over-week comparison (`2026-12-08 to 2026-12-15` vs prior week), observed patterns, and investigation priorities constrained to **existing casting patterns and machining fixtures**. Click **Download Weekly PDF** and show the generated multi-section PDF report. Close by noting the proposed **70% cost reduction target (₹2,40,000/year)** and **12-month crack-free trial target**. |

---

## Recording Status Note

- Eight genuine screenshots captured from the live running application are saved in `Task 35/client-casting-failure/screenshots/`:
  - `01_application_homepage.png`
  - `02_dealer_warranty_claim_form.png`
  - `03_photo_upload_interface.png`
  - `04_successful_claim_submission.png`
  - `05_admin_dashboard.png`
  - `06_warranty_claim_management_table.png`
  - `07_weekly_failure_report.png`
  - `08_generated_pdf_report.png`
- No pre-recorded `.mp4` video file is included in this submission; reviewers can follow the steps above or use Windows Game Bar (`Win + Alt + R`) / OBS Studio to record a 2-minute walkthrough directly from the live app.
