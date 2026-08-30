"""
app/api/predictions.py  (V0.4.2 - sadece deniz/kiyi)

V0.2/V0.3'teki demo skor mantigi yerine gercek kural-tabanli
Fishing Score Engine'i kullanir. Kapsam: SADECE deniz + SADECE
kiyidan erisilebilir meralar (fishing_spots.access_type = 'shore').
Tekne gerektiren ('boat') meralar bu asamada haric tutulur.

Bagimliliklar:
  - Hava/deniz verisi: app.services.open_meteo (V0.3, gercek Open-Meteo)
  - Tur davranis parametreleri: app.scoring.species_data
  - Skor hesaplama: app.scoring.score_engine

NOT: Bu dosyayi mevcut app/api/predictions.py'nin YERINE koyun.
score_engine.py ve species_data.py dosyalarini app/scoring/ klasorune
koydugunuzu varsayiyoruz (icine bos bir __init__.py eklemeyi unutmayin).
"""

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, HTTPException, Query

from app.db.database import get_connection
from app.services.open_meteo import (
    get_current_marine, get_current_weather,
    get_forecast_marine, get_forecast_weather,
)
from app.scoring.score_engine import calculate_fishing_score
from app.scoring.species_data import BEHAVIOR_PROFILES
from app.scoring.gear_data import get_gear
from app.scoring.legal_data import get_legal_info, GENERAL_NOTE as LEGAL_GENERAL_NOTE, SOURCE_URL as LEGAL_SOURCE_URL
from app.scoring.bait_data import get_bait_options

router = APIRouter(prefix='/api/fishing', tags=['Fishing Advice'])


# Genel "bolge" arama ozelligi icin: nokta atisi koordinat yerine
# kullanicinin "Marmara Denizi" gibi genel bir alan girmesine izin verir.
# Sinirlar, OSM'den veri cektigimiz bolgesel sorgularla uyumludur.
SEA_REGIONS = {
    "marmara":   (40.20, 26.70, 41.25, 29.90),
    "ege":       (36.60, 25.80, 40.50, 27.60),
    "akdeniz":   (35.80, 27.60, 37.20, 36.60),
    "karadeniz": (40.90, 27.50, 42.10, 42.05),
}
REGION_ALIASES = {
    "marmara": "marmara", "marmara denizi": "marmara", "istanbul bogazi": "marmara",
    "bogaz": "marmara", "istanbul": "marmara", "tekirdag": "marmara", "bursa": "marmara",
    "ege": "ege", "ege denizi": "ege", "izmir": "ege", "mugla": "ege", "aydin": "ege", "balikesir": "ege",
    "akdeniz": "akdeniz", "akdeniz denizi": "akdeniz", "antalya": "akdeniz", "mersin": "akdeniz", "adana": "akdeniz", "hatay": "akdeniz",
    "karadeniz": "karadeniz", "karadeniz denizi": "karadeniz", "samsun": "karadeniz",
    "trabzon": "karadeniz", "ordu": "karadeniz", "rize": "karadeniz", "sinop": "karadeniz", "zonguldak": "karadeniz",
}
GRID_DEG = 0.3  # yaklasik 30km'lik hucreler - hava/deniz API cagrisi sayisini sinirlar


def _normalize_tr(s: str) -> str:
    s = s.lower().strip()
    return s.translate(str.maketrans("çğıöşü", "cgiosu"))


def _resolve_region(text: str):
    norm = _normalize_tr(text)
    for alias in sorted(REGION_ALIASES, key=len, reverse=True):
        if alias in norm:
            key = REGION_ALIASES[alias]
            return SEA_REGIONS[key], key
    return None, None


def _log_predictions(cur, log_rows: list[tuple], model_name: str = "rule_based", model_version: str = "0.4.2"):
    """
    log_rows: (species_id, spot_id, prediction_time, bite_score, confidence_score) tuple listesi.
    model_predictions tablosuna toplu insert yapar - ileride catch_events ile
    karsilastirilip tahmin dogruluk oranini olcmek icin kullanilacak.
    Hata durumunda sessizce gecer (loglama basarisiz olsa bile ana istek etkilenmemeli).
    """
    if not log_rows:
        return
    try:
        cur.executemany('''
            INSERT INTO model_predictions
                (model_name, model_version, species_id, spot_id, prediction_time, bite_score, confidence_score)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        ''', [
            (model_name, model_version, sid, spid, pt, bs, cs)
            for (sid, spid, pt, bs, cs) in log_rows
        ])
    except Exception:
        pass


