"""Public routes about trail authors."""

from typing import Tuple

from flask import Blueprint, Response, current_app, jsonify

from app.services.report_service import ReportService

authors_bp = Blueprint("authors", __name__, url_prefix="/api/authors")


@authors_bp.route("/top", methods=["GET"])
def top_authors() -> Tuple[Response, int]:
    """Five best authors: {items, cached}; "cached" shows if the list came from Redis."""
    service = ReportService(
        current_app.config["TOP_AUTHORS_CACHE_SECONDS"],
        current_app.config["REPORT_TIMEOUT_SECONDS"],
    )
    items, cached = service.top_authors()
    return jsonify({"items": items, "cached": cached}), 200
