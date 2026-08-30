from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from app.db.database import get_connection


def _parse_time(value: str | None) -> datetime:
    if not value:
        return datetime.now(timezone.utc)
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def persist_conditions(lat: float, lon: float, weather: dict[str, Any], marine: dict[str, Any]) -> None:
    wc = weather.get("current", {})
    mc = marine.get("current", {})
    weather_time = _parse_time(weather.get("observed_at"))
    marine_time = _parse_time(marine.get("observed_at"))

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO weather_observations
                (observed_at, location, air_temperature_c, humidity_percent,
                 pressure_hpa, wind_speed_kmh, wind_direction_deg, wind_gust_kmh,
                 cloud_cover_percent, precipitation_mm, source_name)
                VALUES (%s, ST_SetSRID(ST_MakePoint(%s,%s),4326)::geography,
                        %s,%s,%s,%s,%s,%s,%s,%s,%s)
                """,
                (
                    weather_time, lon, lat,
                    wc.get("temperature_2m"), wc.get("relative_humidity_2m"),
                    wc.get("pressure_msl"), wc.get("wind_speed_10m"),
                    wc.get("wind_direction_10m"), wc.get("wind_gusts_10m"),
                    wc.get("cloud_cover"), wc.get("precipitation"),
                    "Open-Meteo",
                ),
            )
            cur.execute(
                """
                INSERT INTO water_conditions
                (observed_at, location, water_temperature_c, wave_height_m,
                 wave_period_s, current_speed_ms, source_name)
                VALUES (%s, ST_SetSRID(ST_MakePoint(%s,%s),4326)::geography,
                        %s,%s,%s,%s,%s)
                """,
                (
                    marine_time, lon, lat,
                    mc.get("sea_surface_temperature"), mc.get("wave_height"),
                    mc.get("wave_period"), _kmh_to_ms(mc.get("ocean_current_velocity")),
                    "Open-Meteo Marine",
                ),
            )


def _kmh_to_ms(value: float | None) -> float | None:
    if value is None:
        return None
    return float(value) / 3.6
