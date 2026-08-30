"""
app/api/catches.py  (V0.5 - kullanici av kaydi)

Bu modul, cold-start sorununu asmak icin gereken GERCEK, ETIKETLENMIS
veriyi toplamaya baslar: kullanicinin "su anda burada, bu turu, bu
sonuçla avladim/avlayamadim" seklindeki beyanini catch_events tablosuna
kaydeder.

ONEMLI - bilinen sinirlama:
    Projede henuz bir kullanici hesap/kimlik dogrulama sistemi (users
    tablosu, auth) yok. Bu yuzden kayitlar su an ANONIM olarak
    tutuluyor - "kim" avladigini degil, "ne zaman/nerede/ne" avlandigini
    kaydediyoruz. Ileride kullanici hesaplari eklenirse, catch_events
    tablosuna bir user_id sutunu eklemek ve bu endpoint'e kimlik
    dogrulama gerektiren bir bagimlilik (Depends) eklemek yeterli olur -
    mevcut mantik degismez.

V0.6 (ML) icin onemi:
    Bu tablo doldukca, score_engine.py'deki kural-tabanli tahminlerle
    gercek sonuclari (result='caught' / 'not_caught') karsilastirip
    modelin ne kadar isabetli oldugunu olcebilir, zamanla kural
    motorunun/ML modelinin agirliklarini bu gercek verilerle
    kalibre edebiliriz.
"""

from datetime import datetime, timezone
from typing import Literal, Optional

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from app.db.database import get_connection

router = APIRouter(prefix='/api/catches', tags=['Catch Log'])


class CatchIn(BaseModel):
    species: str = Field(..., description="Turun common_name_tr degeri, orn. 'Levrek'")
    lat: float
    lon: float
    result: Literal['caught', 'not_caught', 'unknown'] = 'caught'
    fish_count: int = Field(0, ge=0)
    total_weight_g: Optional[float] = Field(None, ge=0)
    fishing_duration_minutes: Optional[int] = Field(None, ge=0)
    technique: Optional[str] = None
    bait: Optional[str] = None
    caught_at: Optional[datetime] = None
    spot_id: Optional[str] = Field(None, description="Biliniyorsa fishing_spots.id; verilmezse en yakın mera otomatik eşleştirilmeye çalışılır")


class CatchOut(BaseModel):
    id: str
    species: str
    spot_id: Optional[str]
    spot_name: Optional[str]
    result: str
    fish_count: int
    total_weight_g: Optional[float]
    fishing_duration_minutes: Optional[int]
    technique: Optional[str]
    bait: Optional[str]
    caught_at: Optional[datetime]
    lat: float
    lon: float
    created_at: datetime


@router.post('', response_model=CatchOut, status_code=201)
def log_catch(payload: CatchIn):
    with get_connection() as conn:
        with conn.cursor() as cur:
            # 1) Tur adini dogrula ve id'sini al
            cur.execute(
                'SELECT id FROM species WHERE lower(common_name_tr) = lower(%s)',
                (payload.species,),
            )
            species_row = cur.fetchone()
            if not species_row:
                raise HTTPException(status_code=404, detail=f"Tur bulunamadi: '{payload.species}'")
            species_id = species_row['id']

            # 2) spot_id verilmemisse, 300m icindeki en yakin meraya
            # otomatik eslestirmeyi dene (bulunamazsa spot_id NULL kalir,
            # kayit yine de olusturulur - mera eslestirmesi zorunlu degil)
            spot_id = payload.spot_id
            if spot_id is None:
                cur.execute('''
                    SELECT id FROM fishing_spots
                    WHERE ST_DWithin(location, ST_SetSRID(ST_MakePoint(%s,%s),4326)::geography, 300)
                    ORDER BY location <-> ST_SetSRID(ST_MakePoint(%s,%s),4326)::geography
                    LIMIT 1
                ''', (payload.lon, payload.lat, payload.lon, payload.lat))
                nearest = cur.fetchone()
                if nearest:
                    spot_id = str(nearest['id'])

            # 3) 'app' kaynagini bul (bkz. 004_add_data_source_app.sql)
            cur.execute("SELECT id FROM data_sources WHERE source_type = 'app' LIMIT 1")
            source_row = cur.fetchone()
            if not source_row:
                raise HTTPException(
                    status_code=500,
                    detail="'app' veri kaynagi bulunamadi. "
                           "004_add_data_source_app.sql migration'ini calistirmayi unutmus olabilirsiniz.",
                )
            source_id = source_row['id']

            caught_at = payload.caught_at or datetime.now(timezone.utc)

            # 4) Kaydi olustur
            cur.execute('''
                INSERT INTO catch_events (
                    species_id, spot_id, source_id, caught_at, location,
                    result, fish_count, total_weight_g,
                    fishing_duration_minutes, technique, bait
                ) VALUES (
                    %s, %s, %s, %s, ST_SetSRID(ST_MakePoint(%s,%s),4326)::geography,
                    %s, %s, %s, %s, %s, %s
                )
                RETURNING id, created_at
            ''', (
                species_id, spot_id, source_id, caught_at, payload.lon, payload.lat,
                payload.result, payload.fish_count, payload.total_weight_g,
                payload.fishing_duration_minutes, payload.technique, payload.bait,
            ))
            created = cur.fetchone()

            spot_name = None
            if spot_id:
                cur.execute('SELECT name FROM fishing_spots WHERE id = %s', (spot_id,))
                spot_row = cur.fetchone()
                spot_name = spot_row['name'] if spot_row else None

    return CatchOut(
        id=str(created['id']),
        species=payload.species,
        spot_id=spot_id,
        spot_name=spot_name,
        result=payload.result,
        fish_count=payload.fish_count,
        total_weight_g=payload.total_weight_g,
        fishing_duration_minutes=payload.fishing_duration_minutes,
        technique=payload.technique,
        bait=payload.bait,
        caught_at=caught_at,
        lat=payload.lat,
        lon=payload.lon,
        created_at=created['created_at'],
    )


