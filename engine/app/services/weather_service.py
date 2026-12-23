"""Weather on the highest point of a trail (Open-Meteo, no API key).

Only the Engine calls the weather API, never the client.
"""

import logging
from typing import Any, Dict, List, Mapping, Optional

import requests

logger = logging.getLogger(__name__)

UNAVAILABLE_MESSAGE = "Prognoza trenutno nije dostupna"

# Today + the next three days (Open-Meteo counts today as the first day).
FORECAST_DAYS = 4

CURRENT_FIELDS = "temperature_2m,wind_speed_10m,precipitation,visibility,weather_code"
DAILY_FIELDS = (
    "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max"
)


class WeatherApiError(Exception):
    """The weather API did not answer in time or its answer is not usable."""


class WeatherService:
    """Returns the forecast for the given coordinates."""

    def __init__(self, http_client: Any, api_url: str, timeout_seconds: int) -> None:
        """Receives the HTTP client (the requests module), so a test can pass a fake one."""
        self.http_client = http_client
        self.api_url = api_url
        self.timeout_seconds = timeout_seconds

    def get_forecast(self, lat: float, lon: float) -> Dict[str, Any]:
        """Current weather and the next three days; never raises if the API is down."""
        try:
            forecast = self._fetch(lat, lon)
        except WeatherApiError as e:
            logger.warning("Weather API is not available: %s", e)
            return {"available": False, "message": UNAVAILABLE_MESSAGE}
        return {"available": True, "source": "live", **forecast}

    def _fetch(self, lat: float, lon: float) -> Dict[str, Any]:
        """Calls Open-Meteo; every failure becomes WeatherApiError."""
        params = {
            "latitude": lat,
            "longitude": lon,
            "current": CURRENT_FIELDS,
            "daily": DAILY_FIELDS,
            "forecast_days": FORECAST_DAYS,
            "wind_speed_unit": "kmh",
            "timezone": "auto",
        }
        try:
            response = self.http_client.get(
                self.api_url, params=params, timeout=self.timeout_seconds
            )
            response.raise_for_status()
            return self._parse(response.json())
        except requests.RequestException as e:
            # No connection, timeout or an error status (4xx, 5xx).
            raise WeatherApiError(str(e)) from e
        except (KeyError, IndexError, TypeError, ValueError) as e:
            # The API answered, but not in the expected format.
            raise WeatherApiError(f"Unexpected answer: {e!r}") from e

    @staticmethod
    def _parse(data: Dict[str, Any]) -> Dict[str, Any]:
        """Keeps only the values that the trail page shows."""
        current = data["current"]
        return {
            "current": {
                "time": current["time"],
                "temperature_c": current["temperature_2m"],
                "wind_kmh": current["wind_speed_10m"],
                "precipitation_mm": current["precipitation"],
                "visibility_km": WeatherService._to_km(current["visibility"]),
                "weather_code": current["weather_code"],
            },
            "days": WeatherService._parse_days(data["daily"]),
        }

    @staticmethod
    def _parse_days(daily: Dict[str, List[Any]]) -> List[Dict[str, Any]]:
        """Open-Meteo sends one list per value; this makes one dict per day, without today."""
        return [
            {
                "date": daily["time"][index],
                "temperature_max_c": daily["temperature_2m_max"][index],
                "temperature_min_c": daily["temperature_2m_min"][index],
                "precipitation_mm": daily["precipitation_sum"][index],
                "wind_max_kmh": daily["wind_speed_10m_max"][index],
                "weather_code": daily["weather_code"][index],
            }
            for index in range(1, FORECAST_DAYS)
        ]

    @staticmethod
    def _to_km(meters: Optional[float]) -> Optional[float]:
        """Visibility comes in meters and may be missing (null)."""
        return None if meters is None else round(meters / 1000, 1)


def create_weather_service(config: Mapping[str, Any]) -> WeatherService:
    """Builds the service from the application configuration (used by the routes)."""
    return WeatherService(
        http_client=requests,
        api_url=config["WEATHER_API_URL"],
        timeout_seconds=config["WEATHER_API_TIMEOUT_SECONDS"],
    )
