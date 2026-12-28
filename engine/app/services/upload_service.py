"""Image upload logic: save, check and delete files in the upload folder."""

import logging
import os
import uuid
from typing import Dict, Optional

from werkzeug.datastructures import FileStorage

from app.errors import ApiError
from app.models.comment import Comment
from app.models.trail import Trail
from app.models.user import User
from app.models.crossing import Crossing

logger = logging.getLogger(__name__)

# Allowed extension -> expected MIME type.
ALLOWED_TYPES: Dict[str, str] = {
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "png": "image/png",
    "webp": "image/webp",
}


class UploadService:
    """Images are kept on disk (Docker volume); the database stores only the file name."""

    def __init__(self, upload_folder: str) -> None:
        """Receives the upload folder from the configuration."""
        self.upload_folder = os.path.abspath(upload_folder)

    def save_upload(self, file: Optional[FileStorage]) -> str:
        """Saves the image under a new random name and returns that name."""
        if file is None or not file.filename:
            raise ApiError("Izaberite sliku", 400)

        extension = os.path.splitext(file.filename)[1].lower().lstrip(".")
        if extension not in ALLOWED_TYPES or file.mimetype != ALLOWED_TYPES[extension]:
            raise ApiError("Dozvoljene su samo slike: jpg, jpeg, png i webp", 400)

        os.makedirs(self.upload_folder, exist_ok=True)
        # The name sent by the user is never used (no "../" and no overwriting).
        name = f"{uuid.uuid4().hex}.{extension}"
        file.save(os.path.join(self.upload_folder, name))
        return name

    def image_exists(self, path: str) -> bool:
        """True if the path is a plain file name of a saved image."""
        if os.path.basename(path) != path:
            return False
        return os.path.isfile(os.path.join(self.upload_folder, path))

    def delete_upload(self, path: Optional[str]) -> None:
        """Deletes an image that nothing uses anymore; call it after the database commit."""
        if not path or not self.image_exists(path) or self._is_used(path):
            return
        try:
            os.remove(os.path.join(self.upload_folder, path))
        except OSError:
            logger.exception("Image %s was not deleted", path)

    @staticmethod
    def _is_used(path: str) -> bool:
        """True if a user, a trail, a comment or a crossing still points to the image."""
        return (
            User.query.filter_by(profile_image_path=path).first() is not None
            or Trail.query.filter_by(image_path=path).first() is not None
            or Comment.query.filter_by(image_path=path).first() is not None
            or Crossing.query.filter_by(image_path=path).first() is not None
        )