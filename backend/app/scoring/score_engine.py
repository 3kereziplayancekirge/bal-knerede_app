"""
score_engine.py  (V0.4.2 - sadece deniz/kiyi)

Sicaklik HARD min/max degerleri veritabanindaki species tablosundan
parametre olarak alinir. Tum turler artik deniz turu oldugu icin dalga
faktoru her zaman aktiftir (Marine API basarisiz olursa wave_height_m=None
gecilebilir, bu durumda motor o faktoru otomatik atlar - API hatalarina
karsi savunma amaclidir, tur bazli bir kural degildir).

DB'deki spot_species tablosundaki abundance_score/seasonal_score
'spot_fit' faktoru olarak dahil edilebilir (opsiyonel parametre).
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from app.scoring.species_data import BehaviorProfile, get_profile
from app.scoring.moon import get_moon_info


BASE_WEIGHTS = {
    "temperature": 0.24,
    "pressure": 0.15,
    "wind": 0.14,
    "wave": 0.14,
    "time_of_day": 0.12,
    "season": 0.07,
    "spot_fit": 0.07,   # DB'deki abundance/seasonal_score varsa kullanilir
    "moon_phase": 0.07,  # solunar teori - her zaman hesaplanabilir
}


@dataclass
class ScoreBreakdown:
    factor: str
    suitability: float
    weight: float
    note: str


@dataclass
class FishingScoreResult:
    species: str
    bite_score: int
    confidence: int
    recommended_technique: str
    species_note: str
    moon_phase_name: str
    moon_illumination_pct: float
    breakdown: list[ScoreBreakdown]


def _clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))


def _range_suitability(value: float, hard_min: float, opt_min: float,
                        opt_max: float, hard_max: float) -> float:
    if opt_min <= value <= opt_max:
        return 1.0
    if value < opt_min:
        if value <= hard_min:
            return 0.0
        return _clamp01((value - hard_min) / (opt_min - hard_min))
    if value >= hard_max:
        return 0.0
    return _clamp01((hard_max - value) / (hard_max - opt_max))


def _wind_suitability(wind_kmh: float, p: BehaviorProfile) -> float:
    if p.wind_optimal_min <= wind_kmh <= p.wind_optimal_max:
        return 1.0
    if wind_kmh < p.wind_optimal_min:
        return _clamp01(0.6 + 0.4 * (wind_kmh / max(p.wind_optimal_min, 1)))
    if wind_kmh >= p.wind_max_tolerable:
        return 0.0
    return _clamp01((p.wind_max_tolerable - wind_kmh) / (p.wind_max_tolerable - p.wind_optimal_max))


def _wave_suitability(wave_m: float, p: BehaviorProfile) -> float:
    if wave_m <= p.wave_optimal_max:
        return 1.0
    if wave_m >= p.wave_max_tolerable:
        return 0.0
    return _clamp01((p.wave_max_tolerable - wave_m) / (p.wave_max_tolerable - p.wave_optimal_max))


def _pressure_suitability(pressure_hpa: float, p: BehaviorProfile) -> float:
    baseline = 1013.0
    delta = baseline - pressure_hpa
    if delta <= 0:
        penalty = min(abs(delta) / 25.0, 1.0) * p.pressure_sensitivity
        return _clamp01(1.0 - 0.5 * penalty)
    bonus = min(delta / 15.0, 1.0) * p.pressure_sensitivity
    return _clamp01(0.7 + 0.3 * bonus)


def _time_of_day_period(dt: datetime) -> str:
    hour = dt.hour
    if 5 <= hour < 8:
        return "dawn"
    if 8 <= hour < 18:
        return "day"
    if 18 <= hour < 21:
        return "dusk"
    return "night"


def _time_of_day_suitability(dt: datetime, p: BehaviorProfile) -> float:
    period = _time_of_day_period(dt)
    if period in p.active_periods:
        return 1.0
    neighbors = {"dawn": ["night", "day"], "day": ["dawn", "dusk"],
                 "dusk": ["day", "night"], "night": ["dusk", "dawn"]}
    if any(n in p.active_periods for n in neighbors[period]):
        return 0.4
    return 0.15


def _season_suitability(dt: datetime, p: BehaviorProfile) -> float:
    if not p.active_months:
        return 1.0
    if dt.month in p.active_months:
        return 1.0
    diffs = [min(abs(dt.month - m), 12 - abs(dt.month - m)) for m in p.active_months]
    return 0.5 if min(diffs) == 1 else 0.1


def calculate_fishing_score(
    species_name: str,
    db_temp_min: float,
    db_temp_max: float,
    air_temperature_c: float,
    pressure_hpa: float,
    wind_speed_kmh: float,
    observed_at: datetime,
    water_temperature_c: Optional[float] = None,
    wave_height_m: Optional[float] = None,
    spot_db_score: Optional[float] = None,   # 0-100, DB'deki abundance/seasonal ortalaması
    data_completeness: float = 1.0,
) -> FishingScoreResult:
    profile = get_profile(species_name)

    reference_temp = water_temperature_c if water_temperature_c is not None else air_temperature_c
    temp_score = _range_suitability(
        reference_temp, db_temp_min, profile.optimal_temp_min,
        profile.optimal_temp_max, db_temp_max,
    )
    pressure_score = _pressure_suitability(pressure_hpa, profile)
    wind_score = _wind_suitability(wind_speed_kmh, profile)
    time_score = _time_of_day_suitability(observed_at, profile)
    season_score = _season_suitability(observed_at, profile)

    # Dalga verisi normalde her zaman gelir (tum turler deniz turu).
    # None ise (Marine API cagrisi basarisiz oldugu icin) sadece bu
    # faktoru devre disi birakip agirligini digerlerine dagitiyoruz -
    # bu bir API-hata toleransidir, tur bazli bir kural degildir.
    wave_score = None
    if wave_height_m is not None:
        wave_score = _wave_suitability(wave_height_m, profile)

    spot_score = (spot_db_score / 100.0) if spot_db_score is not None else None
    moon_info = get_moon_info(observed_at)

    active: dict[str, float] = {
        "temperature": temp_score, "pressure": pressure_score,
        "wind": wind_score, "time_of_day": time_score, "season": season_score,
        "moon_phase": moon_info.suitability,
    }
    if wave_score is not None:
        active["wave"] = wave_score
    if spot_score is not None:
        active["spot_fit"] = spot_score

    total_weight = sum(BASE_WEIGHTS[k] for k in active)
    normalized_weights = {k: BASE_WEIGHTS[k] / total_weight for k in active}

    notes = {
        "temperature": f"Su sıcaklığı referansı {reference_temp}°C "
                        f"(DB sınırı {db_temp_min}-{db_temp_max}°C, ideal {profile.optimal_temp_min}-{profile.optimal_temp_max}°C)",
        "pressure": f"Basınç {pressure_hpa} hPa",
        "wind": f"Rüzgar {wind_speed_kmh} km/h (ideal {profile.wind_optimal_min}-{profile.wind_optimal_max})",
        "wave": f"Dalga {wave_height_m} m" if wave_height_m is not None else "",
        "time_of_day": f"Saat dilimi: {_time_of_day_period(observed_at)}",
        "season": f"Ay: {observed_at.month}",
        "spot_fit": f"Mera geçmiş verisi skoru: {spot_db_score}/100" if spot_db_score is not None else "",
        "moon_phase": f"{moon_info.phase_name} (aydınlanma %{moon_info.illumination_pct}) — solunar teoriye göre",
    }

    breakdown = [
        ScoreBreakdown(factor, round(score, 2), round(normalized_weights[factor], 3), notes[factor])
        for factor, score in active.items()
    ]

    weighted_sum = sum(score * normalized_weights[f] for f, score in active.items())
    bite_score = round(weighted_sum * 100)

    suitabilities = list(active.values())
    spread = max(suitabilities) - min(suitabilities)
    consistency = 1.0 - min(spread, 1.0) * 0.3
    confidence = round(_clamp01(data_completeness * consistency) * 100)

    return FishingScoreResult(
        species=species_name, bite_score=bite_score, confidence=confidence,
        recommended_technique=profile.shore_technique,
        species_note=profile.note,
        moon_phase_name=moon_info.phase_name,
        moon_illumination_pct=moon_info.illumination_pct,
        breakdown=breakdown,
    )
