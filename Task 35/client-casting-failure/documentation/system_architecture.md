# System Architecture

**Project:** Smart Warranty Claim Management and Weekly Casting Failure Analysis System for Pump Manufacturers  
**Component Location:** `Task 35/client-casting-failure/`

---

## 1. High-Level Architecture

The application follows a modular three-layer architecture built for local or single-server industrial deployment without external SaaS dependencies:

```text
+-------------------------------------------------------------------+
|                   Presentation Layer (Web UI)                     |
|  - Responsive HTML5 / CSS3 Sidebar & Dashboard Layout             |
|  - Client-Side Form Helpers & Multi-Photo Preview (main.js)       |
|  - Offline-Bundled Chart.js Visualizations (chart.umd.min.js)     |
+---------------------------------+---------------------------------+
                                  | HTTP (Flask Routes & REST JSON)
                                  v
+-------------------------------------------------------------------+
|                 Application & Domain Layer (Python)               |
|  - warranty_claim_system/app.py (Flask Blueprint/Route Controller)|
|  - warranty_claim_system/models/claim_model.py (Validation Rules) |
|  - Secure Image Handler (Pillow Verification + UUID Prefix)       |
|  - reports/weekly_failure_report.py (Analytics, CSV & ReportLab)  |
+---------------------------------+---------------------------------+
                                  | Parameterized SQL (sqlite3)
                                  v
+-------------------------------------------------------------------+
|                 Persistence Layer (SQLite & Files)                |
|  - warranty_claim_system/database/warranty_claims.db              |
|    Tables: pump_models, warranty_claims, claim_photos,            |
|            claim_status_history                                   |
|  - warranty_claim_system/uploads/ (Verified Damage Photographs)   |
|  - reports/generated_reports/ (Weekly PDF & CSV Outputs)          |
+-------------------------------------------------------------------+
```

---

## 2. Module Responsibilities

| Module | Path | Responsibility |
|---|---|---|
| **Web Controller** | `warranty_claim_system/app.py` | Serves dealer form, claim management, dashboard, reports, PDF/CSV downloads, and `/api/dashboard` JSON |
| **Domain & Validation** | `warranty_claim_system/models/claim_model.py` | Enforces 18-field schema, serial number regex (`IH-YYYY-NNNN`), date ordering, operating duration calculation, cost estimation |
| **Database Layer** | `warranty_claim_system/database.py` | Initializes SQLite schema, seeds 28 labeled `SYNTHETIC DEMONSTRATION DATA` records on empty DB, performs CRUD and dashboard aggregations |
| **Weekly Reporter** | `reports/weekly_failure_report.py` | Computes week-over-week deltas, location/model/dealer/severity breakdowns, matplotlib chart, ReportLab PDF, and CSV export |
| **Static Assets** | `warranty_claim_system/static/` | Industrial styling (`styles.css`), file preview & date-calc JS (`main.js`), and local `chart.umd.min.js` |

---

## 3. Data Flow: Dealer Claim to Weekly Engineering Insights

1. **Intake (`/submit-claim`):** Dealer fills out all 18 fields, attaches damaged housing photographs (previewed locally via `FileReader`), and submits.
2. **Validation & Security:** `validate_claim_payload()` verifies required fields, serial format, phone/email syntax, and chronological dates (`manufacturing_date <= installation_date <= failure_date <= today`). `_validate_and_save_photos()` verifies binary image headers with `PIL.Image.verify()` and writes files with UUID-prefixed names.
3. **Persistence:** `create_claim()` generates sequential Claim IDs (`WC-YYYY-NNNN`), inserts into `warranty_claims` (`is_synthetic = 0`, `data_label = 'LIVE SUBMISSION'`), logs photo metadata in `claim_photos`, and writes an audit entry in `claim_status_history`.
4. **Factory Review (`/claims/<claim_id>`):** QA engineers inspect uploaded images, cross-check serial number history, and advance claim status (`Submitted -> Under Review -> Inspection Required -> Approved / Rejected -> Resolved`).
5. **Analytics & Reporting (`/dashboard`, `/reports`):** Dashboard KPIs, Chart.js plots, and weekly PDF/CSV reports query SQLite directly at request time—zero hardcoded dashboard numbers.

---

## 4. Separation Between Software Tracking & Physical Engineering Validation

- **What this software does:** Standardizes warranty intake, links serial numbers to manufacturing/installation dates, quantifies warranty cost, and surfaces recurring field patterns (e.g., outlet neck crack concentration after 6–10 months).
- **What physical engineering must still do:** Confirm physical root cause via NDT/ultrasonic wall-thickness checks, metallurgical porosity inspection, FEA structural stress analysis, and CFD pressure-loading studies—all constrained to **existing casting patterns** and **existing machining fixtures**.
