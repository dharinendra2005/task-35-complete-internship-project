"""SQLite database initialization, synthetic demo seeding, and query helpers."""

import os
import sqlite3
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from models.claim_model import CLAIM_STATUSES, PUMP_MODELS

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB_PATH = os.path.join(BASE_DIR, "database", "warranty_claims.db")

SYNTHETIC_LABEL = "SYNTHETIC DEMONSTRATION DATA"


def get_connection(db_path: Optional[str] = None) -> sqlite3.Connection:
    """Open a SQLite connection with row_factory enabled and foreign keys on."""
    target = db_path or DEFAULT_DB_PATH
    os.makedirs(os.path.dirname(target), exist_ok=True)
    conn = sqlite3.connect(target)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: Optional[str] = None, seed_demo: bool = True) -> None:
    """Create database schema if missing and optionally seed synthetic demo data."""
    conn = get_connection(db_path)
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS pump_models (
                code TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                base_cost_inr REAL NOT NULL,
                synthetic_units_dispatched INTEGER NOT NULL,
                data_label TEXT NOT NULL DEFAULT 'SYNTHETIC DEMONSTRATION DATA'
            );

            CREATE TABLE IF NOT EXISTS warranty_claims (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                claim_id TEXT UNIQUE NOT NULL,
                dealer_name TEXT NOT NULL,
                dealer_id TEXT NOT NULL,
                contact_number TEXT NOT NULL,
                email_address TEXT NOT NULL,
                customer_name TEXT NOT NULL,
                customer_location TEXT NOT NULL,
                pump_model TEXT NOT NULL,
                serial_number TEXT NOT NULL,
                manufacturing_date TEXT NOT NULL,
                installation_date TEXT NOT NULL,
                failure_date TEXT NOT NULL,
                operating_duration TEXT NOT NULL,
                operating_duration_months REAL NOT NULL,
                failure_location TEXT NOT NULL,
                crack_description TEXT NOT NULL,
                operating_conditions TEXT NOT NULL,
                failure_severity TEXT NOT NULL,
                additional_comments TEXT DEFAULT '',
                status TEXT NOT NULL DEFAULT 'Submitted',
                estimated_cost_inr REAL NOT NULL DEFAULT 0.0,
                is_synthetic INTEGER NOT NULL DEFAULT 0,
                data_label TEXT NOT NULL DEFAULT 'LIVE SUBMISSION',
                reviewer_notes TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_claims_serial ON warranty_claims(serial_number);
            CREATE INDEX IF NOT EXISTS idx_claims_failure_date ON warranty_claims(failure_date);
            CREATE INDEX IF NOT EXISTS idx_claims_status ON warranty_claims(status);

            CREATE TABLE IF NOT EXISTS claim_photos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                claim_id TEXT NOT NULL,
                original_filename TEXT NOT NULL,
                stored_filename TEXT NOT NULL,
                file_size_bytes INTEGER NOT NULL DEFAULT 0,
                uploaded_at TEXT NOT NULL,
                FOREIGN KEY (claim_id) REFERENCES warranty_claims(claim_id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS claim_status_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                claim_id TEXT NOT NULL,
                old_status TEXT,
                new_status TEXT NOT NULL,
                notes TEXT DEFAULT '',
                changed_by TEXT NOT NULL,
                changed_at TEXT NOT NULL,
                FOREIGN KEY (claim_id) REFERENCES warranty_claims(claim_id) ON DELETE CASCADE
            );
            """
        )

        # Upsert pump models reference table
        for model in PUMP_MODELS:
            conn.execute(
                """
                INSERT INTO pump_models (code, name, base_cost_inr, synthetic_units_dispatched, data_label)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(code) DO UPDATE SET
                    name = excluded.name,
                    base_cost_inr = excluded.base_cost_inr,
                    synthetic_units_dispatched = excluded.synthetic_units_dispatched
                """,
                (
                    model["code"],
                    model["name"],
                    model["base_cost_inr"],
                    model["synthetic_units_dispatched"],
                    SYNTHETIC_LABEL,
                ),
            )

        if seed_demo:
            count = conn.execute("SELECT COUNT(*) AS cnt FROM warranty_claims").fetchone()["cnt"]
            if count == 0:
                seed_synthetic_data(conn)

        conn.commit()
    finally:
        conn.close()


def _synthetic_records() -> List[Dict[str, Any]]:
    """Return 28 clearly labeled SYNTHETIC DEMONSTRATION DATA records across 2026."""
    # Designed around Coimbatore pump scenario: outlet cracks after ~6-10 months,
    # ~INR 8,00,000 total annual synthetic warranty cost across 28 records (~INR 28,571 avg).
    return [
        {
            "claim_id": "WC-2026-0001",
            "dealer_name": "Kovai Agro & Pumps",
            "dealer_id": "DLR-CBE-001",
            "contact_number": "9842211001",
            "email_address": "service@kovaiagropumps.example",
            "customer_name": "Ramasamy Farms",
            "customer_location": "Pollachi, Coimbatore",
            "pump_model": "CMP-200-5HP",
            "serial_number": "IH-2025-01104",
            "manufacturing_date": "2025-05-10",
            "installation_date": "2025-06-01",
            "failure_date": "2026-01-14",
            "operating_duration_months": 7.5,
            "failure_location": "Outlet Flange / Neck",
            "crack_description": "Hairline circumferential crack at outlet neck fillet with water seepage under pressure.",
            "operating_conditions": "Continuous Agricultural Borewell",
            "failure_severity": "High",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Field inspection confirmed outlet seepage.",
            "status": "Resolved",
            "estimated_cost_inr": 29500.0,
        },
        {
            "claim_id": "WC-2026-0002",
            "dealer_name": "Kongu Fluid Systems",
            "dealer_id": "DLR-TPR-002",
            "contact_number": "9842211002",
            "email_address": "claims@kongufluilds.example",
            "customer_name": "Sri Murugan Textiles",
            "customer_location": "Tiruppur",
            "pump_model": "CMP-250-7.5HP",
            "serial_number": "IH-2025-01218",
            "manufacturing_date": "2025-04-18",
            "installation_date": "2025-05-05",
            "failure_date": "2026-01-27",
            "operating_duration_months": 8.8,
            "failure_location": "Outlet Volute Tongue",
            "crack_description": "Axial crack propagating from outlet volute tongue toward flange bolt boss.",
            "operating_conditions": "Industrial Coolant Circulation",
            "failure_severity": "Critical",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Unit removed from cooling loop.",
            "status": "Resolved",
            "estimated_cost_inr": 41400.0,
        },
        {
            "claim_id": "WC-2026-0003",
            "dealer_name": "Periyar Pump House",
            "dealer_id": "DLR-ERD-003",
            "contact_number": "9842211003",
            "email_address": "support@periyarpumps.example",
            "customer_name": "Kaveri Dairy Co-op",
            "customer_location": "Erode",
            "pump_model": "CMP-150-3HP",
            "serial_number": "IH-2025-01342",
            "manufacturing_date": "2025-06-12",
            "installation_date": "2025-07-02",
            "failure_date": "2026-02-11",
            "operating_duration_months": 7.4,
            "failure_location": "Outlet Flange / Neck",
            "crack_description": "Crack along top of outlet neck near discharge pipe coupling.",
            "operating_conditions": "High-Head Municipal Water Supply",
            "failure_severity": "High",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Replaced housing under warranty.",
            "status": "Resolved",
            "estimated_cost_inr": 24000.0,
        },
        {
            "claim_id": "WC-2026-0004",
            "dealer_name": "Kovai Agro & Pumps",
            "dealer_id": "DLR-CBE-001",
            "contact_number": "9842211001",
            "email_address": "service@kovaiagropumps.example",
            "customer_name": "Nanjundeshwara Orchards",
            "customer_location": "Mettupalayam, Coimbatore",
            "pump_model": "CMP-200-5HP",
            "serial_number": "IH-2025-01409",
            "manufacturing_date": "2025-05-22",
            "installation_date": "2025-06-14",
            "failure_date": "2026-02-24",
            "operating_duration_months": 8.4,
            "failure_location": "Discharge Nozzle Root",
            "crack_description": "Splitting crack at discharge nozzle root during peak irrigation pumping.",
            "operating_conditions": "Continuous Agricultural Borewell",
            "failure_severity": "High",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Customer reported pressure drop.",
            "status": "Approved",
            "estimated_cost_inr": 29500.0,
        },
        {
            "claim_id": "WC-2026-0005",
            "dealer_name": "Salem Machineries",
            "dealer_id": "DLR-SLM-004",
            "contact_number": "9842211004",
            "email_address": "warranty@salemmachinery.example",
            "customer_name": "Vellalar Spinning Mill",
            "customer_location": "Salem",
            "pump_model": "SHP-300-10HP",
            "serial_number": "IH-2025-01551",
            "manufacturing_date": "2025-06-05",
            "installation_date": "2025-07-10",
            "failure_date": "2026-03-09",
            "operating_duration_months": 8.0,
            "failure_location": "Outlet Flange / Neck",
            "crack_description": "Severe housing fracture at outlet neck corner; sudden leak after 8 months.",
            "operating_conditions": "High-Pressure Booster Duty",
            "failure_severity": "Critical",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Urgent replacement requested.",
            "status": "Resolved",
            "estimated_cost_inr": 50600.0,
        },
        {
            "claim_id": "WC-2026-0006",
            "dealer_name": "Madurai Flow Engineering",
            "dealer_id": "DLR-MDU-005",
            "contact_number": "9842211005",
            "email_address": "desk@maduraiflow.example",
            "customer_name": "Vaigai Agro Estate",
            "customer_location": "Madurai",
            "pump_model": "VMP-100-2HP",
            "serial_number": "IH-2025-01620",
            "manufacturing_date": "2025-08-01",
            "installation_date": "2025-08-20",
            "failure_date": "2026-03-22",
            "operating_duration_months": 7.0,
            "failure_location": "Suction Casing Wall",
            "crack_description": "Minor pinhole weeping on suction wall; no structural separation.",
            "operating_conditions": "Intermittent Farm Irrigation",
            "failure_severity": "Low",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Possible localized casting porosity.",
            "status": "Resolved",
            "estimated_cost_inr": 13650.0,
        },
        {
            "claim_id": "WC-2026-0007",
            "dealer_name": "Nilgiri Hydraulics",
            "dealer_id": "DLR-CBE-006",
            "contact_number": "9842211006",
            "email_address": "service@nilgirihydraulics.example",
            "customer_name": "Sulur Coconut Growers",
            "customer_location": "Sulur, Coimbatore",
            "pump_model": "CMP-150-3HP",
            "serial_number": "IH-2025-01788",
            "manufacturing_date": "2025-07-12",
            "installation_date": "2025-08-03",
            "failure_date": "2026-04-12",
            "operating_duration_months": 8.3,
            "failure_location": "Outlet Flange / Neck",
            "crack_description": "Visible 45mm crack running across outlet flange transition radius.",
            "operating_conditions": "Continuous Agricultural Borewell",
            "failure_severity": "High",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Third unit from same dealer batch.",
            "status": "Resolved",
            "estimated_cost_inr": 24000.0,
        },
        {
            "claim_id": "WC-2026-0008",
            "dealer_name": "Kongu Fluid Systems",
            "dealer_id": "DLR-TPR-002",
            "contact_number": "9842211002",
            "email_address": "claims@kongufluilds.example",
            "customer_name": "Bharathi Dyeing Works",
            "customer_location": "Avinashi, Tiruppur",
            "pump_model": "CMP-200-5HP",
            "serial_number": "IH-2025-01835",
            "manufacturing_date": "2025-06-25",
            "installation_date": "2025-07-15",
            "failure_date": "2026-04-28",
            "operating_duration_months": 9.4,
            "failure_location": "Outlet Volute Tongue",
            "crack_description": "Internal volute crack extending outward to casing rib near outlet.",
            "operating_conditions": "Industrial Coolant Circulation",
            "failure_severity": "High",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Sent casing sample to Coimbatore plant.",
            "status": "Resolved",
            "estimated_cost_inr": 29500.0,
        },
        {
            "claim_id": "WC-2026-0009",
            "dealer_name": "Kovai Agro & Pumps",
            "dealer_id": "DLR-CBE-001",
            "contact_number": "9842211001",
            "email_address": "service@kovaiagropumps.example",
            "customer_name": "Kinathukadavu Farms",
            "customer_location": "Kinathukadavu, Coimbatore",
            "pump_model": "CMP-250-7.5HP",
            "serial_number": "IH-2025-01902",
            "manufacturing_date": "2025-07-20",
            "installation_date": "2025-08-12",
            "failure_date": "2026-05-10",
            "operating_duration_months": 8.9,
            "failure_location": "Outlet Flange / Neck",
            "crack_description": "Burst crack at outlet neck under normal head; housing split 60mm.",
            "operating_conditions": "Continuous Agricultural Borewell",
            "failure_severity": "Critical",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Dealer requested expedited dispatch.",
            "status": "Approved",
            "estimated_cost_inr": 41400.0,
        },
        {
            "claim_id": "WC-2026-0010",
            "dealer_name": "Periyar Pump House",
            "dealer_id": "DLR-ERD-003",
            "contact_number": "9842211003",
            "email_address": "support@periyarpumps.example",
            "customer_name": "Gobichettipalayam Water Board",
            "customer_location": "Gobichettipalayam, Erode",
            "pump_model": "CMP-150-3HP",
            "serial_number": "IH-2025-02014",
            "manufacturing_date": "2025-10-15",
            "installation_date": "2025-11-01",
            "failure_date": "2026-05-24",
            "operating_duration_months": 6.7,
            "failure_location": "Discharge Nozzle Root",
            "crack_description": "Fine longitudinal crack along discharge nozzle fillet.",
            "operating_conditions": "High-Head Municipal Water Supply",
            "failure_severity": "Medium",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Detected during routine check.",
            "status": "Resolved",
            "estimated_cost_inr": 20400.0,
        },
        {
            "claim_id": "WC-2026-0011",
            "dealer_name": "Salem Machineries",
            "dealer_id": "DLR-SLM-004",
            "contact_number": "9842211004",
            "email_address": "warranty@salemmachinery.example",
            "customer_name": "Attur Cold Storage",
            "customer_location": "Attur, Salem",
            "pump_model": "CMP-200-5HP",
            "serial_number": "IH-2025-02119",
            "manufacturing_date": "2025-10-20",
            "installation_date": "2025-11-12",
            "failure_date": "2026-06-14",
            "operating_duration_months": 7.1,
            "failure_location": "Outlet Flange / Neck",
            "crack_description": "Circumferential crack at outlet flange shoulder; steady spray leak.",
            "operating_conditions": "Industrial Coolant Circulation",
            "failure_severity": "High",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Replacement claim approved.",
            "status": "Resolved",
            "estimated_cost_inr": 29500.0,
        },
        {
            "claim_id": "WC-2026-0012",
            "dealer_name": "Kovai Agro & Pumps",
            "dealer_id": "DLR-CBE-001",
            "contact_number": "9842211001",
            "email_address": "service@kovaiagropumps.example",
            "customer_name": "Annur Farm Collective",
            "customer_location": "Annur, Coimbatore",
            "pump_model": "CMP-150-3HP",
            "serial_number": "IH-2025-02260",
            "manufacturing_date": "2025-09-10",
            "installation_date": "2025-10-05",
            "failure_date": "2026-06-27",
            "operating_duration_months": 8.7,
            "failure_location": "Mounting Foot Junction",
            "crack_description": "Crack near casing mounting foot junction; piping misalignment noted on site.",
            "operating_conditions": "Intermittent Farm Irrigation",
            "failure_severity": "Medium",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Rejected after site inspection showed improper base grouting.",
            "status": "Rejected",
            "estimated_cost_inr": 0.0,
        },
        {
            "claim_id": "WC-2026-0013",
            "dealer_name": "Madurai Flow Engineering",
            "dealer_id": "DLR-MDU-005",
            "contact_number": "9842211005",
            "email_address": "desk@maduraiflow.example",
            "customer_name": "Theni Banana Estates",
            "customer_location": "Theni",
            "pump_model": "CMP-250-7.5HP",
            "serial_number": "IH-2025-02388",
            "manufacturing_date": "2025-10-01",
            "installation_date": "2025-10-22",
            "failure_date": "2026-07-16",
            "operating_duration_months": 8.8,
            "failure_location": "Outlet Flange / Neck",
            "crack_description": "Deep fatigue-like crack around outlet neck rib with rust staining.",
            "operating_conditions": "Continuous Agricultural Borewell",
            "failure_severity": "Critical",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Outlet section sent for wall thickness check.",
            "status": "Resolved",
            "estimated_cost_inr": 41400.0,
        },
        {
            "claim_id": "WC-2026-0014",
            "dealer_name": "Nilgiri Hydraulics",
            "dealer_id": "DLR-CBE-006",
            "contact_number": "9842211006",
            "email_address": "service@nilgirihydraulics.example",
            "customer_name": "Karumathampatti Mills",
            "customer_location": "Karumathampatti, Coimbatore",
            "pump_model": "CMP-200-5HP",
            "serial_number": "IH-2025-02441",
            "manufacturing_date": "2025-11-08",
            "installation_date": "2025-11-28",
            "failure_date": "2026-07-29",
            "operating_duration_months": 8.0,
            "failure_location": "Outlet Volute Tongue",
            "crack_description": "Radial crack exiting outlet volute tongue transition wall.",
            "operating_conditions": "Industrial Coolant Circulation",
            "failure_severity": "High",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Approved for housing swap.",
            "status": "Approved",
            "estimated_cost_inr": 29500.0,
        },
        {
            "claim_id": "WC-2026-0015",
            "dealer_name": "Kongu Fluid Systems",
            "dealer_id": "DLR-TPR-002",
            "contact_number": "9842211002",
            "email_address": "claims@kongufluilds.example",
            "customer_name": "Palladam Knitwear Park",
            "customer_location": "Palladam, Tiruppur",
            "pump_model": "SHP-300-10HP",
            "serial_number": "IH-2026-00112",
            "manufacturing_date": "2026-01-05",
            "installation_date": "2026-01-24",
            "failure_date": "2026-08-18",
            "operating_duration_months": 6.8,
            "failure_location": "Outlet Flange / Neck",
            "crack_description": "Crack along outlet neck under high discharge pressure.",
            "operating_conditions": "High-Pressure Booster Duty",
            "failure_severity": "Critical",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - First 2026 batch failure reported.",
            "status": "Resolved",
            "estimated_cost_inr": 50600.0,
        },
        {
            "claim_id": "WC-2026-0016",
            "dealer_name": "Periyar Pump House",
            "dealer_id": "DLR-ERD-003",
            "contact_number": "9842211003",
            "email_address": "support@periyarpumps.example",
            "customer_name": "Bhavani Sugar Unit",
            "customer_location": "Bhavani, Erode",
            "pump_model": "CMP-200-5HP",
            "serial_number": "IH-2026-00245",
            "manufacturing_date": "2026-01-12",
            "installation_date": "2026-02-02",
            "failure_date": "2026-08-30",
            "operating_duration_months": 6.9,
            "failure_location": "Discharge Nozzle Root",
            "crack_description": "Hairline crack at discharge nozzle fillet; slow weeping during operation.",
            "operating_conditions": "High-Head Municipal Water Supply",
            "failure_severity": "Medium",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Monitored prior to replacement.",
            "status": "Resolved",
            "estimated_cost_inr": 25075.0,
        },
        {
            "claim_id": "WC-2026-0017",
            "dealer_name": "Kovai Agro & Pumps",
            "dealer_id": "DLR-CBE-001",
            "contact_number": "9842211001",
            "email_address": "service@kovaiagropumps.example",
            "customer_name": "Thondamuthur Estates",
            "customer_location": "Thondamuthur, Coimbatore",
            "pump_model": "CMP-150-3HP",
            "serial_number": "IH-2026-00319",
            "manufacturing_date": "2026-01-18",
            "installation_date": "2026-02-05",
            "failure_date": "2026-09-14",
            "operating_duration_months": 7.3,
            "failure_location": "Outlet Flange / Neck",
            "crack_description": "50mm outlet neck crack leaking clear water under normal borewell head.",
            "operating_conditions": "Continuous Agricultural Borewell",
            "failure_severity": "High",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Serial IH-2026-00319 initial claim.",
            "status": "Approved",
            "estimated_cost_inr": 24000.0,
        },
        {
            "claim_id": "WC-2026-0018",
            "dealer_name": "Salem Machineries",
            "dealer_id": "DLR-SLM-004",
            "contact_number": "9842211004",
            "email_address": "warranty@salemmachinery.example",
            "customer_name": "Mettur Process Plant",
            "customer_location": "Mettur, Salem",
            "pump_model": "CMP-250-7.5HP",
            "serial_number": "IH-2026-00408",
            "manufacturing_date": "2026-01-08",
            "installation_date": "2026-01-25",
            "failure_date": "2026-09-28",
            "operating_duration_months": 8.1,
            "failure_location": "Outlet Flange / Neck",
            "crack_description": "Circumferential fracture at outlet flange shoulder.",
            "operating_conditions": "Industrial Coolant Circulation",
            "failure_severity": "Critical",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Casing retained for dimensional audit.",
            "status": "Resolved",
            "estimated_cost_inr": 41400.0,
        },
        {
            "claim_id": "WC-2026-0019",
            "dealer_name": "Madurai Flow Engineering",
            "dealer_id": "DLR-MDU-005",
            "contact_number": "9842211005",
            "email_address": "desk@maduraiflow.example",
            "customer_name": "Dindigul Dairy Farm",
            "customer_location": "Dindigul",
            "pump_model": "VMP-100-2HP",
            "serial_number": "IH-2026-00522",
            "manufacturing_date": "2026-02-14",
            "installation_date": "2026-03-01",
            "failure_date": "2026-10-11",
            "operating_duration_months": 7.4,
            "failure_location": "Impeller Eye Ring",
            "crack_description": "Minor radial hairline crack near impeller eye ring wall.",
            "operating_conditions": "Intermittent Farm Irrigation",
            "failure_severity": "Low",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Low severity seepage.",
            "status": "Approved",
            "estimated_cost_inr": 13650.0,
        },
        {
            "claim_id": "WC-2026-0020",
            "dealer_name": "Kovai Agro & Pumps",
            "dealer_id": "DLR-CBE-001",
            "contact_number": "9842211001",
            "email_address": "service@kovaiagropumps.example",
            "customer_name": "Udumalpet Farms",
            "customer_location": "Udumalpet, Tiruppur",
            "pump_model": "CMP-200-5HP",
            "serial_number": "IH-2026-00615",
            "manufacturing_date": "2026-01-29",
            "installation_date": "2026-02-15",
            "failure_date": "2026-10-25",
            "operating_duration_months": 8.3,
            "failure_location": "Outlet Volute Tongue",
            "crack_description": "Crack propagating along outlet volute tongue to outer casting skin.",
            "operating_conditions": "Continuous Agricultural Borewell",
            "failure_severity": "High",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Repeat pattern on 5HP model.",
            "status": "Under Review",
            "estimated_cost_inr": 29500.0,
        },
        {
            "claim_id": "WC-2026-0021",
            "dealer_name": "Nilgiri Hydraulics",
            "dealer_id": "DLR-CBE-006",
            "contact_number": "9842211006",
            "email_address": "service@nilgirihydraulics.example",
            "customer_name": "Madukkarai Quarry Supply",
            "customer_location": "Madukkarai, Coimbatore",
            "pump_model": "CMP-250-7.5HP",
            "serial_number": "IH-2026-00771",
            "manufacturing_date": "2026-02-04",
            "installation_date": "2026-02-20",
            "failure_date": "2026-11-08",
            "operating_duration_months": 8.6,
            "failure_location": "Outlet Flange / Neck",
            "crack_description": "Wide structural crack across outlet flange neck after 8.6 months.",
            "operating_conditions": "High-Pressure Booster Duty",
            "failure_severity": "Critical",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Pending metallurgical inspection.",
            "status": "Inspection Required",
            "estimated_cost_inr": 41400.0,
        },
        # Previous Week: 2026-12-01 to 2026-12-07 (3 claims)
        {
            "claim_id": "WC-2026-0022",
            "dealer_name": "Kovai Agro & Pumps",
            "dealer_id": "DLR-CBE-001",
            "contact_number": "9842211001",
            "email_address": "service@kovaiagropumps.example",
            "customer_name": "Thondamuthur Estates",
            "customer_location": "Thondamuthur, Coimbatore",
            "pump_model": "CMP-150-3HP",
            "serial_number": "IH-2026-00319",
            "manufacturing_date": "2026-01-18",
            "installation_date": "2026-02-05",
            "failure_date": "2026-12-02",
            "operating_duration_months": 9.9,
            "failure_location": "Outlet Flange / Neck",
            "crack_description": "Follow-up warranty inspection: secondary crack propagation noticed on retained IH-2026-00319 housing.",
            "operating_conditions": "Continuous Agricultural Borewell",
            "failure_severity": "High",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Repeat serial IH-2026-00319 follow-up log.",
            "status": "Inspection Required",
            "estimated_cost_inr": 24000.0,
        },
        {
            "claim_id": "WC-2026-0023",
            "dealer_name": "Kongu Fluid Systems",
            "dealer_id": "DLR-TPR-002",
            "contact_number": "9842211002",
            "email_address": "claims@kongufluilds.example",
            "customer_name": "Kangeyam Oil Mills",
            "customer_location": "Kangeyam, Tiruppur",
            "pump_model": "CMP-200-5HP",
            "serial_number": "IH-2026-00890",
            "manufacturing_date": "2026-03-15",
            "installation_date": "2026-04-02",
            "failure_date": "2026-12-04",
            "operating_duration_months": 8.1,
            "failure_location": "Discharge Nozzle Root",
            "crack_description": "Crack along discharge nozzle root causing spray leak at 4 bar.",
            "operating_conditions": "Industrial Coolant Circulation",
            "failure_severity": "High",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Filed within 48 hours of failure.",
            "status": "Under Review",
            "estimated_cost_inr": 29500.0,
        },
        {
            "claim_id": "WC-2026-0024",
            "dealer_name": "Periyar Pump House",
            "dealer_id": "DLR-ERD-003",
            "contact_number": "9842211003",
            "email_address": "support@periyarpumps.example",
            "customer_name": "Sathyamangalam Growers",
            "customer_location": "Sathyamangalam, Erode",
            "pump_model": "VMP-100-2HP",
            "serial_number": "IH-2026-00934",
            "manufacturing_date": "2026-04-10",
            "installation_date": "2026-04-28",
            "failure_date": "2026-12-06",
            "operating_duration_months": 7.3,
            "failure_location": "Suction Casing Wall",
            "crack_description": "Small 20mm crack on suction side boss near drain plug.",
            "operating_conditions": "Intermittent Farm Irrigation",
            "failure_severity": "Medium",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Waiting for dealer photos.",
            "status": "Under Review",
            "estimated_cost_inr": 17850.0,
        },
        # Current Reporting Week: 2026-12-08 to 2026-12-14 (4 claims)
        {
            "claim_id": "WC-2026-0025",
            "dealer_name": "Kovai Agro & Pumps",
            "dealer_id": "DLR-CBE-001",
            "contact_number": "9842211001",
            "email_address": "service@kovaiagropumps.example",
            "customer_name": "Pollachi Green Estates",
            "customer_location": "Pollachi, Coimbatore",
            "pump_model": "CMP-200-5HP",
            "serial_number": "IH-2026-01024",
            "manufacturing_date": "2026-04-05",
            "installation_date": "2026-04-20",
            "failure_date": "2026-12-09",
            "operating_duration_months": 7.7,
            "failure_location": "Outlet Flange / Neck",
            "crack_description": "38mm crack at outlet flange neck fillet; water jetting under full load.",
            "operating_conditions": "Continuous Agricultural Borewell",
            "failure_severity": "Critical",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Priority inspection requested.",
            "status": "Inspection Required",
            "estimated_cost_inr": 33925.0,
        },
        {
            "claim_id": "WC-2026-0026",
            "dealer_name": "Salem Machineries",
            "dealer_id": "DLR-SLM-004",
            "contact_number": "9842211004",
            "email_address": "warranty@salemmachinery.example",
            "customer_name": "Omalur Agro Services",
            "customer_location": "Omalur, Salem",
            "pump_model": "CMP-150-3HP",
            "serial_number": "IH-2026-01105",
            "manufacturing_date": "2026-03-22",
            "installation_date": "2026-04-12",
            "failure_date": "2026-12-10",
            "operating_duration_months": 7.9,
            "failure_location": "Outlet Volute Tongue",
            "crack_description": "Axial crack along outlet volute tongue transition wall.",
            "operating_conditions": "High-Head Municipal Water Supply",
            "failure_severity": "High",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Newly submitted by dealer.",
            "status": "Submitted",
            "estimated_cost_inr": 24000.0,
        },
        {
            "claim_id": "WC-2026-0027",
            "dealer_name": "Nilgiri Hydraulics",
            "dealer_id": "DLR-CBE-006",
            "contact_number": "9842211006",
            "email_address": "service@nilgirihydraulics.example",
            "customer_name": "Perur Borewell Co.",
            "customer_location": "Perur, Coimbatore",
            "pump_model": "CMP-250-7.5HP",
            "serial_number": "IH-2026-01189",
            "manufacturing_date": "2026-02-28",
            "installation_date": "2026-03-18",
            "failure_date": "2026-12-12",
            "operating_duration_months": 8.8,
            "failure_location": "Outlet Flange / Neck",
            "crack_description": "Severe circumferential outlet neck fracture after 8.8 months continuous service.",
            "operating_conditions": "Continuous Agricultural Borewell",
            "failure_severity": "Critical",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Casting core shift suspected visually.",
            "status": "Inspection Required",
            "estimated_cost_inr": 41400.0,
        },
        {
            "claim_id": "WC-2026-0028",
            "dealer_name": "Kongu Fluid Systems",
            "dealer_id": "DLR-TPR-002",
            "contact_number": "9842211002",
            "email_address": "claims@kongufluilds.example",
            "customer_name": "Dharapuram Textile Dyeing",
            "customer_location": "Dharapuram, Tiruppur",
            "pump_model": "CMP-200-5HP",
            "serial_number": "IH-2026-01230",
            "manufacturing_date": "2026-04-28",
            "installation_date": "2026-05-15",
            "failure_date": "2026-12-14",
            "operating_duration_months": 7.0,
            "failure_location": "Discharge Nozzle Root",
            "crack_description": "Crack starting at discharge nozzle root fillet; weeping coolant.",
            "operating_conditions": "Industrial Coolant Circulation",
            "failure_severity": "Medium",
            "additional_comments": "SYNTHETIC DEMONSTRATION DATA - Submitted via portal.",
            "status": "Submitted",
            "estimated_cost_inr": 25075.0,
        },
    ]


def seed_synthetic_data(conn: sqlite3.Connection) -> None:
    """Insert synthetic demonstration claims and initial status history."""
    now_iso = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for rec in _synthetic_records():
        duration_text = f"{rec['operating_duration_months']} months"
        conn.execute(
            """
            INSERT INTO warranty_claims (
                claim_id, dealer_name, dealer_id, contact_number, email_address,
                customer_name, customer_location, pump_model, serial_number,
                manufacturing_date, installation_date, failure_date,
                operating_duration, operating_duration_months,
                failure_location, crack_description, operating_conditions,
                failure_severity, additional_comments, status, estimated_cost_inr,
                is_synthetic, data_label, reviewer_notes, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, '', ?, ?)
            """,
            (
                rec["claim_id"],
                rec["dealer_name"],
                rec["dealer_id"],
                rec["contact_number"],
                rec["email_address"],
                rec["customer_name"],
                rec["customer_location"],
                rec["pump_model"],
                rec["serial_number"],
                rec["manufacturing_date"],
                rec["installation_date"],
                rec["failure_date"],
                duration_text,
                rec["operating_duration_months"],
                rec["failure_location"],
                rec["crack_description"],
                rec["operating_conditions"],
                rec["failure_severity"],
                rec["additional_comments"],
                rec["status"],
                rec["estimated_cost_inr"],
                SYNTHETIC_LABEL,
                now_iso,
                now_iso,
            ),
        )
        conn.execute(
            """
            INSERT INTO claim_status_history (claim_id, old_status, new_status, notes, changed_by, changed_at)
            VALUES (?, NULL, ?, ?, ?, ?)
            """,
            (
                rec["claim_id"],
                rec["status"],
                "Seeded as SYNTHETIC DEMONSTRATION DATA",
                "System Seeder",
                now_iso,
            ),
        )


def _generate_next_claim_id(conn: sqlite3.Connection) -> str:
    """Generate sequential claim ID like WC-2026-0029."""
    year = datetime.now().year
    prefix = f"WC-{year}-"
    row = conn.execute(
        "SELECT claim_id FROM warranty_claims WHERE claim_id LIKE ? ORDER BY id DESC LIMIT 1",
        (f"{prefix}%",),
    ).fetchone()
    if row:
        try:
            last_num = int(row["claim_id"].split("-")[-1])
        except ValueError:
            last_num = 0
    else:
        last_num = 0
    return f"{prefix}{last_num + 1:04d}"


def create_claim(
    cleaned_data: Dict[str, Any],
    photo_records: List[Dict[str, Any]],
    db_path: Optional[str] = None,
) -> str:
    """Persist a validated warranty claim, uploaded photos, and initial status history."""
    conn = get_connection(db_path)
    now_iso = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        claim_id = _generate_next_claim_id(conn)
        conn.execute(
            """
            INSERT INTO warranty_claims (
                claim_id, dealer_name, dealer_id, contact_number, email_address,
                customer_name, customer_location, pump_model, serial_number,
                manufacturing_date, installation_date, failure_date,
                operating_duration, operating_duration_months,
                failure_location, crack_description, operating_conditions,
                failure_severity, additional_comments, status, estimated_cost_inr,
                is_synthetic, data_label, reviewer_notes, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Submitted', ?, 0, 'LIVE SUBMISSION', '', ?, ?)
            """,
            (
                claim_id,
                cleaned_data["dealer_name"],
                cleaned_data["dealer_id"],
                cleaned_data["contact_number"],
                cleaned_data["email_address"],
                cleaned_data["customer_name"],
                cleaned_data["customer_location"],
                cleaned_data["pump_model"],
                cleaned_data["serial_number"],
                cleaned_data["manufacturing_date"],
                cleaned_data["installation_date"],
                cleaned_data["failure_date"],
                cleaned_data["operating_duration"],
                cleaned_data["operating_duration_months"],
                cleaned_data["failure_location"],
                cleaned_data["crack_description"],
                cleaned_data["operating_conditions"],
                cleaned_data["failure_severity"],
                cleaned_data["additional_comments"],
                cleaned_data["estimated_cost_inr"],
                now_iso,
                now_iso,
            ),
        )

        for photo in photo_records:
            conn.execute(
                """
                INSERT INTO claim_photos (claim_id, original_filename, stored_filename, file_size_bytes, uploaded_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    claim_id,
                    photo["original_filename"],
                    photo["stored_filename"],
                    photo["file_size_bytes"],
                    now_iso,
                ),
            )

        conn.execute(
            """
            INSERT INTO claim_status_history (claim_id, old_status, new_status, notes, changed_by, changed_at)
            VALUES (?, NULL, 'Submitted', 'Dealer warranty claim submitted via web portal', ?, ?)
            """,
            (claim_id, cleaned_data["dealer_name"], now_iso),
        )
        conn.commit()
        return claim_id
    finally:
        conn.close()


def list_claims(
    query: str = "",
    status: str = "",
    severity: str = "",
    pump_model: str = "",
    start_date: str = "",
    end_date: str = "",
    db_path: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Query warranty claims with optional search and filter criteria."""
    conn = get_connection(db_path)
    try:
        sql = """
            SELECT wc.*,
                   (SELECT COUNT(*) FROM claim_photos cp WHERE cp.claim_id = wc.claim_id) AS photo_count
            FROM warranty_claims wc
            WHERE 1=1
        """
        params: List[Any] = []

        if query.strip():
            q = f"%{query.strip()}%"
            sql += " AND (wc.claim_id LIKE ? OR wc.serial_number LIKE ? OR wc.dealer_name LIKE ? OR wc.customer_name LIKE ?)"
            params.extend([q, q, q, q])

        if status.strip():
            sql += " AND wc.status = ?"
            params.append(status.strip())

        if severity.strip():
            sql += " AND wc.failure_severity = ?"
            params.append(severity.strip())

        if pump_model.strip():
            sql += " AND wc.pump_model = ?"
            params.append(pump_model.strip())

        if start_date.strip():
            sql += " AND wc.failure_date >= ?"
            params.append(start_date.strip())

        if end_date.strip():
            sql += " AND wc.failure_date <= ?"
            params.append(end_date.strip())

        sql += " ORDER BY wc.failure_date DESC, wc.id DESC"
        rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_claim_detail(claim_id: str, db_path: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """Fetch a single claim, its photos, status history, and serial number history."""
    conn = get_connection(db_path)
    try:
        row = conn.execute(
            "SELECT * FROM warranty_claims WHERE claim_id = ?", (claim_id,)
        ).fetchone()
        if not row:
            return None

        claim = dict(row)
        photos = conn.execute(
            "SELECT * FROM claim_photos WHERE claim_id = ? ORDER BY id ASC", (claim_id,)
        ).fetchall()
        history = conn.execute(
            "SELECT * FROM claim_status_history WHERE claim_id = ? ORDER BY id DESC", (claim_id,)
        ).fetchall()
        serial_history = conn.execute(
            """
            SELECT claim_id, failure_date, failure_location, failure_severity, status, dealer_name, estimated_cost_inr
            FROM warranty_claims
            WHERE serial_number = ?
            ORDER BY failure_date DESC, id DESC
            """,
            (claim["serial_number"],),
        ).fetchall()

        claim["photos"] = [dict(p) for p in photos]
        claim["status_history"] = [dict(h) for h in history]
        claim["serial_history"] = [dict(s) for s in serial_history]
        return claim
    finally:
        conn.close()


def update_claim_status(
    claim_id: str,
    new_status: str,
    notes: str = "",
    changed_by: str = "Factory QA Admin",
    estimated_cost_inr: Optional[float] = None,
    db_path: Optional[str] = None,
) -> Tuple[bool, str]:
    """Update a claim's status and log an audit history entry."""
    if new_status not in CLAIM_STATUSES:
        return False, f"Invalid status '{new_status}'."

    conn = get_connection(db_path)
    now_iso = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        row = conn.execute(
            "SELECT status, estimated_cost_inr FROM warranty_claims WHERE claim_id = ?",
            (claim_id,),
        ).fetchone()
        if not row:
            return False, f"Claim {claim_id} not found."

        old_status = row["status"]
        cost_to_set = float(estimated_cost_inr) if estimated_cost_inr is not None else float(row["estimated_cost_inr"])
        if new_status == "Rejected" and estimated_cost_inr is None:
            cost_to_set = 0.0

        conn.execute(
            """
            UPDATE warranty_claims
            SET status = ?, reviewer_notes = ?, estimated_cost_inr = ?, updated_at = ?
            WHERE claim_id = ?
            """,
            (new_status, notes.strip(), cost_to_set, now_iso, claim_id),
        )
        conn.execute(
            """
            INSERT INTO claim_status_history (claim_id, old_status, new_status, notes, changed_by, changed_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (claim_id, old_status, new_status, notes.strip() or f"Status updated to {new_status}", changed_by, now_iso),
        )
        conn.commit()
        return True, f"Claim {claim_id} updated from {old_status} to {new_status}."
    finally:
        conn.close()


def get_dashboard_metrics(db_path: Optional[str] = None) -> Dict[str, Any]:
    """Compute all factory dashboard KPIs and chart breakdowns directly from SQLite."""
    conn = get_connection(db_path)
    try:
        total_claims = conn.execute("SELECT COUNT(*) AS c FROM warranty_claims").fetchone()["c"]
        # Casting failures: all claims excluding Rejected (or total reported casting failures)
        reported_casting_failures = conn.execute(
            "SELECT COUNT(*) AS c FROM warranty_claims WHERE status != 'Rejected'"
        ).fetchone()["c"]
        pending_inspection = conn.execute(
            "SELECT COUNT(*) AS c FROM warranty_claims WHERE status IN ('Submitted', 'Under Review', 'Inspection Required')"
        ).fetchone()["c"]

        cost_row = conn.execute(
            "SELECT COALESCE(SUM(estimated_cost_inr), 0) AS total_cost FROM warranty_claims WHERE status != 'Rejected'"
        ).fetchone()
        total_warranty_cost = round(float(cost_row["total_cost"]), 2)

        months_row = conn.execute(
            "SELECT COUNT(DISTINCT substr(failure_date, 1, 7)) AS active_months FROM warranty_claims"
        ).fetchone()
        active_months = max(1, int(months_row["active_months"] or 1))
        monthly_warranty_cost = round(total_warranty_cost / active_months, 2)
        avg_cost_per_claim = round(
            total_warranty_cost / reported_casting_failures, 2
        ) if reported_casting_failures else 0.0

        units_row = conn.execute(
            "SELECT COALESCE(SUM(synthetic_units_dispatched), 0) AS total_units FROM pump_models"
        ).fetchone()
        total_dispatched_units = int(units_row["total_units"] or 0)
        failure_rate_pct = round(
            (reported_casting_failures / total_dispatched_units) * 100, 2
        ) if total_dispatched_units else 0.0

        avg_operating_months_row = conn.execute(
            "SELECT COALESCE(AVG(operating_duration_months), 0) AS avg_m FROM warranty_claims"
        ).fetchone()
        avg_operating_months = round(float(avg_operating_months_row["avg_m"]), 1)

        synthetic_count = conn.execute(
            "SELECT COUNT(*) AS c FROM warranty_claims WHERE is_synthetic = 1"
        ).fetchone()["c"]
        live_count = total_claims - synthetic_count

        # Failure location breakdown
        loc_rows = conn.execute(
            """
            SELECT failure_location, COUNT(*) AS cnt,
                   COALESCE(SUM(estimated_cost_inr), 0) AS cost_inr
            FROM warranty_claims
            GROUP BY failure_location
            ORDER BY cnt DESC, failure_location ASC
            """
        ).fetchall()
        failure_locations = [dict(r) for r in loc_rows]

        # Pump model breakdown joined with dispatched units
        model_rows = conn.execute(
            """
            SELECT pm.code AS pump_model, pm.name AS model_name,
                   pm.synthetic_units_dispatched AS units_dispatched,
                   COUNT(wc.id) AS failure_count,
                   COALESCE(SUM(wc.estimated_cost_inr), 0) AS total_cost_inr,
                   ROUND(COALESCE(AVG(wc.operating_duration_months), 0), 1) AS avg_months
            FROM pump_models pm
            LEFT JOIN warranty_claims wc ON wc.pump_model = pm.code
            GROUP BY pm.code
            ORDER BY failure_count DESC, pm.code ASC
            """
        ).fetchall()
        model_failures = []
        for r in model_rows:
            d = dict(r)
            d["failure_rate_pct"] = round(
                (d["failure_count"] / d["units_dispatched"]) * 100, 2
            ) if d["units_dispatched"] else 0.0
            model_failures.append(d)

        # Dealer-wise failures
        dealer_rows = conn.execute(
            """
            SELECT dealer_id, dealer_name,
                   COUNT(*) AS failure_count,
                   SUM(CASE WHEN failure_severity IN ('Critical', 'High') THEN 1 ELSE 0 END) AS high_critical_count,
                   COALESCE(SUM(estimated_cost_inr), 0) AS total_cost_inr,
                   MAX(failure_date) AS latest_failure_date
            FROM warranty_claims
            GROUP BY dealer_id, dealer_name
            ORDER BY failure_count DESC, total_cost_inr DESC
            """
        ).fetchall()
        dealer_failures = [dict(r) for r in dealer_rows]

        # Monthly failure trends
        monthly_rows = conn.execute(
            """
            SELECT substr(failure_date, 1, 7) AS month,
                   COUNT(*) AS failure_count,
                   COALESCE(SUM(estimated_cost_inr), 0) AS cost_inr
            FROM warranty_claims
            GROUP BY substr(failure_date, 1, 7)
            ORDER BY month ASC
            """
        ).fetchall()
        monthly_trends = [dict(r) for r in monthly_rows]

        # Severity distribution
        sev_rows = conn.execute(
            """
            SELECT failure_severity, COUNT(*) AS cnt
            FROM warranty_claims
            GROUP BY failure_severity
            """
        ).fetchall()
        sev_map = {r["failure_severity"]: r["cnt"] for r in sev_rows}
        severity_distribution = [
            {"severity": s, "count": sev_map.get(s, 0)}
            for s in ["Critical", "High", "Medium", "Low"]
        ]

        # Status distribution
        status_rows = conn.execute(
            """
            SELECT status, COUNT(*) AS cnt
            FROM warranty_claims
            GROUP BY status
            """
        ).fetchall()
        status_map = {r["status"]: r["cnt"] for r in status_rows}
        status_distribution = [{"status": s, "count": status_map.get(s, 0)} for s in CLAIM_STATUSES]

        # Serial number-wise claim history (grouped by serial number)
        serial_rows = conn.execute(
            """
            SELECT serial_number,
                   pump_model,
                   COUNT(*) AS claim_count,
                   GROUP_CONCAT(claim_id, ', ') AS claim_ids,
                   MIN(installation_date) AS installation_date,
                   MAX(failure_date) AS latest_failure_date,
                   GROUP_CONCAT(DISTINCT failure_location) AS locations,
                   MAX(status) AS latest_status,
                   COALESCE(SUM(estimated_cost_inr), 0) AS total_cost_inr
            FROM warranty_claims
            GROUP BY serial_number, pump_model
            ORDER BY claim_count DESC, latest_failure_date DESC
            """
        ).fetchall()
        serial_history = [dict(r) for r in serial_rows]

        return {
            "kpis": {
                "total_claims": total_claims,
                "reported_casting_failures": reported_casting_failures,
                "pending_inspection": pending_inspection,
                "total_warranty_cost_inr": total_warranty_cost,
                "monthly_warranty_cost_inr": monthly_warranty_cost,
                "active_months": active_months,
                "avg_cost_per_claim_inr": avg_cost_per_claim,
                "total_dispatched_units": total_dispatched_units,
                "failure_rate_pct": failure_rate_pct,
                "avg_operating_months": avg_operating_months,
                "synthetic_count": synthetic_count,
                "live_count": live_count,
                "baseline_annual_cost_inr": 800000.0,
                "baseline_monthly_cost_inr": 66666.67,
            },
            "failure_locations": failure_locations,
            "model_failures": model_failures,
            "dealer_failures": dealer_failures,
            "monthly_trends": monthly_trends,
            "severity_distribution": severity_distribution,
            "status_distribution": status_distribution,
            "serial_history": serial_history,
        }
    finally:
        conn.close()
