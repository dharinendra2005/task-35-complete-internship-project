# Smart Warranty Claim Management and Weekly Casting Failure Analysis System for Pump Manufacturers

**Task 35 — Complete Internship Project**

A full-stack Flask + SQLite + Chart.js + ReportLab web application built for a Coimbatore pump manufacturer facing impeller housing casting cracks near the outlet after 6–10 months of field operation.

---

## 1. Business Problem & Objectives

- **Scenario:** Impeller housing castings are developing cracks near the outlet after roughly **6–10 months** of field usage. The existing housing design was adapted from an older pump model without formal stress or flow re-validation, while dealers report failures late and without standardized tracking.
- **Annual Warranty Cost Baseline:** **₹8,00,000 / year**
- **Monthly Warranty Cost Calculation:**
  $$\frac{₹8,00,000}{12} = ₹66,666.67\text{ per month}$$
- **Manufacturing Constraints:**
  - Any design or process refinements must remain compatible with **existing casting patterns** and **existing machining fixtures**.
  - Avoid expensive complete tooling or manufacturing overhauls.
  - Use structured warranty telemetry to prioritize physical NDT inspection and future **FEA (Finite Element Analysis)** / **CFD (Computational Fluid Dynamics)** studies before pattern adjustments.

### Objectives
1. Standardize dealer warranty intake with serial numbers, operating durations, and damage photographs.
2. Provide a database-driven Factory Admin Dashboard for early failure-pattern visibility.
3. Automate weekly casting failure reports (web summary, PDF, and CSV) with week-over-week comparison.

---

## 2. Key Features

### Dealer Warranty Claim Portal (`/submit-claim`)
- Captures all **18 required fields**: dealer details (name, ID, phone, email), customer details, pump model, impeller housing serial number (`IH-YYYY-NNNN`), manufacturing/installation/failure dates, auto-calculated operating duration (months), failure location, crack description, operating conditions, severity, comments, and multi-photo uploads.
- Client-side and server-side validation (required fields, serial format, phone/email, date chronology).
- Drag-and-drop / multi-file photo upload with **live thumbnail preview** before submission and Pillow binary image verification on the server.
- Generates unique sequential Claim IDs (`WC-YYYY-NNNN`) and displays a confirmation summary.

### Warranty Claim Management (`/claims` & `/claims/<claim_id>`)
- Search claims by **Serial Number**, **Claim ID**, dealer, or customer.
- Filter by **date range**, **severity**, **status**, and **pump model**.
- Inspect uploaded photographs, view **serial-number-wise repeat history**, and update claim statuses (`Submitted`, `Under Review`, `Inspection Required`, `Approved`, `Rejected`, `Resolved`) with full audit trail logging.

### Factory Admin Dashboard (`/dashboard`)
- **100% database-driven** KPIs (no hardcoded values): Total Claims, Reported Casting Failures, Monthly Warranty Cost, Field Failure Rate, Claims Pending Inspection, and Average Service Life.
- Offline-bundled **Chart.js** visualizations: Monthly Failure Trends, Failure Locations, Pump Model-Wise Failures, and Severity Distribution.
- Dealer-wise breakdown, model-wise failure rate table, and serial number claim history table.

### Automated Weekly Failure Report (`/reports` & `reports/weekly_failure_report.py`)
- Date-range filtering with automatic previous-window comparison (count delta, % change, cost delta).
- Covers all 12 required analytical sections: reporting week, total claims, new casting failures, previous week comparison, location analysis, model-wise analysis, dealer-wise analysis, serial details, severity breakdown, warranty cost estimation, observed failure patterns, and investigation priorities.
- One-click **Weekly PDF Report** (ReportLab + Matplotlib chart) and **CSV Export**.

---

## 3. Technology Stack

- **Backend:** Python 3.14, Flask 3.1.3, Werkzeug, SQLite 3
- **Image & Data Processing:** Pillow 13.0.0, Pandas 3.0.3, Matplotlib 3.10.9
- **PDF Reporting:** ReportLab 5.1.3
- **Frontend:** HTML5, CSS3, Vanilla JavaScript, Chart.js 4.4.4 (bundled locally)
- **Testing:** Pytest 9.2.0

---

## 4. Folder Structure

