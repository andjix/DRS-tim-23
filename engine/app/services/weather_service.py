"""Weather on the highest point of a trail (Open-Meteo, no API key).

Only the Engine calls the weather API, never the client. The forecast is kept in
Redis twice: a fresh copy (30 min) and a backup copy (6 h) for when the API is down.
The circuit breaker stops the calls for a while if the API keeps failing.
"""

import json
import logging
from typing import Any, Dict, List, Mapping, Optional

import redis
import requests
from redis.exceptions import RedisError

from app.cache import keys
from app.cache.circuit_breaker import CircuitBreaker, CircuitOpenError
from app.extensions import redis_client

logger = logging.getLogger(__name__)

UNAVAILABLE_MESSAGE = "Prognoza trenutno nije dostupna"
STALE_MESSAGE = "Podaci možda nisu aktuelni"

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

    def __init__(
        self,
        redis_conn: redis.Redis,
        http_client: Any,
        breaker: CircuitBreaker,
        api_url: str,
        timeout_seconds: int,
        cache_ttl_seconds: int,
        backup_ttl_seconds: int,
    ) -> None:
        """Receives Redis and the HTTP client (the requests module), so a test can pass fake ones."""
        self.redis_conn = redis_conn
        self.http_client = http_client
        self.breaker = breaker
        self.api_url = api_url
        self.timeout_seconds = timeout_seconds
        self.cache_ttl_seconds = cache_ttl_seconds
        self.backup_ttl_seconds = backup_ttl_seconds

    def get_forecast(self, lat: float, lon: float) -> Dict[str, Any]:
        """Current weather and the next three days; never raises if the API is down.

        Order: fresh copy from the cache, then the API, then the backup copy.
        """
        cached = self._read(keys.weather(lat, lon))
        if cached is not None:
            return {"available": True, "source": "cache", "stale": False, **cached}

        try:
            forecast = self.breaker.call(self._fetch, lat, lon)
        except WeatherApiError as e:
            logger.warning("Weather API is not available: %s", e)
            return self._from_backup(lat, lon)
        except CircuitOpenError as e:
            # The API was not called at all, so the visitor does not wait for a timeout.
            logger.info("Weather API was skipped: %s", e)
            return self._from_backup(lat, lon)

        self._save(lat, lon, forecast)
        return {"available": True, "source": "live", "stale": False, **forecast}

    def _from_backup(self, lat: float, lon: float) -> Dict[str, Any]:
        """Backup copy marked as stale, or a message if there is no copy."""
        backup = self._read(keys.weather_backup(lat, lon))
        if backup is None:
            return {"available": False, "message": UNAVAILABLE_MESSAGE}
        return {
            "available": True,
            "source": "backup",
            "stale": True,
            "message": STALE_MESSAGE,
            **backup,
        }

    def _read(self, key: str) -> Optional[Dict[str, Any]]:
        """Reads a forecast from Redis; if Redis is down, it is the same as an empty cache."""
        try:
            value = self.redis_conn.get(key)
        except RedisError as e:
            logger.warning("Weather cache is not available: %s", e)
            return None
        return None if value is None else json.loads(value)

    def _save(self, lat: float, lon: float, forecast: Dict[str, Any]) -> None:
        """Saves the forecast under both keys; each one expires by its own TTL."""
        value = json.dumps(forecast)
        try:
            self.redis_conn.set(keys.weather(lat, lon), value, ex=self.cache_ttl_seconds)
            self.redis_conn.set(keys.weather_backup(lat, lon), value, ex=self.backup_ttl_seconds)
        except RedisError as e:
            logger.warning("Forecast was not cached: %s", e)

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


def create_weather_breaker(config: Mapping[str, Any]) -> CircuitBreaker:
    """Builds the circuit breaker of the weather API from the configuration."""
    return CircuitBreaker(
        redis_conn=redis_client.conn,
        failure_threshold=config["BREAKER_FAILURE_THRESHOLD"],
        open_seconds=config["BREAKER_OPEN_SECONDS"],
    )


def create_weather_service(config: Mapping[str, Any]) -> WeatherService:
    """Builds the service from the application configuration (used by the routes)."""
    return WeatherService(
        redis_conn=redis_client.conn,
        http_client=requests,
        breaker=create_weather_breaker(config),
        api_url=config["WEATHER_API_URL"],
        timeout_seconds=config["WEATHER_API_TIMEOUT_SECONDS"],
        cache_ttl_seconds=config["WEATHER_CACHE_TTL_SECONDS"],
        backup_ttl_seconds=config["WEATHER_BACKUP_TTL_SECONDS"],
    )


def invalidate_weather(lat: float, lon: float) -> None:
    """Deletes both copies of the forecast, after an author moves the peak of a trail.

    Call it after the commit: the trail is already saved, so a Redis error is
    only logged (the copies then expire by their TTL).
    """
    try:
        redis_client.conn.delete(keys.weather(lat, lon), keys.weather_backup(lat, lon))
    except RedisError as e:
        logger.warning("Weather cache was not deleted: %s", e)
