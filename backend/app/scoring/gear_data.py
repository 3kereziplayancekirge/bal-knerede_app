"""
gear_data.py

Tur basina ekipman onerileri (igne numarasi, misina kalinligi, lider,
onerilen dugum) ve genel dugum baglama kilavuzu.

Kaynak yaklasimi: Turkiye'de yaygin amator kiyi balikciligi pratiginde
kullanilan tipik ekipman araliklaridir (V1, cold-start parametreleri -
kesin/bilimsel degil, tecrube temelli baslangic degerleridir).
Igne numaralari Turkiye'de yaygin kullanilan (kucuk numara = buyuk igne)
standart olceklendirmeyi izler.
"""

from dataclasses import dataclass


@dataclass
class GearGuide:
    hook_size: str          # orn. "No:4-6" veya "1/0-2/0"
    line_mm: str             # ana misina kalinligi araligi
    leader_mm: str | None    # lider/tel gerekiyorsa
    knot: str                # onerilen dugum adi (KNOTS sozlugundeki anahtarla eslesir)
    primary_bait: str        # birincil yem onerisi


GEAR: dict[str, GearGuide] = {
    "Levrek":       GearGuide("No:2-1/0",   "0.30-0.35mm", "0.40mm",      "Palomar Düğümü", "canlı karides / maket balık"),
    "Çipura":       GearGuide("No:4-6",     "0.25-0.30mm", None,          "Palomar Düğümü", "karides / midye"),
    "Lüfer":        GearGuide("No:1-2",     "0.35-0.40mm", "tel (çelik)", "Haywire Twist",  "sahte yem (simülatör/kaşık)"),
    "İstavrit":     GearGuide("No:10-14",   "0.16-0.20mm", None,          "Sabiki Bağlantısı", "hazır sabiki takımı"),
    "Palamut":      GearGuide("No:1-2/0",   "0.35-0.45mm", "tel (çelik)", "Haywire Twist",  "sahte yem (simülatör/kaşık)"),
    "Karagöz":      GearGuide("No:6-8",     "0.25-0.30mm", None,          "Palomar Düğümü", "yosun / midye"),
    "Mırmır":       GearGuide("No:6-8",     "0.20-0.25mm", None,          "Palomar Düğümü", "kum kurdu / karides"),
    "Eşkina":       GearGuide("No:4-6",     "0.28-0.30mm", None,          "Palomar Düğümü", "karides"),
    "Barbun":       GearGuide("No:8-10",    "0.18-0.22mm", None,          "Palomar Düğümü", "kum kurdu"),
    "Kefal":        GearGuide("No:8-10",    "0.18-0.22mm", None,          "Palomar Düğümü", "ekmek / mısır"),
    "Hamsi":        GearGuide("No:14-16",   "0.14-0.16mm", None,          "Sabiki Bağlantısı", "hazır iğneli takım"),
    "Uskumru":      GearGuide("No:8-10",    "0.20-0.25mm", None,          "Sabiki Bağlantısı", "sabiki / küçük kaşık"),
    "Kolyoz":       GearGuide("No:8-10",    "0.20-0.25mm", None,          "Sabiki Bağlantısı", "sabiki / küçük kaşık"),
    "Zargana":      GearGuide("No:8-10",    "0.18-0.20mm", None,          "Palomar Düğümü", "ince şerit yem / sahte"),
    "Mercan":       GearGuide("No:4-6",     "0.25-0.30mm", None,          "Palomar Düğümü", "karides / kalamar"),
    "Sargoz":       GearGuide("No:6-8",     "0.25mm",      None,          "Palomar Düğümü", "yeşil yosun / midye"),
    "Sarpa":        GearGuide("No:8-10",    "0.20-0.25mm", None,          "Palomar Düğümü", "ekmek / yosun"),
    "Sarıağız":     GearGuide("No:2/0-4/0", "0.40-0.50mm", "0.60mm",      "Uni Düğüm",       "canlı yem (karides/balık)"),
    "İskorpit":     GearGuide("No:4-6",     "0.30mm",      None,          "Palomar Düğümü", "karides"),
    "Trakonya":     GearGuide("No:4-6",     "0.28-0.30mm", None,          "Palomar Düğümü", "kum kurdu"),
    "Dil Balığı":   GearGuide("No:8-10",    "0.20-0.25mm", None,          "Palomar Düğümü", "kum kurdu"),
    "Tekir":        GearGuide("No:8-10",    "0.18-0.22mm", None,          "Palomar Düğümü", "kum kurdu / karides"),
    "Kırlangıç":    GearGuide("No:6-8",     "0.25mm",      None,          "Palomar Düğümü", "karides"),
    "Gelincik":     GearGuide("No:6-8",     "0.28mm",      None,          "Palomar Düğümü", "karides / balık parçası"),
    "Deniz Yılanı": GearGuide("No:2/0-4/0", "0.45-0.50mm", "0.60mm",      "Uni Düğüm",       "canlı/ölü balık parçası"),
    "Minekop":      GearGuide("No:2-4",     "0.30-0.35mm", None,          "Palomar Düğümü", "canlı yem"),
    "Gümüş":        GearGuide("No:16-18",   "0.12-0.14mm", None,          "Palomar Düğümü", "ekmek içi / küçük kurt"),
}


