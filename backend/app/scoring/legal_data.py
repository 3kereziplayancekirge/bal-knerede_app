"""
legal_data.py

Tarim ve Orman Bakanligi'nin 6/2 Numarali Amator Amacli Su Urunleri
Avciliginin Duzenlenmesi Hakkinda Teblig'i (Teblig No: 2024/21,
1 Eylul 2024 - 31 Agustos 2028 gecerlilik donemi) esas alinarak
hazirlanmis referans bilgidir - Cizelge 7 (Denizlerde avlanabilecek
turler) tablosundan derlenmistir.

*** ONEMLI - DOGRULUK UYARISI ***
Bu tebligin farkli yillardaki versiyonlarinda ayni turun boy limiti
degismis (ornegin Lufer: eski versiyonlarda 14-20cm araliginda farkli
degerler gorulmus, guncel kaynaklarda 18cm). Asagidaki degerler acik
kaynaklardan derlenmistir ve confidence alani ile isaretlenmistir:
  - "resmi"  : guncel (2024/21) tebligi dogrudan referans alan
               kaynaklarda dogrulanmis
  - "eski_kaynak": daha eski teblig versiyonlarindan derlenmis,
               guncel tebligde degismis olabilir
  - "bulunamadi": tabloda bu tur icin ayri bir sinir tespit edilemedi
               (teblig boyle durumlarda "Diger turler" satirini
               uygular: ozel boy siniri yok, ama karisik turlerde
               toplam GUNLUK 5 kg limiti gecerlidir)

BU VERI HUKUKI TAVSIYE DEGILDIR. Kullaniciya her zaman resmi kaynagi
(https://www.tarimorman.gov.tr) kontrol etmesi onerilmelidir. Bircok
il/ilcede Tarim ve Orman Mudurlugu'nun kendi ek duyurulari da olabilir.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class LegalInfo:
    min_size_cm: Optional[float]
    daily_limit: str            # "Kg" (5 kg karisik gunluk ust siniri) veya "N adet"
    confidence: str              # "resmi" | "eski_kaynak" | "bulunamadi"
    closed_season: Optional[str] = None   # bu turler icin ozel zaman yasagi tespit edilmedi (None)
    note: Optional[str] = None


GENERAL_NOTE = (
    "1 Mayıs - 30 Eylül arasında, sahilden itibaren 100 metreyi geçmeyen, "
    "şamandıralarla çevrili yüzme alanları içinde her türlü su ürünleri "
    "avcılığı yasaktır. Kg ile sınırlı türlerde karışık toplam günlük limit 5 kg'dır."
)

SOURCE_URL = "https://www.tarimorman.gov.tr"

LEGAL: dict[str, LegalInfo] = {
    "Levrek":   LegalInfo(25, "Kg", "resmi"),
    "Çipura":   LegalInfo(20, "Kg", "resmi"),
    "Lüfer":    LegalInfo(18, "Kg", "resmi", note="Farklı teblig dönemlerinde 14-20cm arası değişmiş, güncel kaynaklara göre 18cm."),
    "İstavrit": LegalInfo(13, "Kg", "resmi"),
    "Karagöz":  LegalInfo(18, "Kg", "resmi"),
    "Kefal":    LegalInfo(20, "Kg", "resmi"),
    "Kolyoz":   LegalInfo(18, "Kg", "resmi"),
    "Sargoz":   LegalInfo(21, "Kg", "resmi"),
    "Uskumru":  LegalInfo(20, "Kg", "resmi"),

    "Palamut":  LegalInfo(25, "Kg", "eski_kaynak"),
    "Barbun":   LegalInfo(13, "Kg", "eski_kaynak", note="'Barbunya-Tekir' ortak kategorisinden."),
    "Tekir":    LegalInfo(13, "Kg", "eski_kaynak", note="'Barbunya-Tekir' ortak kategorisinden."),
    "Mercan":   LegalInfo(15, "Kg", "eski_kaynak"),
    "Dil Balığı": LegalInfo(20, "Kg", "eski_kaynak", note="Yakın tür 'Pisi' limitinden yaklaşık alınmıştır."),

    "Mırmır":       LegalInfo(None, "Kg", "bulunamadi"),
    "Eşkina":       LegalInfo(None, "Kg", "bulunamadi"),
    "Sarpa":        LegalInfo(None, "Kg", "bulunamadi"),
    "Sarıağız":     LegalInfo(None, "Kg", "bulunamadi"),
    "İskorpit":     LegalInfo(None, "Kg", "bulunamadi"),
    "Trakonya":     LegalInfo(None, "Kg", "bulunamadi"),
    "Kırlangıç":    LegalInfo(None, "Kg", "bulunamadi"),
    "Gelincik":     LegalInfo(None, "Kg", "bulunamadi"),
    "Deniz Yılanı": LegalInfo(None, "Kg", "bulunamadi"),
    "Minekop":      LegalInfo(None, "Kg", "bulunamadi"),
    "Gümüş":        LegalInfo(None, "Kg", "bulunamadi"),
    "Hamsi":        LegalInfo(None, "Kg", "bulunamadi"),
    "Zargana":      LegalInfo(None, "Kg", "bulunamadi"),
}


def get_legal_info(species_name: str) -> Optional[LegalInfo]:
    return LEGAL.get(species_name)
