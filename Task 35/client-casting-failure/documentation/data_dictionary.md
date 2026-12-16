# Data Dictionary

**Database Engine:** SQLite 3 (`warranty_claim_system/database/warranty_claims.db`)  
**Sample CSV:** `reports/sample_failure_data.csv`

---

## 1. Table: `warranty_claims`

Stores dealer warranty claim submissions and synthetic demonstration records.

| Column | Type | Constraints / Format | Description |
|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Internal surrogate row ID |
| `claim_id` | `TEXT` | `UNIQUE NOT NULL` (`WC-YYYY-NNNN`) | Human-readable unique warranty claim identifier |
| `dealer_name` | `TEXT` | `NOT NULL` | Name of reporting pump dealership |
| `dealer_id` | `TEXT` | `NOT NULL` (`^[A-Z0-9][A-Z0-9\-]{2,19}$`) | Registered dealer code (e.g., `DLR-CBE-001`) |
| `contact_number` | `TEXT` | `NOT NULL` (10-digit Indian mobile) | Dealer contact phone number |
| `email_address` | `TEXT` | `NOT NULL` (valid email) | Dealer notification email |
| `customer_name` | `TEXT` | `NOT NULL` | End customer / farm / industrial plant name |
| `customer_location` | `TEXT` | `NOT NULL` | Town/district of installation (e.g., `Pollachi, Coimbatore`) |
| `pump_model` | `TEXT` | `NOT NULL` | Pump model code (references `pump_models.code`) |
| `serial_number` | `TEXT` | `NOT NULL` (`^IH-(20[1-3]\d)-(\d{4,6})$`) | Stamped impeller housing serial number |
| `manufacturing_date` | `TEXT` | `NOT NULL` (`YYYY-MM-DD`) | Casting/pump manufacturing date |
| `installation_date` | `TEXT` | `NOT NULL` (`YYYY-MM-DD`, `>= mfg`) | Field commissioning date |
| `failure_date` | `TEXT` | `NOT NULL` (`YYYY-MM-DD`, `>= install`) | Date crack or leak was observed |
| `operating_duration` | `TEXT` | `NOT NULL` (e.g., `7.7 months`) | Formatted service duration |
| `operating_duration_months` | `REAL` | `NOT NULL` (numeric months) | Numeric operating duration used for trend/average calculations |
| `failure_location` | `TEXT` | `NOT NULL` (enumerated region) | Housing region where crack occurred (`Outlet Flange / Neck`, `Outlet Volute Tongue`, etc.) |
| `crack_description` | `TEXT` | `NOT NULL` (`>= 10 chars`) | Detailed visual description of crack & leakage |
| `operating_conditions` | `TEXT` | `NOT NULL` (enumerated duty) | Field duty profile (`Continuous Agricultural Borewell`, etc.) |
| `failure_severity` | `TEXT` | `NOT NULL` (`Critical`, `High`, `Medium`, `Low`) | Severity classification |
| `additional_comments` | `TEXT` | Optional | Extra dealer notes or urgency context |
| `status` | `TEXT` | `NOT NULL DEFAULT 'Submitted'` | Workflow state (`Submitted`, `Under Review`, `Inspection Required`, `Approved`, `Rejected`, `Resolved`) |
| `estimated_cost_inr` | `REAL` | `NOT NULL DEFAULT 0.0` | Estimated or QA-verified warranty replacement cost in INR |
| `is_synthetic` | `INTEGER` | `NOT NULL DEFAULT 0` (`1` or `0`) | `1` for seeded synthetic demo records, `0` for live portal submissions |
| `data_label` | `TEXT` | `NOT NULL` | Explicitly `'SYNTHETIC DEMONSTRATION DATA'` or `'LIVE SUBMISSION'` |
| `reviewer_notes` | `TEXT` | Optional | Latest QA engineering inspection note |
| `created_at` | `TEXT` | `NOT NULL` (`YYYY-MM-DD HH:MM:SS`) | Record creation timestamp |
| `updated_at` | `TEXT` | `NOT NULL` (`YYYY-MM-DD HH:MM:SS`) | Last update timestamp |

---

## 2. Table: `pump_models`

Reference catalog of pump models with synthetic dispatched unit counts for failure-rate calculation.

| Column | Type | Description |
|---|---|---|
| `code` | `TEXT PRIMARY KEY` | Pump model code (`CMP-150-3HP`, `CMP-200-5HP`, `CMP-250-7.5HP`, `VMP-100-2HP`, `SHP-300-10HP`) |
| `name` | `TEXT NOT NULL` | Descriptive model title |
| `base_cost_inr` | `REAL NOT NULL` | Baseline warranty housing replacement cost (INR) |
| `synthetic_units_dispatched` | `INTEGER NOT NULL` | Synthetic denominator for demonstration failure-rate computation |
| `data_label` | `TEXT NOT NULL` | Labeled `'SYNTHETIC DEMONSTRATION DATA'` |

---

## 3. Table: `claim_photos`

Stores verified image metadata for uploaded component damage photographs.

| Column | Type | Description |
|---|---|---|
| `id` | `INTEGER PRIMARY KEY AUTOINCREMENT` | Photo row ID |
| `claim_id` | `TEXT NOT NULL` | Foreign key to `warranty_claims.claim_id` |
| `original_filename` | `TEXT NOT NULL` | Sanitized client filename |
| `stored_filename` | `TEXT NOT NULL` | UUID-prefixed filename stored in `uploads/` |
| `file_size_bytes` | `INTEGER NOT NULL` | File size in bytes |
| `uploaded_at` | `TEXT NOT NULL` | Upload timestamp |

---

## 4. Table: `claim_status_history`

Immutable audit trail recording every claim submission and QA status change.

| Column | Type | Description |
|---|---|---|
| `id` | `INTEGER PRIMARY KEY AUTOINCREMENT` | History entry ID |
| `claim_id` | `TEXT NOT NULL` | Foreign key to `warranty_claims.claim_id` |
| `old_status` | `TEXT` | Previous status (`NULL` on initial creation) |
| `new_status` | `TEXT NOT NULL` | New status value |
| `notes` | `TEXT` | Reviewer or system comment |
| `changed_by` | `TEXT NOT NULL` | User or dealer name |
| `changed_at` | `TEXT NOT NULL` | Transition timestamp |

---

## 5. Key Formulas Used in Analytics & Reports

1. **Baseline Monthly Warranty Cost:**
   $$\text{Monthly Cost} = \frac{₹8,00,000}{12} = ₹66,666.67/\text{month}$$
2. **70% Cost Reduction Target:**
   $$\text{Savings} = ₹8,00,000 \times 0.70 = ₹5,60,000 \implies \text{Target Annual Cost} = ₹2,40,000 \implies \text{Target Monthly Avg} = ₹20,000$$
3. **Database Monthly Warranty Cost:**
   $$\text{DB Monthly Cost} = \frac{\sum \text{estimated\_cost\_inr (status != Rejected)}}{\text{Count of distinct failure months (YYYY-MM)}}$$
4. **Field Failure Rate (%):**
   $$\text{Failure Rate (\%)} = \left(\frac{\text{Reported Casting Failures}}{\text{Total Dispatched Units}}\right) \times 100$$
5. **Operating Duration (Months):**
   $$\text{Operating Duration (Months)} = \text{round}\left(\frac{\text{failure\_date} - \text{installation\_date}}{30.4375},\ 1\right)$$
6. **Week-over-Week Change (%):**
   $$\text{WoW Change (\%)} = \left(\frac{\text{Current Window Count} - \text{Previous Window Count}}{\text{Previous Window Count}}\right) \times 100$$