@dataclass
class KnotGuide:
    name: str
    use_case: str
    steps: list[str]


KNOTS: dict[str, KnotGuide] = {
    "Palomar Düğümü": KnotGuide(
        name="Palomar Düğümü",
        use_case="En yaygın ve güvenilir iğne/olta bağlama düğümü, çoğu tür için uygundur.",
        steps=[
            "Misinayı ikiye katlayıp iğnenin gözünden geçir (yaklaşık 15 cm'lik bir halka bırak).",
            "Katlanmış misinayla basit bir gevşek düğüm at, iğneyi düğümün içinden geçirme.",
            "Halka haline gelen ucu iğnenin üzerinden geçirip aşağı doğru kaydır.",
            "Düğümü nemlendirip yavaşça sıkıştır, fazla ucu kes.",
        ],
    ),
    "Uni Düğüm": KnotGuide(
        name="Uni Düğüm (Uni Knot)",
        use_case="Kalın misina/lider bağlantılarında ve büyük iğnelerde güçlü tutuş sağlar.",
        steps=[
            "Misinanın ucunu iğnenin gözünden geçir, yaklaşık 20 cm bırak.",
            "Ucu ana hat üzerinde bir halka oluşturacak şekilde katla.",
            "Halkanın içinden ucu 5-6 kez sararak geçir.",
            "Nemlendirip yavaşça sıkılaştır, iğneye doğru kaydırıp sabitle.",
        ],
    ),
    "Haywire Twist": KnotGuide(
        name="Haywire Twist (Tel Bağlantısı)",
        use_case="Dişli/keskin dişli balıklar (Lüfer, Palamut) için çelik tel liderde kullanılır, misina değil tel içindir.",
        steps=[
            "Teli iğne veya fırdöndünün gözünden geçir, bir halka oluştur.",
            "İki teli birbirine sararak (barrel twist) yaklaşık 5 tam tur döndür.",
            "Ardından teli açı yaparak (haywire) 4-5 kez daha sarıp sıkıca kilitle.",
            "Fazla tel ucunu tekrar tekrar bükerek kopar (kesici gerekmez), keskin ucu ezerek güvenli hale getir.",
        ],
    ),
    "Sabiki Bağlantısı": KnotGuide(
        name="Sabiki Takımı Bağlantısı",
        use_case="İstavrit, Hamsi, Uskumru gibi sürü halinde gezen küçük balıklar için hazır çok iğneli takımlar kullanılır, düğüm atmaya gerek kalmaz.",
        steps=[
            "Hazır sabiki takımının üst ucundaki halkayı ana misinaya bağlamak için Palomar Düğümü kullan.",
            "Takımın alt ucuna küçük bir kurşun (30-60g, akıntıya göre) bağla.",
            "Takımı suya bırakıp yavaşça yukarı-aşağı hareket ettirerek (jigging) sürüyü çek.",
        ],
    ),
}


def get_gear(species_name: str) -> GearGuide | None:
    return GEAR.get(species_name)


def get_knot(knot_name: str) -> KnotGuide | None:
    return KNOTS.get(knot_name)
