"""Flask application for the Smart Warranty Claim Management & Casting Failure Analysis System."""

import io
import os
import sys
import uuid
from typing import Any, Dict, List, Optional

from flask import (
    Flask,
    Response,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    send_from_directory,
    url_for,
)
from PIL import Image, UnidentifiedImageError
from werkzeug.utils import secure_filename

WCS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(WCS_DIR)
REPORTS_DIR = os.path.join(PROJECT_ROOT, "reports")

if WCS_DIR not in sys.path:
    sys.path.insert(0, WCS_DIR)
if REPORTS_DIR not in sys.path:
    sys.path.insert(0, REPORTS_DIR)

from database import (  # noqa: E402
    DEFAULT_DB_PATH,
    create_claim,
    get_claim_detail,
    get_dashboard_metrics,
    init_db,
    list_claims,
    update_claim_status,
)
from models.claim_model import (  # noqa: E402
    CLAIM_STATUSES,
    FAILURE_LOCATIONS,
    FAILURE_SEVERITIES,
    OPERATING_CONDITIONS,
    PUMP_MODELS,
    ClaimValidationError,
    validate_claim_payload,
)
from weekly_failure_report import (  # noqa: E402
    build_weekly_report_data,
    export_claims_to_csv,
    generate_weekly_pdf,
)

ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}


