"""
app/api/guide.py  (V0.5.x - Balik Tutma Kilavuzu)

Yeni baslayanlar icin: her tur icin hangi igne, misina, yem, teknik ve
dugum kullanilacagini gosteren referans kilavuzu. Skor motorundan
bagimsiz calisir - saf referans bilgisidir, hava/deniz durumuna gore
degismez.
"""

from fastapi import APIRouter, HTTPException

from app.scoring.species_data import BEHAVIOR_PROFILES
from app.scoring.gear_data import GEAR, KNOTS, get_gear, get_knot
from app.scoring.legal_data import get_legal_info
from app.scoring.bait_data import get_bait_options

router = APIRouter(prefix='/api/guide', tags=['Balık Tutma Kılavuzu'])


def _species_guide_entry(name: str) -> dict:
    profile = BEHAVIOR_PROFILES[name]
    gear = GEAR.get(name)
    legal = get_legal_info(name)
    return {
        'species': name,
        'habitat': profile.shore_habitat,
        'technique': profile.shore_technique,
        'active_periods': profile.active_periods,
        'note': profile.note or None,
        'gear': {
            'hook_size': gear.hook_size,
            'line_mm': gear.line_mm,
            'leader_mm': gear.leader_mm,
            'knot': gear.knot,
            'primary_bait': gear.primary_bait,
            'bait_options': get_bait_options(name),
        } if gear else None,
        'legal': {
            'min_size_cm': legal.min_size_cm,
            'daily_limit': legal.daily_limit,
            'confidence': legal.confidence,
            'note': legal.note,
        } if legal else None,
    }


@router.get('')
def list_guide():
    """Tum turler icin ozet kilavuz listesi."""
    return {
        'count': len(BEHAVIOR_PROFILES),
        'species': [_species_guide_entry(name) for name in sorted(BEHAVIOR_PROFILES.keys())],
    }


@router.get('/species/{name}')
def species_guide(name: str):
    """Tek bir tur icin detayli kilavuz (ekipman + baglanacak dugumun tam talimati dahil)."""
    match = next((k for k in BEHAVIOR_PROFILES if k.lower() == name.lower()), None)
    if not match:
        raise HTTPException(status_code=404, detail=f"Tur bulunamadi: '{name}'")

    entry = _species_guide_entry(match)
    if entry['gear']:
        knot_name = entry['gear']['knot']
        knot = get_knot(knot_name)
        if knot:
            entry['knot_instructions'] = {
                'name': knot.name,
                'use_case': knot.use_case,
                'steps': knot.steps,
            }
    return entry


@router.get('/knots')
def list_knots():
    """Genel dugum kutuphanesi (tur bagimsiz)."""
    return {
        'count': len(KNOTS),
        'knots': [
            {'name': k.name, 'use_case': k.use_case, 'steps': k.steps}
            for k in KNOTS.values()
        ],
    }
