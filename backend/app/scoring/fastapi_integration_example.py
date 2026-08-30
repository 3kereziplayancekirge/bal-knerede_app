"""
fastapi_integration_example.py

Bu dosya, score_engine.py'yi mevcut FastAPI projenizdeki
/api/fishing/advice endpoint'ine nasil baglayacaginizi gosterir.

KURULUM:
1) species_data.py ve score_engine.py dosyalarini backend/app/ altina
   (mevcut proje yapinizdaki uygun bir klasore, ornegin app/scoring/) kopyalayin.
2) Asagidaki ornegi kendi mevcut router/endpoint dosyanizla birlestirin.
   (Muhtemelen elinizde zaten bir /api/fishing/advice endpoint'i var,
   icini bu mantikla degistirmeniz yeterli.)
3) Gercek hava/deniz verisini zaten V0.3'te kurdugunuz
   Environmental Engine'den (Open-Meteo) cekiyorsunuz - onu buraya
   girdi olarak veriyoruz.
"""

from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from score_engine import calculate_fishing_score
from species_data import list_species

router = APIRouter()


class FactorBreakdownOut(BaseModel):
    factor: str
    suitability: float
    weight: float
    note: str


class FishingAdviceOut(BaseModel):
    spot_name: Optional[str]
    species: str
    bite_score: int
    confidence: int
    recommended_technique: str
    breakdown: List[FactorBreakdownOut]


@router.get("/api/fishing/advice", response_model=List[FishingAdviceOut])
async def get_fishing_advice(
    lat: float = Query(...),
    lon: float = Query(...),
    species: Optional[str] = Query(None, description="Bos birakilirsa tum turler icin hesaplanir"),
    spot_name: Optional[str] = Query(None),
):
    """
    Bu fonksiyon icinde asagidaki iki cagriyi kendi mevcut
    Environmental Engine servisinizle degistirin
    (V0.3'te zaten yazdiginiz get_current_weather / get_current_marine
    fonksiyonlari olmali - isimleri projenize gore uyarlayin):

        weather = await environmental_service.get_current_weather(lat, lon)
        marine  = await environmental_service.get_current_marine(lat, lon)

    Asagida ornek/placeholder degerlerle gosteriliyor.
    """
    # --- ASAGIDAKI IKI SATIRI KENDI SERVISINIZLE DEGISTIRIN ---
    weather = {"temperature_2m": 24.4, "pressure_msl": 1012.5, "wind_speed_10m": 13.5}
    marine = {"sea_surface_temperature": 25.3, "wave_height": 0.4}
    # -----------------------------------------------------------

    species_list = [species] if species else list_species()
    now = datetime.now()

    results = []
    for sp in species_list:
        try:
            score_result = calculate_fishing_score(
                species_key=sp,
                air_temperature_c=weather["temperature_2m"],
                sea_surface_temperature_c=marine["sea_surface_temperature"],
                pressure_hpa=weather["pressure_msl"],
                wind_speed_kmh=weather["wind_speed_10m"],
                wave_height_m=marine["wave_height"],
                observed_at=now,
                data_completeness=1.0,
            )
        except KeyError as e:
            raise HTTPException(status_code=400, detail=str(e))

        results.append(FishingAdviceOut(
            spot_name=spot_name,
            species=score_result.species_display_name,
            bite_score=score_result.bite_score,
            confidence=score_result.confidence,
            recommended_technique=score_result.recommended_technique,
            breakdown=[
                FactorBreakdownOut(
                    factor=b.factor, suitability=round(b.suitability, 2),
                    weight=b.weight, note=b.note,
                ) for b in score_result.breakdown
            ],
        ))

    # Yuksek skordan dusuk skora dogru sirala - kullaniciya en once en iyi secenegi gosterir
    results.sort(key=lambda r: r.bite_score, reverse=True)
    return results