def _allowed_extension(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_IMAGE_EXTENSIONS


def _validate_and_save_photos(files: List[Any], upload_folder: str) -> List[Dict[str, Any]]:
    """Verify uploaded files are valid images and store them with UUID-prefixed safe names."""
    os.makedirs(upload_folder, exist_ok=True)
    saved: List[Dict[str, Any]] = []

    valid_files = [f for f in files if f and getattr(f, "filename", "").strip()]
    if not valid_files:
        raise ValueError("Please upload at least one photograph of the damaged impeller housing.")

    if len(valid_files) > 6:
        raise ValueError("Maximum 6 photographs may be uploaded per warranty claim.")

    for file_storage in valid_files:
        orig_name = secure_filename(file_storage.filename)
        if not orig_name or not _allowed_extension(orig_name):
            raise ValueError(
                f"Unsupported file type '{file_storage.filename}'. Allowed formats: PNG, JPG, JPEG, WEBP."
            )

        raw_bytes = file_storage.read()
        if not raw_bytes:
            raise ValueError(f"Uploaded file '{file_storage.filename}' is empty.")
        if len(raw_bytes) > 5 * 1024 * 1024:
            raise ValueError(f"File '{file_storage.filename}' exceeds the 5 MB per-image limit.")

        # Verify actual image binary structure using Pillow
        try:
            with Image.open(io.BytesIO(raw_bytes)) as img:
                img.verify()
        except (UnidentifiedImageError, Exception) as exc:
            raise ValueError(f"File '{file_storage.filename}' is not a valid image.") from exc

        ext = orig_name.rsplit(".", 1)[1].lower()
        stored_name = f"{uuid.uuid4().hex}_{orig_name}"
        if not stored_name.lower().endswith(f".{ext}"):
            stored_name = f"{stored_name}.{ext}"

        dest_path = os.path.join(upload_folder, stored_name)
        with open(dest_path, "wb") as out:
            out.write(raw_bytes)

        saved.append(
            {
                "original_filename": orig_name,
                "stored_filename": stored_name,
                "file_size_bytes": len(raw_bytes),
            }
        )

    return saved


def create_app(test_config: Optional[Dict[str, Any]] = None) -> Flask:
    """Create and configure the Flask application instance."""
    app = Flask(
        __name__,
        template_folder=os.path.join(WCS_DIR, "templates"),
        static_folder=os.path.join(WCS_DIR, "static"),
    )
    app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY", "dev-warranty-claim-system-local")
    app.config["DB_PATH"] = DEFAULT_DB_PATH
    app.config["UPLOAD_FOLDER"] = os.path.join(WCS_DIR, "uploads")
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB request cap
    app.config["SEED_DEMO"] = True

    if test_config:
        app.config.update(test_config)

    init_db(db_path=app.config["DB_PATH"], seed_demo=app.config["SEED_DEMO"])

    @app.context_processor
    def inject_globals() -> Dict[str, Any]:
        return {
            "pump_models": PUMP_MODELS,
            "claim_statuses": CLAIM_STATUSES,
            "failure_severities": FAILURE_SEVERITIES,
            "failure_locations": FAILURE_LOCATIONS,
            "operating_conditions": OPERATING_CONDITIONS,
        }

    @app.route("/")
    def index() -> str:
        metrics = get_dashboard_metrics(db_path=app.config["DB_PATH"])
        recent_claims = list_claims(db_path=app.config["DB_PATH"])[:6]
        return render_template("index.html", metrics=metrics, recent_claims=recent_claims)

    @app.route("/submit-claim", methods=["GET", "POST"])
    def submit_claim() -> Any:
        if request.method == "GET":
            return render_template("submit_claim.html", form_data={}, errors={})

        form_data = request.form.to_dict()
        errors: Dict[str, str] = {}
        cleaned: Optional[Dict[str, Any]] = None

        try:
            cleaned = validate_claim_payload(form_data)
        except ClaimValidationError as exc:
            errors.update(exc.errors)

        uploaded_files = request.files.getlist("photos")
        photo_records: List[Dict[str, Any]] = []
        if not errors:
            try:
                photo_records = _validate_and_save_photos(
                    uploaded_files, app.config["UPLOAD_FOLDER"]
                )
            except ValueError as exc:
                errors["photos"] = str(exc)
        else:
            # Still check if photos were attached so we can give complete feedback
            has_any = any(f and getattr(f, "filename", "").strip() for f in uploaded_files)
            if not has_any:
                errors["photos"] = "Please upload at least one photograph of the damaged impeller housing."

        if errors or cleaned is None:
            flash("Please correct the highlighted validation errors before submitting.", "danger")
            return render_template("submit_claim.html", form_data=form_data, errors=errors), 400

        claim_id = create_claim(cleaned, photo_records, db_path=app.config["DB_PATH"])
        flash(f"Warranty claim {claim_id} submitted successfully.", "success")
        return redirect(url_for("claim_submitted", claim_id=claim_id))

    @app.route("/claim-submitted/<claim_id>")
    def claim_submitted(claim_id: str) -> Any:
        claim = get_claim_detail(claim_id, db_path=app.config["DB_PATH"])
        if not claim:
            flash(f"Claim '{claim_id}' was not found.", "danger")
            return redirect(url_for("claims_list"))
        return render_template("claim_confirmation.html", claim=claim)

    @app.route("/claims")
    def claims_list() -> str:
        filters = {
            "query": request.args.get("q", ""),
            "status": request.args.get("status", ""),
            "severity": request.args.get("severity", ""),
            "pump_model": request.args.get("pump_model", ""),
            "start_date": request.args.get("start_date", ""),
            "end_date": request.args.get("end_date", ""),
        }
        claims = list_claims(**filters, db_path=app.config["DB_PATH"])
        return render_template("claims_list.html", claims=claims, filters=filters)

    @app.route("/claims/<claim_id>")
    def claim_detail(claim_id: str) -> Any:
        claim = get_claim_detail(claim_id, db_path=app.config["DB_PATH"])
        if not claim:
            flash(f"Claim '{claim_id}' was not found.", "danger")
            return redirect(url_for("claims_list"))
        return render_template("claim_detail.html", claim=claim)

    @app.route("/claims/<claim_id>/status", methods=["POST"])
    def change_claim_status(claim_id: str) -> Any:
        new_status = request.form.get("status", "").strip()
        notes = request.form.get("reviewer_notes", "").strip()
        changed_by = request.form.get("changed_by", "Factory QA Admin").strip() or "Factory QA Admin"
        raw_cost = request.form.get("estimated_cost_inr", "").strip()

        est_cost: Optional[float] = None
        if raw_cost:
            try:
                est_cost = float(raw_cost)
                if est_cost < 0:
                    raise ValueError("Cost cannot be negative")
            except ValueError:
                flash("Estimated warranty cost must be a valid non-negative number.", "danger")
                return redirect(url_for("claim_detail", claim_id=claim_id))

        ok, msg = update_claim_status(
            claim_id=claim_id,
            new_status=new_status,
            notes=notes,
            changed_by=changed_by,
            estimated_cost_inr=est_cost,
            db_path=app.config["DB_PATH"],
        )
        flash(msg, "success" if ok else "danger")
        return redirect(url_for("claim_detail", claim_id=claim_id))

    @app.route("/dashboard")
    def dashboard() -> str:
        metrics = get_dashboard_metrics(db_path=app.config["DB_PATH"])
        return render_template("dashboard.html", metrics=metrics)

    @app.route("/api/dashboard")
    def api_dashboard() -> Response:
        metrics = get_dashboard_metrics(db_path=app.config["DB_PATH"])
        return jsonify(metrics)

    @app.route("/reports")
    def reports_view() -> str:
        start_date = request.args.get("start_date") or None
        end_date = request.args.get("end_date") or None
        try:
            report = build_weekly_report_data(
                start_date=start_date,
                end_date=end_date,
                db_path=app.config["DB_PATH"],
            )
        except ValueError:
            flash("Invalid date format supplied. Reverted to latest reporting week.", "warning")
            report = build_weekly_report_data(db_path=app.config["DB_PATH"])
        return render_template("reports.html", report=report)

    @app.route("/reports/pdf")
    def download_report_pdf() -> Response:
        start_date = request.args.get("start_date") or None
        end_date = request.args.get("end_date") or None
        report = build_weekly_report_data(
            start_date=start_date,
            end_date=end_date,
            db_path=app.config["DB_PATH"],
        )
        pdf_bytes = generate_weekly_pdf(report)
        filename = f"weekly_failure_report_{report['start_date']}_to_{report['end_date']}.pdf"
        return Response(
            pdf_bytes,
            mimetype="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    @app.route("/reports/csv")
    def download_report_csv() -> Response:
        start_date = request.args.get("start_date") or None
        end_date = request.args.get("end_date") or None
        scope = request.args.get("scope", "range")
        if scope == "all":
            rows = list_claims(db_path=app.config["DB_PATH"])
            filename = "all_warranty_claims_export.csv"
        else:
            report = build_weekly_report_data(
                start_date=start_date,
                end_date=end_date,
                db_path=app.config["DB_PATH"],
            )
            rows = report["serial_details"]
            filename = f"weekly_failure_export_{report['start_date']}_to_{report['end_date']}.csv"
        csv_text = export_claims_to_csv(rows)
        return Response(
            csv_text,
            mimetype="text/csv; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    @app.route("/uploads/<path:filename>")
    def serve_upload(filename: str) -> Any:
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

    @app.errorhandler(413)
    def file_too_large(_err: Any) -> Any:
        flash("Total uploaded image size exceeds the 16 MB limit.", "danger")
        return redirect(url_for("submit_claim"))

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="127.0.0.1", port=port, debug=False)
