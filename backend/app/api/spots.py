from fastapi import APIRouter, Query
from app.db.database import get_connection

router = APIRouter(prefix='/api/spots', tags=['Spots'])

@router.get('/nearby')
def nearby_spots(lat: float = Query(...), lon: float = Query(...), radius: int = Query(25000, ge=100, le=100000)):
    sql = '''
    SELECT id, name, water_type, description,
           ST_Y(location::geometry) AS latitude,
           ST_X(location::geometry) AS longitude,
           ST_Distance(location, ST_SetSRID(ST_MakePoint(%s,%s),4326)::geography) AS distance_m,
           average_depth_m, reliability_score
    FROM fishing_spots
    WHERE ST_DWithin(location, ST_SetSRID(ST_MakePoint(%s,%s),4326)::geography, %s)
    ORDER BY distance_m
    LIMIT 100
    '''
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql,(lon,lat,lon,lat,radius))
            rows=cur.fetchall()
    for r in rows:
        r['distance_km']=round(float(r.pop('distance_m'))/1000,2)
    return rows


@router.get('/search')
def search_spots(q: str = Query(..., min_length=2, description="Mera adında aranacak metin")):
    """
    Kendi veritabanimizdaki (demo + OSM'den ice aktarilan gercek) meralar
    arasinda isme gore arama yapar. Navigasyon ozelligi icin kullanilir:
    once burada aranir, bulunamazsa frontend genel bir harita arama
    servisine (Nominatim) dusebilir.
    """
    pattern = f"%{q}%"
    sql = '''
    SELECT id, name, water_type, access_type,
           ST_Y(location::geometry) AS latitude,
           ST_X(location::geometry) AS longitude
    FROM fishing_spots
    WHERE name ILIKE %s
    ORDER BY
        CASE WHEN name ILIKE %s THEN 0 ELSE 1 END,
        length(name)
    LIMIT 10
    '''
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (pattern, f"{q}%"))
            rows = cur.fetchall()
    return [
        {
            'id': str(r['id']),
            'name': r['name'],
            'water_type': r['water_type'],
            'access_type': r['access_type'],
            'lat': r['latitude'],
            'lon': r['longitude'],
        }
        for r in rows
    ]