def _build_entry(species_name: str, r: dict, wc: dict, mc: dict, observed_at: datetime) -> dict:
    spot_avg = (float(r['abundance_score']) + float(r['seasonal_score'])) / 2
    score_result = calculate_fishing_score(
        species_name=species_name,
        db_temp_min=float(r['min_temperature_c']),
        db_temp_max=float(r['max_temperature_c']),
        air_temperature_c=wc.get('temperature_2m', 20.0),
        pressure_hpa=wc.get('pressure_msl', 1013.0),
        wind_speed_kmh=wc.get('wind_speed_10m', 10.0),
        observed_at=observed_at,
        water_temperature_c=mc.get('sea_surface_temperature'),
        wave_height_m=mc.get('wave_height'),
        spot_db_score=spot_avg,
        data_completeness=1.0 if mc else 0.7,
    )
    entry = {
        'spot_id': str(r['id']),
        'spot_name': r['name'],
        'lat': r['lat'],
        'lon': r['lon'],
        'bite_score': score_result.bite_score,
        'confidence': score_result.confidence,
        'recommended_technique': score_result.recommended_technique,
        'moon_phase': score_result.moon_phase_name,
        'moon_illumination_pct': score_result.moon_illumination_pct,
        'average_depth_m': float(r['average_depth_m']) if r['average_depth_m'] is not None else None,
    }
    if score_result.species_note:
        entry['species_note'] = score_result.species_note
    gear = get_gear(species_name)
    if gear:
        entry['gear'] = {
            'hook_size': gear.hook_size, 'line_mm': gear.line_mm,
            'leader_mm': gear.leader_mm, 'knot': gear.knot,
            'bait_options': get_bait_options(species_name),
        }
    legal = get_legal_info(species_name)
    if legal:
        entry['legal'] = {
            'min_size_cm': legal.min_size_cm, 'daily_limit': legal.daily_limit,
            'confidence': legal.confidence, 'note': legal.note,
        }
    return entry


@router.get('/search-by-species')
def search_by_species(
    species: str = Query(..., description="Hedef tur, orn. 'Levrek'"),
    region: str | None = Query(None, description="Genel bolge: Marmara Denizi, Ege Denizi, Akdeniz, Karadeniz"),
    south: float | None = Query(None, description="Ozel bbox: guney sinir enlemi"),
    west: float | None = Query(None, description="Ozel bbox: bati sinir boylami"),
    north: float | None = Query(None, description="Ozel bbox: kuzey sinir enlemi"),
    east: float | None = Query(None, description="Ozel bbox: dogu sinir boylami"),
    at: str | None = Query(None, description="YYYY-MM-DDTHH:MM, verilmezse su anki durum kullanilir"),
    limit: int = Query(20, ge=1, le=50),
):
    """
    Iki modda calisir:
      1) region='Marmara Denizi' gibi genel deniz adi ile - onceden
         tanimli genis SEA_REGIONS sinirlarini kullanir.
      2) south/west/north/east verilirse - ozel/dar bir bolge (orn. bir
         il/ilce sinirlari, Nominatim'den gelen bounding box) kullanilir.
         Bu, "Tekirdag" gibi sehir bazli aramalar icin buyuk deniz
         bolgesinden cok daha dar ve isabetli sonuc verir.
    """
    match_species = next((k for k in BEHAVIOR_PROFILES if k.lower() == species.strip().lower()), None)
    if not match_species:
        raise HTTPException(
            status_code=404,
            detail=f"Tur bulunamadi: '{species}'. Mevcut turleri gormek icin /api/guide adresine bakabilirsiniz.",
        )

    region_key = None
    if south is not None and west is not None and north is not None and east is not None:
        bbox = (south, west, north, east)
        region_key = region or "özel bölge"
    elif region:
        bbox, region_key = _resolve_region(region)
        if not bbox:
            raise HTTPException(
                status_code=400,
                detail=f"Bolge taninamadi: '{region}'. Desteklenen bolgeler: Marmara Denizi, Ege Denizi, Akdeniz, Karadeniz.",
            )
    else:
        raise HTTPException(status_code=400, detail="'region' veya (south,west,north,east) parametrelerinden biri gerekli.")

    south, west, north, east = bbox

    observed_at = datetime.now(timezone.utc)
    used_forecast = False
    if at:
        try:
            observed_at = datetime.fromisoformat(at)
        except ValueError:
            raise HTTPException(status_code=400, detail="'at' formati gecersiz. Beklenen: YYYY-MM-DDTHH:MM")
        used_forecast = True

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute('''
                SELECT s.id, s.name, s.average_depth_m, sp.id AS species_id,
                       ST_Y(s.location::geometry) AS lat, ST_X(s.location::geometry) AS lon,
                       sp.min_temperature_c, sp.max_temperature_c,
                       ss.abundance_score, ss.seasonal_score
                FROM fishing_spots s
                JOIN spot_species ss ON ss.spot_id = s.id
                JOIN species sp ON sp.id = ss.species_id
                WHERE s.water_type = 'sea' AND s.access_type = 'shore'
                  AND lower(sp.common_name_tr) = lower(%s)
                  AND ST_Y(s.location::geometry) BETWEEN %s AND %s
                  AND ST_X(s.location::geometry) BETWEEN %s AND %s
                LIMIT 3000
            ''', (match_species, south, north, west, east))
            rows = cur.fetchall()

    if not rows:
        return {'count': 0, 'total_candidates': 0, 'species': match_species, 'region': region_key, 'recommendations': []}

    def cell_key(lat, lon):
        return (round(lat / GRID_DEG) * GRID_DEG, round(lon / GRID_DEG) * GRID_DEG)

    cells: dict[tuple, list] = {}
    for r in rows:
        cells.setdefault(cell_key(r['lat'], r['lon']), []).append(r)

    result = []
    for (clat, clon), spot_rows in cells.items():
        try:
            weather = get_forecast_weather(clat, clon, at) if used_forecast else get_current_weather(clat, clon)
            wc = weather.get('current', {})
        except Exception:
            wc = {}
        try:
            marine = get_forecast_marine(clat, clon, at) if used_forecast else get_current_marine(clat, clon)
            mc = marine.get('current', {})
        except Exception:
            mc = {}

        for r in spot_rows:
            result.append(_build_entry(match_species, r, wc, mc, observed_at))

    result.sort(key=lambda x: x['bite_score'], reverse=True)
    top = result[:limit]

    # Sadece kullaniciya GOSTERILEN (top) sonuclari logla - binlerce
    # aday meranin tamamini loglamak gereksiz yazma yukü yaratir.
    if top:
        species_id = rows[0]['species_id']
        with get_connection() as conn:
            with conn.cursor() as cur:
                _log_predictions(cur, [
                    (species_id, e['spot_id'], observed_at, e['bite_score'], e['confidence'])
                    for e in top
                ])

    return {
        'count': len(top),
        'total_candidates': len(rows),
        'species': match_species,
        'region': region_key,
        'query_time': observed_at.isoformat(),
        'forecast_used': used_forecast,
        'recommendations': top,
    }


