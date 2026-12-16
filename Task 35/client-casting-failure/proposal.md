# Client Proposal: Smart Warranty Claim Management & Weekly Casting Failure Analysis System

**Project Title:** Smart Warranty Claim Management and Weekly Casting Failure Analysis System for Pump Manufacturers  
**Prepared For:** Pump Manufacturing Client, Coimbatore, Tamil Nadu  
**Scope:** Software Warranty & Failure Intelligence Platform + Constrained Engineering Validation Roadmap  

---

## 1. Client Problem Summary

The client is incurring approximately **₹8,00,000 per year** (**₹66,666.67/month**) in warranty claims driven by impeller housing casting cracks near the outlet after **6–10 months** of field operation. Because warranty reporting from dealers is delayed and unstructured—and because the current housing geometry was adapted from an older pump model—the factory lacks reliable serial-number traceability, photographic evidence, and weekly failure trend visibility. Meanwhile, corrective engineering steps must preserve **existing casting patterns** and **existing machining fixtures** to avoid prohibitive capital tooling expenses.

---

## 2. Proposed Solution

We propose a **two-track approach** that clearly separates **software-based warranty tracking** from **physical engineering validation**:

1. **Track A — Digital Warranty Claim & Weekly Failure Analysis System (Software):**
   - Web-based **Dealer Warranty Claim Portal** capturing 18 standardized fields, serial number validation (`IH-YYYY-NNNN`), auto-calculated operating duration, and multi-photo damage previews.
   - **Factory Admin Dashboard** connected directly to a centralized SQLite database with live KPIs, failure-location charts, pump model failure rates, dealer breakdowns, and serial number histories.
   - **Automated Weekly Failure Report Generator** with week-over-week comparison, PDF generation, and CSV export so QA teams spot recurring outlet cracks early.
2. **Track B — Constrained Engineering Investigation Roadmap (Physical & Simulation):**
   - Use field data collected in Track A to prioritize returned housings for **wall thickness & NDT porosity inspection**.
   - Conduct scoped **FEA (stress concentration at outlet flange/neck)** and **CFD (volute outlet pressure loading)** studies *prior* to any pattern adjustment, ensuring full compatibility with **existing casting patterns and machining fixtures**. *(Note: Software tracking highlights patterns; it does not replace physical metallurgy or FEA/CFD validation.)*

---

## 3. Main Deliverables

| # | Deliverable | Description |
|---|---|---|
| 1 | **Dealer Warranty Claim Web App** | Responsive 18-field form, photo upload/preview, unique Claim ID (`WC-YYYY-NNNN`), status workflow |
| 2 | **Factory Admin Dashboard** | Database-driven KPIs, Chart.js trend/location/model/severity charts, serial history table |
| 3 | **Automated Weekly Failure Reporter** | CLI + Web module generating weekly PDF reports, CSV exports, and week-over-week comparisons |
| 4 | **Engineering Improvement Brief** | Practical recommendations constrained to existing casting patterns & machining fixtures |
| 5 | **Documentation & Testing Package** | Architecture doc, data dictionary, executed testing report, demo guide, and user README |

---

## 4. Implementation Timeline (12 Weeks + 12-Month Field Trial)

| Phase | Timeline | Key Activities |
|---|---|---|
| **Phase 1: Software Setup & Pilot** | Weeks 1–3 | Deploy Flask + SQLite claim portal, onboard pilot Coimbatore dealers, train QA staff |
| **Phase 2: Weekly Reporting & Sample Collection** | Weeks 4–6 | Run automated weekly PDF reports, collect serial-tagged outlet crack photos & returned casings |
| **Phase 3: Metallurgical, FEA & CFD Review** | Weeks 7–10 | Measure wall thickness/porosity on returned units; run FEA/CFD scoped to existing pattern & fixtures |
| **Phase 4: Controlled Pattern/Foundry Trial** | Weeks 11–12 | Implement low-cost gating/fillet refinement within existing pattern & fixture tolerances |
| **Phase 5: Field Validation Trial** | Months 4–15 | Monitor trial units via the Warranty System across a **12-month field trial** |

---

## 5. Rough Estimated Project Cost & Assumptions (INR)

| Cost Component | Rough Estimate (INR) | Scope & Basis |
|---|---|---|
| Software Application Setup, Customization & Deployment | ₹65,000 – ₹90,000 | Flask/SQLite portal, dealer training, weekly PDF/CSV reporting |
| Hosting, Storage & Backup (Year 1) | ₹12,000 – ₹18,000 | Local/cloud server + photo backup storage |
| External Metallurgical / NDT Testing (Sample Batch) | ₹35,000 – ₹50,000 | Sectioning, wall-thickness UT, and microstructure check on 5–8 failed housings |
| Scoped FEA & CFD Engineering Study (Consultancy) | ₹75,000 – ₹1,10,000 | Outlet stress & hydraulic pressure simulation before tooling adjustment |
| Minor Pattern Fillet / Gating Modification (Existing Pattern) | ₹30,000 – ₹50,000 | Allowance for localized pattern dressing without new machining fixtures |
| **Total Rough Estimated Investment** | **₹2,17,000 – ₹3,18,000** | **Excludes major new pattern fabrication (explicitly avoided)** |

**Cost Assumptions:** Estimates assume Coimbatore local foundry/lab rates, reuse of existing CNC machining fixtures, internal QA staff time for claim review, and standard open-source Python software licensing (zero per-seat software license fees).

---

## 6. Technical Requirements

- **Backend & Reporting:** Python 3.10+, Flask, SQLite, ReportLab (PDF), Matplotlib, Pillow, Pandas.
- **Frontend:** Responsive HTML5/CSS3, Chart.js (bundled locally for offline reliability).
- **Hardware / Hosting:** Standard office PC or entry-level Linux/Windows server (4 GB RAM, 20 GB SSD for claim photos) accessible to dealers via browser.

---

## 7. Risks & Mitigation

| Risk | Mitigation Strategy |
|---|---|
| Dealers with basic computer skills hesitate to adopt the form | Keep UI clean, single-page with clear hints, auto-calculated operating months, and mobile-friendly inputs |
| Incomplete or unclear crack photographs | Enforce image preview and format verification before submission; provide photo framing guidance |
| Assuming statistical patterns prove engineering root cause | Enforce separation between software correlation tracking and physical NDT/FEA/CFD verification |
| Proposed casting change breaks machining fixture alignment | Mandate fixture-datum check before approving any pattern fillet or gating modification |

---

## 8. Expected Benefits & Success Measurement (Proposed Targets)

> **Important Note:** The figures below are **proposed project targets** for evaluating success—they are **not achieved results or contractual guarantees**.

1. **Primary Engineering Target:** **Zero impeller housing outlet cracks during a 12-month field trial** on units produced after validated pattern/process improvements.
2. **Warranty Cost Reduction Target:** **Reduce annual warranty claims cost by 70%** relative to the ₹8,00,000 baseline:
   - **Current Annual Warranty Cost:** ₹8,00,000 (₹66,666.67/month)
   - **Target 70% Reduction:** ₹8,00,000 × 0.70 = **₹5,60,000 annual savings**
   - **Target Annual Warranty Cost After Reduction:** ₹8,00,000 − ₹5,60,000 = **₹2,40,000 per year**
   - **Target Monthly Average After Reduction:** ₹2,40,000 ÷ 12 = **₹20,000.00 per month**
3. **Operational KPIs:** Track claim reporting lag (target < 7 days from failure), 100% serial number & photo capture on new claims, and consistent weekly QA report generation.
