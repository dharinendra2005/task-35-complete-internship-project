"""Automated Weekly Casting Failure Report Generator (Dashboard summary, CSV, and PDF).

Reads directly from the warranty_claims SQLite database and produces:
1. Structured weekly failure analytics dict (for web UI and reports)
2. CSV export with explicit data_label column
3. Multi-section PDF report using ReportLab + Matplotlib chart

Note: Statistical patterns in this report highlight field trends for engineering
review and do not by themselves prove physical root cause without metallurgical,
dimensional, FEA, or CFD validation.
"""

import argparse
import csv
import io
import os
import sqlite3
import sys
from collections import Counter
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
WCS_DIR = os.path.join(PROJECT_ROOT, "warranty_claim_system")
if WCS_DIR not in sys.path:
    sys.path.insert(0, WCS_DIR)

from database import DEFAULT_DB_PATH, get_connection, init_db  # noqa: E402

GENERATED_REPORTS_DIR = os.path.join(CURRENT_DIR, "generated_reports")
SAMPLE_CSV_PATH = os.path.join(CURRENT_DIR, "sample_failure_data.csv")


def _default_week_bounds(conn: sqlite3.Connection) -> Tuple[str, str]:
    """Return a 7-day reporting window ending on the latest recorded failure_date (or today)."""
    row = conn.execute("SELECT MAX(failure_date) AS max_dt FROM warranty_claims").fetchone()
    max_dt_str = row["max_dt"] if row and row["max_dt"] else datetime.now().strftime("%Y-%m-%d")
    end_dt = datetime.strptime(max_dt_str, "%Y-%m-%d")
    start_dt = end_dt - timedelta(days=6)
    return start_dt.strftime("%Y-%m-%d"), end_dt.strftime("%Y-%m-%d")


def _compute_breakdown(rows: List[Dict[str, Any]], key: str) -> List[Dict[str, Any]]:
    total = len(rows)
    counts: Counter = Counter()
    costs: Dict[str, float] = {}
    for r in rows:
        k = r.get(key) or "Unspecified"
        counts[k] += 1
        costs[k] = costs.get(k, 0.0) + float(r.get("estimated_cost_inr") or 0.0)
    result = []
    for label, cnt in counts.most_common():
        pct = round((cnt / total) * 100, 1) if total else 0.0
        result.append(
            {
                "label": label,
                "count": cnt,
                "share_pct": pct,
                "cost_inr": round(costs[label], 2),
            }
        )
    return result


