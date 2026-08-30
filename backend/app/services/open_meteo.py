from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from typing import Any

import httpx
import redis

WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
MARINE_URL = "https://marine-api.open-meteo.com/v1/marine"
CACHE_TTL_SECONDS = 600


def _redis_client() -> redis.Redis | None:
    try:
        from app.core.config import settings
        return redis.from_url(settings.redis_url, decode_responses=True)
    except Exception:
        return None


def _cached_json(key: str) -> dict[str, Any] | None:
    client = _redis_client()
    if client is None:
        return None
    try:
        value = client.get(key)
        return json.loads(value) if value else None
    except Exception:
        return None


def _set_cache(key: str, value: dict[str, Any], ttl: int = CACHE_TTL_SECONDS) -> None:
    client = _redis_client()
    if client is None:
        return
    try:
        client.setex(key, ttl, json.dumps(value))
    except Exception:
        pass


def _get_json(url: str, params: dict[str, Any]) -> dict[str, Any]:
    with httpx.Client(timeout=12.0) as client:
        response = client.get(url, params=params)
        response.raise_for_status()
        return response.json()


def get_current_weather(lat: float, lon: float) -> dict[str, Any]:
    cache_key = f"weather:current:{lat:.3f}:{lon:.3f}"
    cached = _cached_json(cache_key)
    if cached:
        cached["cached"] = True
        return cached

    params = {
        "latitude": lat,
        "longitude": lon,
        "current": ",".join([
            "temperature_2m",
            "relative_humidity_2m",
            "apparent_temperature",
            "precipitation",
            "rain",
            "showers",
            "weather_code",
            "cloud_cover",
            "pressure_msl",
            "surface_pressure",
            "wind_speed_10m",
            "wind_direction_10m",
            "wind_gusts_10m",
        ]),
        "timezone": "auto",
        "wind_speed_unit": "kmh",
    }
    raw = _get_json(WEATHER_URL, params)
    result = {
        "provider": "Open-Meteo",
        "source_url": WEATHER_URL,
        "latitude": raw.get("latitude"),
        "longitude": raw.get("longitude"),
        "timezone": raw.get("timezone"),
        "observed_at": raw.get("current", {}).get("time"),
        "current": raw.get("current", {}),
        "units": raw.get("current_units", {}),
        "cached": False,
    }
    _set_cache(cache_key, result)
    return result


def get_current_marine(lat: float, lon: float) -> dict[str, Any]:
    cache_key = f"marine:current:{lat:.3f}:{lon:.3f}"
    cached = _cached_json(cache_key)
    if cached:
        cached["cached"] = True
        return cached

    params = {
        "latitude": lat,
        "longitude": lon,
        "current": ",".join([
            "wave_height",
            "wave_direction",
            "wave_period",
            "sea_surface_temperature",
            "ocean_current_velocity",
            "ocean_current_direction",
        ]),
        "timezone": "auto",
        "cell_selection": "sea",
        "length_unit": "metric",
    }
    raw = _get_json(MARINE_URL, params)
    result = {
        "provider": "Open-Meteo Marine",
        "source_url": MARINE_URL,
        "latitude": raw.get("latitude"),
        "longitude": raw.get("longitude"),
        "timezone": raw.get("timezone"),
        "observed_at": raw.get("current", {}).get("time"),
        "current": raw.get("current", {}),
        "units": raw.get("current_units", {}),
        "cached": False,
    }
    _set_cache(cache_key, result)
    return result


def _nearest_hour_index(times: list[str], target_iso: str) -> int:
    target = datetime.fromisoformat(target_iso)
    parsed = [datetime.fromisoformat(t) for t in times]
    diffs = [abs((p - target).total_seconds()) for p in parsed]
    return diffs.index(min(diffs))


def _extract_hour(raw: dict[str, Any], target_iso: str) -> tuple[dict[str, Any], str]:
    hourly = raw.get("hourly", {})
    times = hourly.get("time", [])
    if not times:
        raise ValueError("Tahmin verisi bos döndü (tarih cok ileri/gecmis olabilir)")
    idx = _nearest_hour_index(times, target_iso)
    values = {k: v[idx] for k, v in hourly.items() if k != "time"}
    return values, times[idx]


def get_forecast_weather(lat: float, lon: float, target_iso: str) -> dict[str, Any]:
    """target_iso: 'YYYY-MM-DDTHH:MM' formatinda, konumun yerel saatiyle."""
    date_str = target_iso[:10]
    cache_key = f"weather:forecast:{lat:.3f}:{lon:.3f}:{date_str}"
    raw = _cached_json(cache_key)
    if raw is None:
        params = {
            "latitude": lat,
            "longitude": lon,
            "hourly": ",".join([
                "temperature_2m", "relative_humidity_2m", "apparent_temperature",
                "precipitation", "rain", "showers", "weather_code", "cloud_cover",
                "pressure_msl", "surface_pressure", "wind_speed_10m",
                "wind_direction_10m", "wind_gusts_10m",
            ]),
            "start_date": date_str, "end_date": date_str,
            "timezone": "auto", "wind_speed_unit": "kmh",
        }
        raw = _get_json(WEATHER_URL, params)
        _set_cache(cache_key, raw, ttl=1800)

    values, observed_at = _extract_hour(raw, target_iso)
    return {
        "provider": "Open-Meteo (tahmin)",
        "source_url": WEATHER_URL,
        "latitude": raw.get("latitude"),
        "longitude": raw.get("longitude"),
        "timezone": raw.get("timezone"),
        "observed_at": observed_at,
        "current": values,
        "units": raw.get("hourly_units", {}),
        "cached": False,
    }


def get_forecast_marine(lat: float, lon: float, target_iso: str) -> dict[str, Any]:
    date_str = target_iso[:10]
    cache_key = f"marine:forecast:{lat:.3f}:{lon:.3f}:{date_str}"
    raw = _cached_json(cache_key)
    if raw is None:
        params = {
            "latitude": lat,
            "longitude": lon,
            "hourly": ",".join([
                "wave_height", "wave_direction", "wave_period",
                "sea_surface_temperature", "ocean_current_velocity",
                "ocean_current_direction",
            ]),
            "start_date": date_str, "end_date": date_str,
            "timezone": "auto", "cell_selection": "sea", "length_unit": "metric",
        }
        raw = _get_json(MARINE_URL, params)
        _set_cache(cache_key, raw, ttl=1800)

    values, observed_at = _extract_hour(raw, target_iso)
    return {
        "provider": "Open-Meteo Marine (tahmin)",
        "source_url": MARINE_URL,
        "latitude": raw.get("latitude"),
        "longitude": raw.get("longitude"),
        "timezone": raw.get("timezone"),
        "observed_at": observed_at,
        "current": values,
        "units": raw.get("hourly_units", {}),
        "cached": False,
    }