@router.get('/multi-day')
def multi_day_comparison(
    spot_id: str = Query(..., description="fishing_spots.id (onceki bir /advice veya /search-by-species sonucundan alinabilir)"),
    species: str = Query(..., description="Hedef tur"),
    hour: int = Query(18, ge=0, le=23, description="Her gun kontrol edilecek saat (0-23)"),
    days: int = Query(7, ge=1, le=14, description="Kac gun ileriye bakilacak (Open-Meteo ucretsiz tahmin siniri ~16 gun)"),
):
    """
    Tek bir mera + tur icin, onumuzdeki N gun boyunca (her gun ayni saatte)
    skorun nasil degistigini gosterir. "Bu hafta hangi gun gitsem" sorusuna
    cevap verir. Gunluk sonuclar tarihe gore siralidir (skora gore degil).
    """
    match_species = next((k for k in BEHAVIOR_PROFILES if k.lower() == species.strip().lower()), None)
    if not match_species:
        raise HTTPException(status_code=404, detail=f"Tur bulunamadi: '{species}'")

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute('''
                SELECT s.id, s.name, ST_Y(s.location::geometry) AS lat, ST_X(s.location::geometry) AS lon,
                       sp.id AS species_id, sp.min_temperature_c, sp.max_temperature_c,
                       ss.abundance_score, ss.seasonal_score
                FROM fishing_spots s
                JOIN spot_species ss ON ss.spot_id = s.id
                JOIN species sp ON sp.id = ss.species_id
                WHERE s.id = %s AND lower(sp.common_name_tr) = lower(%s)
            ''', (spot_id, match_species))
            row = cur.fetchone()

    if not row:
        raise HTTPException(status_code=404, detail="Bu mera/tur kombinasyonu bulunamadi.")

    spot_avg = (float(row['abundance_score']) + float(row['seasonal_score'])) / 2
    today = datetime.now(timezone.utc).date()

    daily_results = []
    log_rows = []
    for offset in range(days):
        target_date = today + timedelta(days=offset)
        target_iso = f"{target_date.isoformat()}T{hour:02d}:00"
        target_dt = datetime.fromisoformat(target_iso)

        try:
            weather = get_forecast_weather(row['lat'], row['lon'], target_iso)
            wc = weather.get('current', {})
        except Exception:
            daily_results.append({'date': target_date.isoformat(), 'available': False, 'note': 'Hava tahmini bu tarih icin alinamadi.'})
            continue

        try:
            marine = get_forecast_marine(row['lat'], row['lon'], target_iso)
            mc = marine.get('current', {})
        except Exception:
            mc = {}

        score_result = calculate_fishing_score(
            species_name=match_species,
            db_temp_min=float(row['min_temperature_c']),
            db_temp_max=float(row['max_temperature_c']),
            air_temperature_c=wc.get('temperature_2m', 20.0),
            pressure_hpa=wc.get('pressure_msl', 1013.0),
            wind_speed_kmh=wc.get('wind_speed_10m', 10.0),
            observed_at=target_dt,
            water_temperature_c=mc.get('sea_surface_temperature'),
            wave_height_m=mc.get('wave_height'),
            spot_db_score=spot_avg,
            data_completeness=1.0 if mc else 0.7,
        )
        daily_results.append({
            'date': target_date.isoformat(),
            'available': True,
            'bite_score': score_result.bite_score,
            'confidence': score_result.confidence,
            'moon_phase': score_result.moon_phase_name,
            'air_temperature_c': wc.get('temperature_2m'),
            'wind_speed_kmh': wc.get('wind_speed_10m'),
            'wave_height_m': mc.get('wave_height'),
            'sea_surface_temperature_c': mc.get('sea_surface_temperature'),
        })
        log_rows.append((row['species_id'], row['id'], target_dt, score_result.bite_score, score_result.confidence))

    if log_rows:
        with get_connection() as conn:
            with conn.cursor() as cur:
                _log_predictions(cur, log_rows)

    valid_days = [d for d in daily_results if d['available']]
    best_day = max(valid_days, key=lambda d: d['bite_score']) if valid_days else None

    return {
        'spot_id': str(row['id']),
        'spot_name': row['name'],
        'species': match_species,
        'hour': hour,
        'days': daily_results,
        'best_day': best_day,
    }


