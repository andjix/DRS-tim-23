"""Upload routes: save an image and serve saved images."""

from typing import Tuple

from flask import Blueprint, Response, current_app, jsonify, request, send_from_directory

from app.auth.decorators import login_required
from app.services.upload_service import UploadService

uploads_bp = Blueprint("uploads", __name__, url_prefix="/api/uploads")


def _upload_service() -> UploadService:
    """Creates the service with the folder from the configuration."""
    return UploadService(current_app.config["UPLOAD_FOLDER"])


@uploads_bp.route("", methods=["POST"])
@login_required
def upload_image() -> Tuple[Response, int]:
    """Accepts multipart/form-data with the field "file"."""
    name = _upload_service().save_upload(request.files.get("file"))
    return jsonify({"path": name, "url": f"/api/uploads/{name}"}), 201


@uploads_bp.route("/<filename>", methods=["GET"])
def get_image(filename: str) -> Response:
    """Serves a saved image (public)."""
    return send_from_directory(_upload_service().upload_folder, filename)