def build_weekly_report_data(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Compile all 12 required weekly failure report sections from SQLite."""
    target_db = db_path or DEFAULT_DB_PATH
    conn = get_connection(target_db)
    try:
        if not start_date or not end_date:
            def_start, def_end = _default_week_bounds(conn)
            start_date = start_date or def_start
            end_date = end_date or def_end

        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        if end_dt < start_dt:
            start_dt, end_dt = end_dt, start_dt
            start_date = start_dt.strftime("%Y-%m-%d")
            end_date = end_dt.strftime("%Y-%m-%d")

        period_days = (end_dt - start_dt).days + 1
        prev_end_dt = start_dt - timedelta(days=1)
        prev_start_dt = prev_end_dt - timedelta(days=period_days - 1)
        prev_start_date = prev_start_dt.strftime("%Y-%m-%d")
        prev_end_date = prev_end_dt.strftime("%Y-%m-%d")

        current_rows = [
            dict(r)
            for r in conn.execute(
                """
                SELECT * FROM warranty_claims
                WHERE failure_date BETWEEN ? AND ?
                ORDER BY failure_date DESC, id DESC
                """,
                (start_date, end_date),
            ).fetchall()
        ]

        prev_rows = [
            dict(r)
            for r in conn.execute(
                """
                SELECT * FROM warranty_claims
                WHERE failure_date BETWEEN ? AND ?
                ORDER BY failure_date DESC, id DESC
                """,
                (prev_start_date, prev_end_date),
            ).fetchall()
        ]

        all_rows = [
            dict(r)
            for r in conn.execute(
                "SELECT * FROM warranty_claims ORDER BY failure_date DESC, id DESC"
            ).fetchall()
        ]
    finally:
        conn.close()

    total_claims_week = len(current_rows)
    new_casting_cases = sum(1 for r in current_rows if r["status"] != "Rejected")
    prev_claims_count = len(prev_rows)
    prev_casting_cases = sum(1 for r in prev_rows if r["status"] != "Rejected")

    count_delta = total_claims_week - prev_claims_count
    if prev_claims_count > 0:
        pct_change = round((count_delta / prev_claims_count) * 100, 1)
    else:
        pct_change = 100.0 if total_claims_week > 0 else 0.0

    week_cost = round(sum(float(r["estimated_cost_inr"] or 0.0) for r in current_rows if r["status"] != "Rejected"), 2)
    prev_week_cost = round(sum(float(r["estimated_cost_inr"] or 0.0) for r in prev_rows if r["status"] != "Rejected"), 2)
    cost_delta = round(week_cost - prev_week_cost, 2)
    avg_claim_cost = round(week_cost / new_casting_cases, 2) if new_casting_cases else 0.0

    # Cumulative metrics across all records for broader context
    cum_non_rejected = [r for r in all_rows if r["status"] != "Rejected"]
    cum_total_cost = round(sum(float(r["estimated_cost_inr"] or 0.0) for r in cum_non_rejected), 2)
    cum_avg_cost = round(cum_total_cost / len(cum_non_rejected), 2) if cum_non_rejected else 0.0

    # Annualized run rate from current period (if period_days >= 1)
    annualized_run_rate = round((week_cost / max(1, period_days)) * 365.0, 2)

    location_analysis = _compute_breakdown(current_rows, "failure_location")
    model_analysis = _compute_breakdown(current_rows, "pump_model")
    dealer_analysis = _compute_breakdown(current_rows, "dealer_name")
    severity_analysis = _compute_breakdown(current_rows, "failure_severity")

    # Observed pattern calculations (current window + cumulative reference)
    outlet_locations = {"Outlet Flange / Neck", "Outlet Volute Tongue", "Discharge Nozzle Root"}
    outlet_week_count = sum(1 for r in current_rows if r["failure_location"] in outlet_locations)
    outlet_week_pct = round((outlet_week_count / total_claims_week) * 100, 1) if total_claims_week else 0.0

    six_to_ten_week = sum(
        1 for r in current_rows if 6.0 <= float(r["operating_duration_months"] or 0.0) <= 10.0
    )
    six_to_ten_pct = round((six_to_ten_week / total_claims_week) * 100, 1) if total_claims_week else 0.0

    cum_outlet_count = sum(1 for r in all_rows if r["failure_location"] in outlet_locations)
    cum_outlet_pct = round((cum_outlet_count / len(all_rows)) * 100, 1) if all_rows else 0.0
    cum_six_to_ten = sum(
        1 for r in all_rows if 6.0 <= float(r["operating_duration_months"] or 0.0) <= 10.0
    )
    cum_six_to_ten_pct = round((cum_six_to_ten / len(all_rows)) * 100, 1) if all_rows else 0.0

    patterns: List[str] = []
    if total_claims_week > 0:
        patterns.append(
            f"Outlet-region concentration (reporting window): {outlet_week_count} of {total_claims_week} "
            f"claims ({outlet_week_pct}%) occurred around the outlet flange/neck, volute tongue, or discharge nozzle root."
        )
        patterns.append(
            f"Service-life clustering (reporting window): {six_to_ten_week} of {total_claims_week} "
            f"claims ({six_to_ten_pct}%) failed within the 6.0 to 10.0 month operating duration window."
        )
        top_cond = _compute_breakdown(current_rows, "operating_conditions")
        if top_cond:
            patterns.append(
                f"Primary reported duty condition: '{top_cond[0]['label']}' accounted for "
                f"{top_cond[0]['count']} claims ({top_cond[0]['share_pct']}%)."
            )
    else:
        patterns.append("No claims were recorded in the selected reporting window.")

    patterns.append(
        f"Cumulative database context ({len(all_rows)} total records): {cum_outlet_pct}% outlet-region "
        f"location share and {cum_six_to_ten_pct}% occurring between 6 and 10 months of service. "
        "Note: Statistical field clustering highlights where to inspect and does not by itself prove physical root cause."
    )

    priorities: List[str] = [
        "1. Immediate Non-Destructive Testing (NDT) & wall-thickness ultrasonic check on returned outlet-neck castings from the top affected models while preserving existing pattern geometry.",
        "2. Batch traceability review of Coimbatore foundry pouring temperature and core-setting tolerances for serial numbers failing within 6-10 months.",
        "3. Scope FEA stress-concentration review at the outlet flange transition fillet and CFD pressure-pulsation review at the volute tongue, constrained to existing casting patterns and machining fixtures.",
        "4. Expedite dealer inspection closure for pending Critical and High severity claims to recover physical crack samples before field disposal.",
    ]

    synthetic_in_window = sum(1 for r in current_rows if r.get("is_synthetic") == 1)
    live_in_window = total_claims_week - synthetic_in_window

    return {
        "reporting_week": f"{start_date} to {end_date}",
        "start_date": start_date,
        "end_date": end_date,
        "period_days": period_days,
        "previous_week": f"{prev_start_date} to {prev_end_date}",
        "total_claims_received": total_claims_week,
        "new_casting_failures": new_casting_cases,
        "cumulative_total_claims": len(all_rows),
        "comparison": {
            "previous_count": prev_claims_count,
            "previous_casting_cases": prev_casting_cases,
            "count_delta": count_delta,
            "pct_change": pct_change,
            "current_cost_inr": week_cost,
            "previous_cost_inr": prev_week_cost,
            "cost_delta_inr": cost_delta,
        },
        "cost_estimation": {
            "weekly_estimated_cost_inr": week_cost,
            "avg_cost_per_claim_inr": avg_claim_cost,
            "annualized_run_rate_inr": annualized_run_rate,
            "baseline_annual_cost_inr": 800000.0,
            "baseline_monthly_cost_inr": 66666.67,
            "cumulative_total_cost_inr": cum_total_cost,
            "cumulative_avg_cost_inr": cum_avg_cost,
        },
        "location_analysis": location_analysis,
        "model_analysis": model_analysis,
        "dealer_analysis": dealer_analysis,
        "severity_analysis": severity_analysis,
        "serial_details": current_rows,
        "observed_patterns": patterns,
        "investigation_priorities": priorities,
        "data_composition": {
            "synthetic_count": synthetic_in_window,
            "live_count": live_in_window,
        },
    }


def export_claims_to_csv(
    claims: List[Dict[str, Any]],
    output_path: Optional[str] = None,
) -> str:
    """Export claim rows to CSV string (and optionally write to disk)."""
    fieldnames = [
        "claim_id",
        "data_label",
        "dealer_id",
        "dealer_name",
        "contact_number",
        "email_address",
        "customer_name",
        "customer_location",
        "pump_model",
        "serial_number",
        "manufacturing_date",
        "installation_date",
        "failure_date",
        "operating_duration",
        "operating_duration_months",
        "failure_location",
        "crack_description",
        "operating_conditions",
        "failure_severity",
        "status",
        "estimated_cost_inr",
        "additional_comments",
        "created_at",
    ]
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    for row in claims:
        writer.writerow(row)
    csv_text = buf.getvalue()

    if output_path:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", newline="", encoding="utf-8") as f:
            f.write(csv_text)
    return csv_text


def export_sample_failure_csv(db_path: Optional[str] = None, output_path: str = SAMPLE_CSV_PATH) -> str:
    """Write all synthetic demonstration records from SQLite to reports/sample_failure_data.csv."""
    conn = get_connection(db_path)
    try:
        rows = [
            dict(r)
            for r in conn.execute(
                "SELECT * FROM warranty_claims WHERE is_synthetic = 1 ORDER BY failure_date ASC, id ASC"
            ).fetchall()
        ]
    finally:
        conn.close()
    export_claims_to_csv(rows, output_path=output_path)
    return output_path


def _create_report_chart(report: Dict[str, Any]) -> Optional[io.BytesIO]:
    """Render a clean horizontal bar chart of failure locations for PDF embedding."""
    locs = report.get("location_analysis", [])
    if not locs:
        return None
    labels = [item["label"] for item in locs][::-1]
    counts = [item["count"] for item in locs][::-1]

    fig, ax = plt.subplots(figsize=(6.4, 2.4), dpi=160)
    bars = ax.barh(labels, counts, color="#1D4ED8", height=0.55)
    ax.set_xlabel("Reported Claims (Count)", fontsize=8.5, color="#334155")
    ax.set_title(
        f"Failure Location Distribution ({report['reporting_week']})",
        fontsize=9.5,
        fontweight="bold",
        color="#0F172A",
        pad=8,
    )
    ax.tick_params(axis="both", labelsize=8, colors="#334155")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.xaxis.grid(True, linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    max_c = max(counts) if counts else 1
    ax.set_xlim(0, max_c + 1)
    for bar in bars:
        w = bar.get_width()
        ax.text(w + 0.12, bar.get_y() + bar.get_height() / 2, f"{int(w)}", va="center", fontsize=8, color="#0F172A")
    plt.tight_layout()

    img_buf = io.BytesIO()
    fig.savefig(img_buf, format="png")
    plt.close(fig)
    img_buf.seek(0)
    return img_buf


def generate_weekly_pdf(
    report: Dict[str, Any],
    output_path: Optional[str] = None,
) -> bytes:
    """Generate a formatted industrial PDF report from weekly report data."""
    pdf_buf = io.BytesIO()
    doc = SimpleDocTemplate(
        pdf_buf,
        pagesize=A4,
        leftMargin=14 * mm,
        rightMargin=14 * mm,
        topMargin=14 * mm,
        bottomMargin=14 * mm,
        title=f"Weekly Casting Failure Report ({report['reporting_week']})",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontSize=15,
        leading=19,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#475569"),
        spaceAfter=10,
    )
    h2_style = ParagraphStyle(
        "SectionH2",
        parent=styles["Heading2"],
        fontSize=11,
        leading=14,
        textColor=colors.HexColor("#1E3A8A"),
        spaceBefore=10,
        spaceAfter=5,
    )
    body_style = ParagraphStyle(
        "BodySmall",
        parent=styles["Normal"],
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#1E293B"),
        spaceAfter=4,
    )
    notice_style = ParagraphStyle(
        "Notice",
        parent=styles["Normal"],
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#7C2D12"),
        backColor=colors.HexColor("#FEF3C7"),
        borderPadding=6,
        spaceAfter=8,
    )

    elements: List[Any] = []
    elements.append(
        Paragraph("WEEKLY IMPELLER HOUSING CASTING FAILURE ANALYSIS REPORT", title_style)
    )
    elements.append(
        Paragraph(
            f"Coimbatore Pump Manufacturing QA | Reporting Week: <b>{report['reporting_week']}</b> "
            f"| Comparison Window: {report['previous_week']} | Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            subtitle_style,
        )
    )

    if report["data_composition"]["synthetic_count"] > 0:
        elements.append(
            Paragraph(
                f"<b>DATA TRANSPARENCY NOTICE:</b> {report['data_composition']['synthetic_count']} of "
                f"{report['total_claims_received']} records in this period are labeled "
                "<b>SYNTHETIC DEMONSTRATION DATA</b> for system evaluation, alongside "
                f"{report['data_composition']['live_count']} live portal submissions.",
                notice_style,
            )
        )

    # 1. KPI Summary Table
    elements.append(Paragraph("1. Executive Weekly Summary & Previous Week Comparison", h2_style))
    comp = report["comparison"]
    cost = report["cost_estimation"]
    delta_sign = "+" if comp["count_delta"] > 0 else ""
    cost_sign = "+" if comp["cost_delta_inr"] > 0 else ""

    kpi_data = [
        ["Metric", "Current Window", "Previous Window / Baseline", "Variance / Context"],
        [
            "Total Claims Received",
            str(report["total_claims_received"]),
            str(comp["previous_count"]),
            f"{delta_sign}{comp['count_delta']} ({delta_sign}{comp['pct_change']}%)",
        ],
        [
            "New Casting Failure Cases (Valid)",
            str(report["new_casting_failures"]),
            str(comp["previous_casting_cases"]),
            f"Cumulative DB Total: {report['cumulative_total_claims']}",
        ],
        [
            "Estimated Weekly Warranty Cost",
            f"INR {cost['weekly_estimated_cost_inr']:,.2f}",
            f"INR {comp['previous_cost_inr']:,.2f}",
            f"{cost_sign}INR {comp['cost_delta_inr']:,.2f}",
        ],
        [
            "Average Cost per Valid Claim",
            f"INR {cost['avg_cost_per_claim_inr']:,.2f}",
            f"Cumulative Avg: INR {cost['cumulative_avg_cost_inr']:,.2f}",
            f"Baseline: INR {cost['baseline_monthly_cost_inr']:,.2f}/mo",
        ],
    ]
    kpi_table = Table(kpi_data, colWidths=[52 * mm, 38 * mm, 46 * mm, 46 * mm])
    kpi_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    elements.append(kpi_table)
    elements.append(Spacer(1, 6))

    # Embedded chart
    chart_buf = _create_report_chart(report)
    if chart_buf:
        elements.append(Image(chart_buf, width=172 * mm, height=64 * mm))
        elements.append(Spacer(1, 4))

    # Helper to render compact breakdown tables
    def _breakdown_table(title: str, items: List[Dict[str, Any]], col1: str) -> None:
        elements.append(Paragraph(title, h2_style))
        if not items:
            elements.append(Paragraph("No records in the selected date range.", body_style))
            return
        rows = [[col1, "Claims", "Share (%)", "Est. Cost (INR)"]]
        for it in items:
            rows.append(
                [
                    it["label"],
                    str(it["count"]),
                    f"{it['share_pct']}%",
                    f"INR {it['cost_inr']:,.2f}",
                ]
            )
        t = Table(rows, colWidths=[82 * mm, 26 * mm, 30 * mm, 44 * mm])
        t.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                    ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        elements.append(t)

    _breakdown_table("2. Failure Location Analysis", report["location_analysis"], "Failure Location")
    _breakdown_table("3. Pump Model-Wise Analysis", report["model_analysis"], "Pump Model")
    _breakdown_table("4. Dealer-Wise Analysis", report["dealer_analysis"], "Dealer Name")
    _breakdown_table("5. Failure Severity Distribution", report["severity_analysis"], "Severity Level")

    # 6. Serial Number Details
    elements.append(Paragraph("6. Serial Number & Claim Details (Reporting Window)", h2_style))
    serials = report["serial_details"]
    if not serials:
        elements.append(Paragraph("No serial number failures recorded in this period.", body_style))
    else:
        s_rows = [["Claim ID", "Serial No.", "Model", "Failure Date", "Duration", "Location", "Severity", "Status"]]
        for r in serials:
            s_rows.append(
                [
                    r["claim_id"],
                    r["serial_number"],
                    r["pump_model"],
                    r["failure_date"],
                    r["operating_duration"],
                    r["failure_location"][:20],
                    r["failure_severity"],
                    r["status"],
                ]
            )
        st = Table(
            s_rows,
            colWidths=[22 * mm, 24 * mm, 22 * mm, 20 * mm, 19 * mm, 33 * mm, 18 * mm, 24 * mm],
        )
        st.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 7.2),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                    ("TOPPADDING", (0, 0), (-1, -1), 3.5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
                ]
            )
        )
        elements.append(st)

    # 7. Observed Patterns & Recommended Investigation Priorities
    elements.append(Paragraph("7. Frequently Observed Failure Patterns", h2_style))
    for pat in report["observed_patterns"]:
        elements.append(Paragraph(f"• {pat}", body_style))

    elements.append(Paragraph("8. Recommended Engineering Investigation Priorities", h2_style))
    for prio in report["investigation_priorities"]:
        elements.append(Paragraph(prio, body_style))

    elements.append(Spacer(1, 6))
    elements.append(
        Paragraph(
            "<i>Disclaimer: This software report aggregates warranty records to support early defect detection. "
            "Field correlations do not establish physical root cause without destructive/NDT metallurgical "
            "inspection, FEA structural analysis, and CFD hydraulic validation constrained to existing casting "
            "patterns and machining fixtures.</i>",
            ParagraphStyle(
                "Disclaimer",
                parent=styles["Normal"],
                fontSize=7.5,
                leading=10,
                textColor=colors.HexColor("#475569"),
            ),
        )
    )

    doc.build(elements)
    pdf_bytes = pdf_buf.getvalue()
    if output_path:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "wb") as f:
            f.write(pdf_bytes)
    return pdf_bytes


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Weekly Pump Casting Failure Report")
    parser.add_argument("--start", dest="start_date", help="Start date YYYY-MM-DD", default=None)
    parser.add_argument("--end", dest="end_date", help="End date YYYY-MM-DD", default=None)
    parser.add_argument("--db", dest="db_path", help="Path to SQLite DB", default=None)
    args = parser.parse_args()

    init_db(db_path=args.db_path, seed_demo=True)
    report = build_weekly_report_data(
        start_date=args.start_date,
        end_date=args.end_date,
        db_path=args.db_path,
    )

    os.makedirs(GENERATED_REPORTS_DIR, exist_ok=True)
    pdf_out = os.path.join(GENERATED_REPORTS_DIR, "sample_weekly_failure_report.pdf")
    csv_out = os.path.join(GENERATED_REPORTS_DIR, "sample_weekly_failure_export.csv")

    generate_weekly_pdf(report, output_path=pdf_out)
    export_claims_to_csv(report["serial_details"], output_path=csv_out)
    export_sample_failure_csv(db_path=args.db_path, output_path=SAMPLE_CSV_PATH)

    print(f"Reporting Week : {report['reporting_week']}")
    print(f"Claims in Week : {report['total_claims_received']} (Previous: {report['comparison']['previous_count']})")
    print(f"PDF Generated  : {pdf_out}")
    print(f"CSV Generated  : {csv_out}")
    print(f"Sample CSV     : {SAMPLE_CSV_PATH}")


if __name__ == "__main__":
    main()
