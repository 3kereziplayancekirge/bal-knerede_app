from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.species import router as species_router
from app.api.spots import router as spots_router
from app.api.predictions import router as predictions_router
from app.api.conditions import router as conditions_router
from app.api.catches import router as catches_router
from app.api.guide import router as guide_router

app = FastAPI(title='Fishing AI API', version='0.5.0', description='Amatör balıkçılık karar destek platformu')

# Kişisel test arayüzü (dosyadan açılan HTML, file:// origin) buradan istek atabilsin diye.
# Bu sadece geliştirme/kişisel kullanım içindir; Play Store'a çıkarken gerçek domain'e daraltılmalı.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(species_router)
app.include_router(spots_router)
app.include_router(predictions_router)
app.include_router(conditions_router)
app.include_router(catches_router)
app.include_router(guide_router)

@app.get('/health', tags=['System'])
def health():
    return {'status':'ok','version':'0.5.0'}