@router.get('')
def list_catches(
    lat: Optional[float] = Query(None),
    lon: Optional[float] = Query(None),
    radius: int = Query(25000, ge=100, le=200000),
    species: Optional[str] = None,
    limit: int = Query(50, ge=1, le=200),
):
    """
    Kayitlari listeler. lat/lon verilirse mesafeye gore filtreler ve
    yakinliga gore siralar; verilmezse en yeni kayitlar once gelir.
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            if lat is not None and lon is not None:
                cur.execute('''
                    SELECT ce.id, sp.common_name_tr AS species, ce.spot_id, fs.name AS spot_name,
                           ce.result, ce.fish_count, ce.total_weight_g,
                           ce.fishing_duration_minutes, ce.technique, ce.bait,
                           ce.caught_at, ce.created_at,
                           ST_Y(ce.location::geometry) AS lat, ST_X(ce.location::geometry) AS lon,
                           ST_Distance(ce.location, ST_SetSRID(ST_MakePoint(%s,%s),4326)::geography) AS distance_m
                    FROM catch_events ce
                    JOIN species sp ON sp.id = ce.species_id
                    LEFT JOIN fishing_spots fs ON fs.id = ce.spot_id
                    WHERE ST_DWithin(ce.location, ST_SetSRID(ST_MakePoint(%s,%s),4326)::geography, %s)
                      AND (%s::text IS NULL OR lower(sp.common_name_tr) = lower(%s::text))
                    ORDER BY ce.location <-> ST_SetSRID(ST_MakePoint(%s,%s),4326)::geography
                    LIMIT %s
                ''', (lon, lat, lon, lat, radius, species, species, lon, lat, limit))
            else:
                cur.execute('''
                    SELECT ce.id, sp.common_name_tr AS species, ce.spot_id, fs.name AS spot_name,
                           ce.result, ce.fish_count, ce.total_weight_g,
                           ce.fishing_duration_minutes, ce.technique, ce.bait,
                           ce.caught_at, ce.created_at,
                           ST_Y(ce.location::geometry) AS lat, ST_X(ce.location::geometry) AS lon,
                           NULL AS distance_m
                    FROM catch_events ce
                    JOIN species sp ON sp.id = ce.species_id
                    LEFT JOIN fishing_spots fs ON fs.id = ce.spot_id
                    WHERE (%s::text IS NULL OR lower(sp.common_name_tr) = lower(%s::text))
                    ORDER BY ce.caught_at DESC NULLS LAST
                    LIMIT %s
                ''', (species, species, limit))
            rows = cur.fetchall()

    return {
        'count': len(rows),
        'catches': [
            {
                'id': str(r['id']),
                'species': r['species'],
                'spot_id': str(r['spot_id']) if r['spot_id'] else None,
                'spot_name': r['spot_name'],
                'result': r['result'],
                'fish_count': r['fish_count'],
                'total_weight_g': float(r['total_weight_g']) if r['total_weight_g'] is not None else None,
                'fishing_duration_minutes': r['fishing_duration_minutes'],
                'technique': r['technique'],
                'bait': r['bait'],
                'caught_at': r['caught_at'].isoformat() if r['caught_at'] else None,
                'lat': r['lat'],
                'lon': r['lon'],
                'distance_km': round(float(r['distance_m']) / 1000, 2) if r.get('distance_m') is not None else None,
            }
            for r in rows
        ],
    }
