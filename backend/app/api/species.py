from fastapi import APIRouter
from app.db.database import get_connection

router = APIRouter(prefix='/api/species', tags=['Species'])

@router.get('')
def list_species():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT id, common_name_tr, scientific_name, family, water_type, min_depth_m, max_depth_m, min_temperature_c, max_temperature_c FROM species ORDER BY common_name_tr')
            return cur.fetchall()