```text
Task 35/
├── .gitignore
├── README.md
└── client-casting-failure/
    ├── problem.md
    ├── proposal.md
    ├── README.md
    ├── LINKEDIN_POST.md
    ├── warranty_claim_system/
    │   ├── app.py
    │   ├── database.py
    │   ├── requirements.txt
    │   ├── models/
    │   │   ├── __init__.py
    │   │   └── claim_model.py
    │   ├── templates/
    │   ├── static/
    │   ├── uploads/
    │   ├── database/
    │   └── tests/
    │       └── test_app.py
    ├── reports/
    │   ├── weekly_failure_report.py
    │   ├── sample_failure_data.csv
    │   └── generated_reports/
    ├── documentation/
    │   ├── system_architecture.md
    │   ├── testing_report.md
    │   ├── data_dictionary.md
    │   └── AI_usage_disclosure.md
    ├── screenshots/
    └── demo/
        └── DEMO_INSTRUCTIONS.md
```

---

## 5. Installation & Running the Application

### Step 1: Clone or Open the Repository
```bash
cd "Task 35/client-casting-failure/warranty_claim_system"
```

### Step 2: Create a Virtual Environment (Recommended)
```bash
# Windows PowerShell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Run the Web Application
```bash
python app.py
```
On first launch, `database.py` automatically creates `database/warranty_claims.db` and seeds 28 clearly labeled **SYNTHETIC DEMONSTRATION DATA** records.

### Step 5: Access in Browser
Open **http://127.0.0.1:5000**

- Homepage: `http://127.0.0.1:5000/`
- Dealer Claim Form: `http://127.0.0.1:5000/submit-claim`
- Warranty Claims Search: `http://127.0.0.1:5000/claims`
- Factory Admin Dashboard: `http://127.0.0.1:5000/dashboard`
- Weekly Failure Report: `http://127.0.0.1:5000/reports`

---

## 6. How to Generate Weekly Reports via CLI

From `Task 35/client-casting-failure/`:
```bash
python reports/weekly_failure_report.py --start 2026-12-08 --end 2026-12-14
```
Outputs are saved into `reports/generated_reports/` (`sample_weekly_failure_report.pdf` and `sample_weekly_failure_export.csv`) and `reports/sample_failure_data.csv`.

---

## 7. Sample Data Explanation

- All 28 seeded claims and pump model dispatch denominators are **SYNTHETIC DEMONSTRATION DATA** created solely to demonstrate realistic Coimbatore pump warranty tracking (`data_label = "SYNTHETIC DEMONSTRATION DATA"` in SQLite, CSV exports, UI badges, and PDF notices).
- These synthetic records **did not come from a real company** and are not presented as verified factory data.
- Statistical clustering in the dashboard/reports highlights field trends for inspection and **does not prove physical engineering root cause** without laboratory testing, FEA, and CFD validation.

---

## 8. Testing Instructions

Run the automated pytest suite from the `Task 35/client-casting-failure/` directory (or workspace root):
```bash
pytest warranty_claim_system/tests/test_app.py -v
```
See [documentation/testing_report.md](documentation/testing_report.md) for all 10 verified test cases.

---

## 9. Screenshots

All genuine application screenshots are stored in `screenshots/`:
- [01_application_homepage.png](screenshots/01_application_homepage.png) — Homepage & portal summary
- [02_dealer_warranty_claim_form.png](screenshots/02_dealer_warranty_claim_form.png) — 18-field dealer intake form
- [03_photo_upload_interface.png](screenshots/03_photo_upload_interface.png) — Multi-photo upload & live preview
- [04_successful_claim_submission.png](screenshots/04_successful_claim_submission.png) — Confirmation with generated Claim ID
- [05_admin_dashboard.png](screenshots/05_admin_dashboard.png) — Factory Admin Dashboard & Chart.js charts
- [06_warranty_claim_management_table.png](screenshots/06_warranty_claim_management_table.png) — Searchable & filterable claims table
- [07_weekly_failure_report.png](screenshots/07_weekly_failure_report.png) — Weekly Failure Report web view
- [08_generated_pdf_report.png](screenshots/08_generated_pdf_report.png) — Generated ReportLab PDF report

---

## 10. Limitations & Future Enhancements

- **Current Limitations:** Single-node SQLite database without user login/role authentication; no automated email/SMTP alerts; statistical tracking requires physical NDT, FEA, and CFD follow-up for root-cause proof.
- **Future Enhancements:** Dealer/Admin role-based authentication, automated weekly PDF email dispatch to Coimbatore QA leads, QR-code serial scanning on pump nameplates, and integration of laboratory metallurgy & FEA/CFD attachments per pump model.
