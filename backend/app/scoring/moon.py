"""
moon.py

Ay evresi hesaplama - "solunar teori"ye dayanir: balikcilik
literaturunde yeni ay ve dolunay donemlerinde (ay'in yerçekimi etkisi
en guclu oldugu zamanlar) balik aktivitesinin arttigina dair yaygin bir
inanis/gozlem vardir. Bu bilimsel olarak kesinlesmis bir teori degildir
ama balikcilik uygulamalarinda standart bir referans noktasidir.

Hesaplama tamamen matematikseldir (bilinen bir yeni ay referans tarihi +
sinodik ay donemi ~29.53 gun), disaridan API gerektirmez, herhangi bir
tarih icin calisir (gecmis/gelecek).
"""

import math
from dataclasses import dataclass
from datetime import datetime, timezone

SYNODIC_MONTH = 29.530588861
REFERENCE_NEW_MOON = datetime(2000, 1, 6, 18, 14, tzinfo=timezone.utc)


@dataclass
class MoonInfo:
    phase_fraction: float     # 0.0-1.0 (0=yeni ay, 0.5=dolunay)
    illumination_pct: float   # 0-100
    phase_name: str
    suitability: float        # 0.0-1.0, solunar teoriye gore balik aktivite tahmini


def _phase_name(frac: float) -> str:
    if frac < 0.03 or frac > 0.97:
        return "Yeni Ay"
    if frac < 0.22:
        return "Hilal (Büyüyen)"
    if frac < 0.28:
        return "İlk Dördün"
    if frac < 0.47:
        return "Şişkin Ay (Büyüyen)"
    if frac < 0.53:
        return "Dolunay"
    if frac < 0.72:
        return "Şişkin Ay (Küçülen)"
    if frac < 0.78:
        return "Son Dördün"
    return "Hilal (Küçülen)"


def get_moon_info(dt: datetime) -> MoonInfo:
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    days_since = (dt - REFERENCE_NEW_MOON).total_seconds() / 86400
    frac = (days_since % SYNODIC_MONTH) / SYNODIC_MONTH

    illumination = (1 - math.cos(2 * math.pi * frac)) / 2 * 100

    # Solunar teori: yeni ay (frac=0) ve dolunay (frac=0.5) civarinda
    # aktivite en yuksek, dordun donemlerinde (frac=0.25/0.75) en dusuk
    suitability = abs(math.cos(2 * math.pi * frac))

    return MoonInfo(
        phase_fraction=round(frac, 3),
        illumination_pct=round(illumination, 1),
        phase_name=_phase_name(frac),
        suitability=round(suitability, 3),
    )