@router.get('/advice')
def fishing_advice(
    lat: float = Query(...),
    lon: float = Query(...),
    radius: int = Query(25000, ge=100, le=100000),
    species: str | None = None,
    at: str | None = Query(
        None,
        description="Ileri tarih/saat icin tahmin: 'YYYY-MM-DDTHH:MM' (konumun yerel saatiyle). "
                    "Verilmezse su anki gercek zamanli veri kullanilir.",
    ),
):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute('''
                SELECT s.id, s.name, s.average_depth_m,
                       ST_Distance(s.location, ST_SetSRID(ST_MakePoint(%s,%s),4326)::geography) AS distance_m,
                       sp.id AS species_id, sp.common_name_tr AS species,
                       sp.min_temperature_c, sp.max_temperature_c,
                       ss.abundance_score, ss.seasonal_score, ss.confidence_score
                FROM fishing_spots s
                JOIN spot_species ss ON ss.spot_id = s.id
                JOIN species sp ON sp.id = ss.species_id
                WHERE s.water_type = 'sea'
                  AND s.access_type = 'shore'
                  AND ST_DWithin(s.location, ST_SetSRID(ST_MakePoint(%s,%s),4326)::geography, %s)
                  AND (%s::text IS NULL OR lower(sp.common_name_tr) = lower(%s::text))
                ORDER BY s.location <-> ST_SetSRID(ST_MakePoint(%s,%s),4326)::geography
                LIMIT 200
            ''', (lon, lat, lon, lat, radius, species, species, lon, lat))
            rows = cur.fetchall()

    if not rows:
        return {'count': 0, 'recommendations': []}

    observed_at = datetime.now(timezone.utc)
    used_forecast = False

    if at:
        try:
            observed_at = datetime.fromisoformat(at)
        except ValueError:
            raise HTTPException(status_code=400, detail="'at' formati gecersiz. Beklenen: YYYY-MM-DDTHH:MM")
        used_forecast = True

    try:
        if used_forecast:
            weather = get_forecast_weather(lat, lon, at)
        else:
            weather = get_current_weather(lat, lon)
        wc = weather.get('current', {})
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Hava verisi alinamadi: {e}")

    try:
        if used_forecast:
            marine = get_forecast_marine(lat, lon, at)
        else:
            marine = get_current_marine(lat, lon)
        marine_current = marine.get('current', {})
    except Exception:
        # Marine API basarisiz olursa (orn. cok ileri tarih, kiyi disi
        # koordinat) sessizce devam et; skor motoru wave_height_m=None
        # ile dalga faktorunu otomatik atlar
        marine_current = {}

    conditions = {
        'weather': {
            'air_temperature_c': wc.get('temperature_2m'),
            'humidity_pct': wc.get('relative_humidity_2m'),
            'apparent_temperature_c': wc.get('apparent_temperature'),
            'pressure_hpa': wc.get('pressure_msl'),
            'wind_speed_kmh': wc.get('wind_speed_10m'),
            'wind_direction_deg': wc.get('wind_direction_10m'),
            'wind_gusts_kmh': wc.get('wind_gusts_10m'),
            'cloud_cover_pct': wc.get('cloud_cover'),
            'precipitation_mm': wc.get('precipitation'),
        },
        'marine': {
            'sea_surface_temperature_c': marine_current.get('sea_surface_temperature'),
            'wave_height_m': marine_current.get('wave_height'),
            'wave_direction_deg': marine_current.get('wave_direction'),
            'wave_period_s': marine_current.get('wave_period'),
            'current_velocity_kmh': marine_current.get('ocean_current_velocity'),
            'current_direction_deg': marine_current.get('ocean_current_direction'),
            'available': bool(marine_current),
        },
    }

    result = []
    log_rows = []
    for r in rows:
        species_name = r['species']
        if species_name not in BEHAVIOR_PROFILES:
            # DB'de olup davranis profili henuz tanimlanmamis bir tur
            # varsa atla (species_data.py'nin en ustundeki senkronizasyon
            # notuna bakin - yeni tur eklemeniz gerekebilir)
            continue

        spot_avg = (float(r['abundance_score']) + float(r['seasonal_score'])) / 2

        score_result = calculate_fishing_score(
            species_name=species_name,
            db_temp_min=float(r['min_temperature_c']),
            db_temp_max=float(r['max_temperature_c']),
            air_temperature_c=wc.get('temperature_2m', 20.0),
            pressure_hpa=wc.get('pressure_msl', 1013.0),
            wind_speed_kmh=wc.get('wind_speed_10m', 10.0),
            observed_at=observed_at,
            water_temperature_c=marine_current.get('sea_surface_temperature'),
            wave_height_m=marine_current.get('wave_height'),
            spot_db_score=spot_avg,
            data_completeness=1.0 if marine_current else 0.7,
        )

        entry = {
            'spot_id': str(r['id']),
            'spot_name': r['name'],
            'species': species_name,
            'distance_km': round(float(r['distance_m']) / 1000, 2),
            'bite_score': score_result.bite_score,
            'confidence': score_result.confidence,
            'recommended_technique': score_result.recommended_technique,
            'moon_phase': score_result.moon_phase_name,
            'moon_illumination_pct': score_result.moon_illumination_pct,
            'average_depth_m': float(r['average_depth_m']) if r['average_depth_m'] is not None else None,
            'factor_breakdown': [
                {'factor': b.factor, 'suitability': b.suitability, 'weight': b.weight, 'note': b.note}
                for b in score_result.breakdown
            ],
            'status': 'rule-based-v0.4.2',
        }
        if score_result.species_note:
            entry['species_note'] = score_result.species_note

        gear = get_gear(species_name)
        if gear:
            entry['gear'] = {
                'hook_size': gear.hook_size,
                'line_mm': gear.line_mm,
                'leader_mm': gear.leader_mm,
                'knot': gear.knot,
                'primary_bait': gear.primary_bait,
                'bait_options': get_bait_options(species_name),
            }

        legal = get_legal_info(species_name)
        if legal:
            entry['legal'] = {
                'min_size_cm': legal.min_size_cm,
                'daily_limit': legal.daily_limit,
                'confidence': legal.confidence,
                'note': legal.note,
            }

        result.append(entry)
        log_rows.append((r['species_id'], r['id'], observed_at, entry['bite_score'], entry['confidence']))

    result.sort(key=lambda x: x['bite_score'], reverse=True)

    # Uretilen tum tahminleri model_predictions tablosuna logla (kalibrasyon
    # icin: ileride catch_events ile karsilastirilip dogruluk olculebilir)
    if log_rows:
        with get_connection() as conn:
            with conn.cursor() as cur:
                _log_predictions(cur, log_rows)

    return {
        'count': len(result),
        'query_time': observed_at.isoformat(),
        'forecast_used': used_forecast,
        'conditions': conditions,
        'legal_disclaimer': {
            'note': LEGAL_GENERAL_NOTE,
            'source_url': LEGAL_SOURCE_URL,
            'warning': "Bu bilgiler referans amaçlıdır, hukuki tavsiye değildir. "
                       "Kesin ve güncel bilgi için resmi kaynağı kontrol edin.",
        },
        'recommendations': result,
    }
