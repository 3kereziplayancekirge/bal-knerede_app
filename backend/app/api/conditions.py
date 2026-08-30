from fastapi import APIRouter, HTTPException, Query

from app.services.conditions import persist_conditions
from app.services.open_meteo import get_current_marine, get_current_weather

router = APIRouter(prefix="/api/conditions", tags=["Environmental Conditions"])


@router.get("/current")
def current_conditions(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    save: bool = Query(True, description="Save the retrieved conditions into the local dataset"),
):
    try:
        weather = get_current_weather(lat, lon)
        marine = get_current_marine(lat, lon)
        if save:
            persist_conditions(lat, lon, weather, marine)
        return {
            "location": {"latitude": lat, "longitude": lon},
            "weather": weather,
            "marine": marine,
            "saved": save,
        }
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Environmental data provider error: {exc}") from exc
