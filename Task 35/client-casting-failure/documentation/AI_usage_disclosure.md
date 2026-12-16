# AI Usage Disclosure

**Project:** Task 35 — Smart Warranty Claim Management and Weekly Casting Failure Analysis System for Pump Manufacturers  

---

## 1. AI Tools Used

- **Antigravity AI Coding Assistant (Google DeepMind / Gemini 4 Hydrogen):** Used interactively in the development workspace to scaffold code, design the industrial UI templates, generate synthetic demonstration records, write automated tests, capture live browser screenshots, and draft structured technical documentation.

---

## 2. Assistance Received

AI assistance was used for:
1. Structuring the multi-directory Flask + SQLite + ReportLab project layout (`Task 35/client-casting-failure/`).
2. Implementing server-side form validation, Pillow image verification, SQLite queries, and Chart.js dashboard rendering.
3. Writing `reports/weekly_failure_report.py` for week-over-week comparison, CSV export, and ReportLab PDF generation.
4. Generating 28 clearly labeled `SYNTHETIC DEMONSTRATION DATA` records modeled on the Coimbatore pump outlet-crack problem statement.
5. Authoring `tests/test_app.py` and executing headless browser verification to capture live application screenshots.

---

## 3. Manual Review & Verification Performed

During execution in this workspace, the following checks were directly run and inspected:
- **Financial & Target Math:** Verified `800000 / 12 = 66666.67` (monthly baseline) and 70% reduction target (`800000 * 0.70 = 560000` savings; `240000 / 12 = 20000` monthly target).
- **Automated Test Execution:** Ran `pytest` (`test_app.py`) against an isolated SQLite database and temporary upload directory to verify form validation, serial regex validation, multi-image uploads, search/filtering, status transitions, dashboard SQL aggregations, CSV output, and PDF byte generation.
- **Visual Inspection of Output:** Launched the live Flask server, submitted a test claim with sample demo images through headless Microsoft Edge, inspected rendered PNG screenshots of the homepage, photo upload preview, admin dashboard charts, and generated PDF report, and refined table/PDF column formatting where text spacing was tight.

---

## 4. Independent & Unverified Engineering Boundaries

- **No Real Factory Data:** All 28 seeded claims and dispatched unit counts are **synthetic demonstration data**; they do not represent real production counts or verified Coimbatore foundry telemetry.
- **No FEA / CFD Performed:** No physical Finite Element Analysis (FEA), Computational Fluid Dynamics (CFD), or laboratory metallurgy was executed. Engineering recommendations in `proposal.md` and `README.md` are strictly scoped as future validation steps constrained to existing casting patterns and machining fixtures.
- **Statistical Correlation Caveat:** Dashboard trends and weekly failure percentages identify where field claims cluster and do not prove physical engineering root cause.

---

## 5. Remaining Limitations

- Single-user SQLite setup with no role-based login authentication (intended for demonstration and local pilot deployment; production multi-dealer deployment should add dealer authentication and HTTPS reverse proxying).
- No live email/SMS notification integration when a claim status changes.
- Demo video recording (`.mp4`) was not created because screen-recording capture was not executed; instead, 8 live browser screenshots and a timed two-minute walkthrough script are provided in `demo/DEMO_INSTRUCTIONS.md`.
