# LinkedIn Post Draft — Internship Task 35

Excited to share my completed **Internship Task 35** project: **Smart Warranty Claim Management and Weekly Casting Failure Analysis System for Pump Manufacturers**!

**The Business Problem:**
A pump manufacturer in Coimbatore was facing recurring impeller housing casting cracks near the outlet after 6–10 months of field usage—resulting in ~₹8,00,000/year (~₹66,666.67/month) in warranty costs, delayed dealer reporting, and limited failure pattern visibility. Any engineering improvements also needed to stay compatible with existing casting patterns and machining fixtures.

**What I Built:**
- **Dealer Warranty Claim Web Portal (Flask + SQLite):** A simple 18-field intake form with serial number validation (`IH-YYYY-NNNN`), auto-calculated operating duration, secure multi-photo uploads with live thumbnail previews, unique Claim ID generation, and status tracking (`Submitted` through `Resolved`).
- **Factory Admin Dashboard:** Live SQLite-driven KPIs and interactive Chart.js visualizations tracking monthly failure trends, housing failure locations, pump model failure rates, dealer breakdowns, severity distribution, and serial-number-wise repeat histories.
- **Automated Weekly Failure Reporting:** A Python reporting module (`ReportLab` + `Matplotlib` + CSV) with date-range filtering, week-over-week comparisons, and recommended engineering investigation priorities (distinct from physical NDT/FEA/CFD validation).
- **Testing & Documentation:** Executed a 10-case automated `pytest` suite covering validation, image security, search/filters, dashboard metrics, CSV exports, and PDF generation, alongside full client proposal and architecture documentation (using clearly labeled synthetic demonstration data).

**Tech Stack:** Python, Flask, SQLite, HTML/CSS/JavaScript, Chart.js, ReportLab, Pandas, Matplotlib, Pillow, Pytest.

**What I Learned:** Translating a real manufacturing quality constraint into software—specifically separating software-based pattern detection from physical root-cause engineering validation (FEA/CFD/NDT) while designing clean, intuitive workflows for regional dealers.

GitHub Repository: https://github.com/dharinendra2005/task-35-complete-internship-project

#Internship #ArtificialIntelligence #SoftwareDevelopment #DataAnalytics #Python #Dashboard #WarrantyManagement #LearningByDoing
