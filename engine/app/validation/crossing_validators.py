"""Input checks for trail log entries."""

from typing import Any, Dict

from app.models.crossing import WEATHER_CONDITIONS
from app.validation.trail_validators import clean_image_path
from app.validation.validators import clean_choice, clean_date, clean_number, raise_if_errors


def validate_crossing(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validates a new or edited crossing; the keys match the Crossing columns."""
    errors: Dict[str, str] = {}
    cleaned = {
        # clean_date does not accept a date in the future.
        "crossed_on": clean_date(data, "crossed_on", errors),
        "duration_minutes": clean_number(data, "duration_minutes", errors, 1, 2880, integer=True),
        "distance_km": clean_number(data, "distance_km", errors, 0.1, 200),
        "weather": clean_choice(data, "weather", errors, WEATHER_CONDITIONS),
        "image_path": clean_image_path(data, "image_path", errors),
    }
    raise_if_errors(errors)
    return cleaned
