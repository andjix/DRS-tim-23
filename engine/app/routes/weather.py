"""Weather routes. They are separate from the trail detail, so a weather error never breaks it."""

from typing import Tuple

from flask import Blueprint, Response, current_app, jsonify

from app.extensions import db
from app.services.trail_service import TrailService
from app.services.weather_service import create_weather_service

weather_bp = Blueprint("weather", __name__, url_prefix="/api")


@weather_bp.route("/trails/<int:trail_id>/weather", methods=["GET"])
def get_trail_weather(trail_id: int) -> Tuple[Response, int]:
    """Weather on the highest point of the trail (public); 200 even if the weather API is down."""
    trail = TrailService().get_trail(trail_id)
    lat, lon = float(trail.peak_lat), float(trail.peak_lon)
    # The database connection is returned before the slow call, so waiting for
    # the weather API does not take connections from other requests.
    db.session.close()
    return jsonify(create_weather_service(current_app.config).get_forecast(lat, lon)), 200
