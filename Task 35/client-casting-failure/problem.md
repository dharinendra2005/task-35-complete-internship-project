# Problem Statement: Impeller Housing Casting Failures & Warranty Visibility Gap

**Project Title:** Smart Warranty Claim Management and Weekly Casting Failure Analysis System for Pump Manufacturers  
**Client Profile:** Centrifugal & Monoblock Pump Manufacturer, Coimbatore, Tamil Nadu  

---

## 1. Business Background

A pump manufacturer operating in Coimbatore supplies agricultural, municipal, and industrial pumps through a regional dealer network. Over recent production cycles, the company has been receiving recurring field complaints involving cracks in the pump's **impeller housing casting**, predominantly near the **outlet region**, after approximately **6 to 10 months of field usage**.

The current impeller housing geometry was adapted/copied from an older pump model without re-validating structural stress distribution or hydraulic loading for updated operating duties. At present, warranty handling relies on ad-hoc phone calls, paper notes, and delayed dealer summaries rather than a structured digital system.

---

## 2. Problem Description & Financial Impact

Field failures occurring within the warranty window (6–10 months) force the manufacturer to absorb replacement casting costs, machining overhead, freight, and dealer service support.

- **Annual Warranty Claims Cost:** **₹8,00,000 per year** (reported business baseline).
- **Approximate Monthly Warranty Cost Calculation:**
  $$\text{Monthly Warranty Cost} = \frac{₹8,00,000}{12\text{ months}} = ₹66,666.67\text{ per month}$$

Without systematic tracking, the manufacturer faces recurring financial leakage of roughly **₹66,666.67 every month** while lacking the field evidence needed to pinpoint which pump models, casting batches, operating conditions, or foundry runs are driving the cracks.

*(Note: Specific failure counts and model-level distributions in the accompanying demonstration database are clearly labeled as `SYNTHETIC DEMONSTRATION DATA` and are not presented as verified factory records.)*

---

## 3. Root Problem & Information Gaps

The underlying operational challenge is twofold—an **engineering uncertainty** paired with a **warranty data blind spot**:

1. **Delayed & Incomplete Dealer Reporting:** Dealers frequently report failures weeks after breakdown, often without standardized serial numbers, installation dates, operating duty details, or clear photographs of the fracture surface.
2. **No Serial-to-Batch Traceability:** When a cracked housing arrives (or is scrapped locally), the factory cannot easily link the housing serial number back to its manufacturing date, pump model, operating duration, or dealer territory.
3. **Absence of Trend & Pattern Analysis:** Factory QA and engineering teams have no weekly or monthly breakdown showing whether cracks cluster at the outlet flange neck, volute tongue, or discharge nozzle, nor whether failures concentrate in specific models or operating pressures.
4. **Unverified Root Cause:** Because the design was copied from a legacy model, potential contributors—such as outlet stress concentration, uneven wall thickness from casting core shift, localized porosity, or hydraulic pressure pulsations—remain hypotheses until physical inspection, FEA, and CFD studies are conducted.

---

## 4. Stakeholders Affected

### Dealer Impact
- **Eroding Trust:** Dealers face angry end-customers when pumps fail during peak agricultural irrigation or continuous industrial runs, damaging dealer reputation and future orders.
- **Slow Claim Turnaround:** Without standardized digital intake and status tracking, dealers repeatedly follow up by phone to learn whether a claim is under review, awaiting inspection, or approved.

### Factory Impact
- **₹66,666.67/Month Cost Drain:** Uncontrolled replacement expenses reduce operating margins and tie up foundry and machining capacity.
- **Reactive Engineering:** Quality and design teams cannot prioritize corrective actions because field data is fragmented across emails and spreadsheets.

### Customer Impact
- **Unexpected Downtime:** Farmers and industrial users suffer water supply interruption or plant coolant stoppage after only 6–10 months of service, leading to crop stress or production delays.

---

## 5. Existing Process Limitations

| Process Area | Current Limitation | Operational Consequence |
|---|---|---|
| **Claim Intake** | Informal calls/messages from dealers | Missing serial numbers, dates, and crack photos |
| **Status Tracking** | No shared claim ID or status workflow | Repeated dealer follow-ups; lost accountability |
| **Failure Analytics** | No centralized database or charts | Cannot see outlet failure concentration early |
| **Management Reporting** | Manual end-of-month tallies | Late detection of recurring casting batch defects |

---

## 6. Manufacturing & Engineering Constraints

Any corrective action or engineering recommendation must respect strict shop-floor constraints in Coimbatore:

1. **Existing Casting Pattern Compatibility:** Design or process refinements (e.g., fillet radius adjustment, localized rib/wall control, or gating/riser improvements) must fit within the existing casting pattern envelope wherever possible.
2. **Existing Machining Fixture Compatibility:** Mounting faces, datum surfaces, bolt circles, and clamping zones must remain fully compatible with existing CNC/VMC machining fixtures to avoid expensive fixture re-fabrication.
3. **Avoid Expensive Complete Overhauls:** Recommending brand-new foundry tooling or complete pump redesigns is commercially unviable for the client.
4. **Validation Before Tooling Modification:** Any proposed geometric adjustment must be evaluated through future **Finite Element Analysis (FEA)** and **Computational Fluid Dynamics (CFD)** studies—alongside physical NDT/metallurgical inspection of failed housings—before modifying production patterns.

---

## 7. Why This Problem Needs Attention Now

- Every month of delay costs approximately **₹66,666.67** in warranty replacements while eroding hard-won dealer loyalty in competitive regional pump markets.
- Deploying a digital warranty claim and weekly casting failure tracking system immediately stops data loss, accelerates claim turnaround, and builds the serial-numbered evidence base required to guide targeted, low-cost engineering validation (FEA/CFD) without disrupting current machining fixtures.
