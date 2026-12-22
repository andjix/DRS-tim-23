"""Input checks for trails (same rules as on the client, PLAN_RADA.md chapter 2.11).

Uses the shared clean_* helpers from validators.py, so every error message and
the error format are the same as in the rest of the API.
"""

from typing import Any, Dict, List, Optional
from flask import current_app
from app.models.rating import RATING_MAX, RATING_MIN
from app.models.trail import DIFFICULTIES, TRAIL_TYPES
from app.services.upload_service import UploadService
from app.validation.validators import (
    clean_bool,
    clean_choice,
    clean_number,
    clean_text,
    raise_if_errors,
)

STEPS_MIN = 1
STEPS_MAX = 30
LONG_TEXT_MAX_LENGTH = 2000
FLAGS = ("is_marked", "has_water_source", "has_mountain_hut", "kid_friendly", "pets_allowed")


def clean_image_path(data: Dict[str, Any], field: str, errors: Dict[str, str]) -> Optional[str]:
    """Optional image path returned by the upload route (only the file name, no folders)."""
    value = clean_text(data, field, errors, 255, required=False)
    if value is None:
        return None
    # The path must be a plain file name, so it can never point outside the upload folder.
    if "/" in value or "\\" in value or ".." in value:
        errors[field] = "Putanja slike nije ispravna"
        return None
    if not UploadService(current_app.config["UPLOAD_FOLDER"]).image_exists(value):
        errors[field] = "Slika ne postoji"
        return None
    return value


def clean_steps(data: Dict[str, Any], errors: Dict[str, str]) -> List[Dict[str, str]]:
    """Route description by sections: a list of {title, description}, in the order of the route."""
    steps = data.get("steps")
    if not isinstance(steps, list) or not steps:
        errors["steps"] = f"Unesite bar {STEPS_MIN} deonicu"
        return []
    if len(steps) > STEPS_MAX:
        errors["steps"] = f"Najviše {STEPS_MAX} deonica"
        return []

    cleaned = []
    for index, step in enumerate(steps):
        if not isinstance(step, dict):
            errors[f"steps.{index}"] = "Deonica nije ispravna"
            continue
        # Errors of one step are collected under keys like "steps.0.title".
        step_errors: Dict[str, str] = {}
        title = clean_text(step, "title", step_errors, 150)
        description = clean_text(step, "description", step_errors, LONG_TEXT_MAX_LENGTH)
        for field, message in step_errors.items():
            errors[f"steps.{index}.{field}"] = message
        cleaned.append({"title": title, "description": description})
    return cleaned


def validate_trail(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validates the whole trail form (new trail and edit) and returns cleaned data.

    The keys of the result are the same as the columns of the Trail model, plus "steps".
    """
    errors: Dict[str, str] = {}
    cleaned = {
        "name": clean_text(data, "name", errors, 200),
        "mountain_range": clean_text(data, "mountain_range", errors, 100),
        "trail_type": clean_choice(data, "trail_type", errors, TRAIL_TYPES),
        "length_km": clean_number(data, "length_km", errors, 0.1, 200),
        "elevation_gain_m": clean_number(data, "elevation_gain_m", errors, 0, 9000, integer=True),
        "highest_point_m": clean_number(data, "highest_point_m", errors, 0, 8849, integer=True),
        "peak_lat": clean_number(data, "peak_lat", errors, -90, 90),
        "peak_lon": clean_number(data, "peak_lon", errors, -180, 180),
        "season": clean_text(data, "season", errors, 100),
        "start_time_of_day": clean_text(data, "start_time_of_day", errors, 50),
        "estimated_duration_min": clean_number(
            data, "estimated_duration_min", errors, 1, 2880, integer=True
        ),
        "difficulty": clean_choice(data, "difficulty", errors, DIFFICULTIES),
        "group_size": clean_text(data, "group_size", errors, 50),
        "equipment": clean_text(data, "equipment", errors, LONG_TEXT_MAX_LENGTH),
        "image_path": clean_image_path(data, "image_path", errors),
        "steps": clean_steps(data, errors),
    }
    for flag in FLAGS:
        cleaned[flag] = clean_bool(data, flag, errors)

    raise_if_errors(errors)
    return cleaned


def validate_rating(data: Dict[str, Any]) -> int:
    """Rating is a whole number from 1 to 5."""
    errors: Dict[str, str] = {}
    value = clean_number(data, "value", errors, RATING_MIN, RATING_MAX, integer=True)
    raise_if_errors(errors)
    return value


def validate_comment(data: Dict[str, Any]) -> Dict[str, Any]:
    """Comment: title, text and an optional image from the trail."""
    errors: Dict[str, str] = {}
    cleaned = {
        "title": clean_text(data, "title", errors, 150),
        "text": clean_text(data, "text", errors, LONG_TEXT_MAX_LENGTH),
        "image_path": clean_image_path(data, "image_path", errors),
    }
    raise_if_errors(errors)
    return cleaned


def validate_page(value: Optional[int]) -> int:
    """Page number from the query string; anything missing or below 1 means the first page."""
    if value is None or value < 1:
        return 1
    return value

