"""Images of the test trails: copied from app/seed/images into the upload folder.

The files are part of the project, so `flask seed` works without the internet.
"""

import logging
import os
import shutil
from typing import Optional

from flask import current_app

logger = logging.getLogger(__name__)

IMAGES_FOLDER = os.path.join(os.path.dirname(__file__), "images")


def copy_seed_image(filename: str) -> Optional[str]:
    """Copies one image into the upload folder and returns the name for image_path.

    The name is always the same, so a new `flask seed` overwrites the old copy.
    A trail may have no image, so a missing file only leaves the trail without one.
    """
    source = os.path.join(IMAGES_FOLDER, filename)
    if not os.path.isfile(source):
        logger.warning("Seed image %s is missing", filename)
        return None

    upload_folder = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_folder, exist_ok=True)
    name = f"seed-{filename}"
    shutil.copyfile(source, os.path.join(upload_folder, name))
    return name
