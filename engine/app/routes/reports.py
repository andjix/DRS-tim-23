"""Admin route that creates the PDF report."""

from datetime import date
from io import BytesIO

from flask import Blueprint, Response, current_app, send_file

from app.auth.decorators import role_required
from app.models.user import ROLE_ADMIN
from app.services.report_service import ReportService

reports_bp = Blueprint("reports", __name__, url_prefix="/api/admin/reports")


@reports_bp.route("", methods=["POST"])
@role_required(ROLE_ADMIN)
def create_report() -> Response:
    """Creates a new report and returns it as a PDF file; 503 if it was not built."""
    service = ReportService(
        current_app.config["TOP_AUTHORS_CACHE_SECONDS"],
        current_app.config["REPORT_TIMEOUT_SECONDS"],
    )
    pdf = service.create_report()
    return send_file(
        BytesIO(pdf),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"izvestaj-{date.today().isoformat()}.pdf",
    )
