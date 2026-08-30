"""
species_data.py  (V0.4.2 - genisletilmis kiyi/deniz tur listesi)

Kapsam: SADECE deniz ve kiyidan avlanabilen turler. Tatli su turleri
(Sazan, Turna, Sudak, Yayin, Alabalik) tamamen disarida birakildi.

Sicaklik HARD min/max degerleri burada TEKRAR TANIMLANMAZ; veritabanindaki
species tablosundan (min_temperature_c, max_temperature_c) okunur - tekil
dogruluk kaynagi DB'dir.

ONEMLI - veritabani senkronizasyonu:
    Bu dosyada 27 tur davranissal profili var. Eger veritabanindaki
    species tablosunda bunlarin bir kismi (ozellikle yeni eklenen 17 tur:
    Hamsi, Uskumru, Kolyoz, Zargana, Mercan, Sargoz, Sarpa, Sarıağız,
    İskorpit, Trakonya, Dil Balığı, Tekir, Kırlangıç, Gelincik,
    Deniz Yılanı, Minekop, Gümüş) henuz KAYITLI DEGILSE, bu turler icin
    /api/fishing/advice sonuc uretmez (DB'de kaydi olmayan tur icin
    sicaklik sinirlari okunamaz). Bu durumda:
      1) database/init/002_seed.sql dosyasina bu turleri INSERT INTO
         species(...) ile ekleyin (common_name_tr, min/max_temperature_c
         vb. alanlarla), VEYA
      2) Sadece asagidaki listeyi veritabanindaki mevcut turlerle
         sinirlamak icin BEHAVIOR_PROFILES'tan istemediklerinizi silin.
    predictions.py zaten DB'de profili olmayan/BEHAVIOR_PROFILES'ta
    olmayan turleri sessizce atlayacak sekilde yazildi, bu yuzden hata
    vermez - sadece o turler sonuc listesinde gorunmez.

Kaynak yaklasimi: FishBase (fishbase.org) + Turkiye kiyi balikciligi
literaturunde (av rehberleri, mevsim/teknik kaynaklari) bilinen davranis
kaliplari kullanilarak olusturulmus V1 (cold-start) parametreleridir.
Gercek deger degildir; catch_events tablosu doldukca kalibre edilebilir.
"""

from dataclasses import dataclass, field
from typing import List


@dataclass
class BehaviorProfile:
    optimal_temp_min: float
    optimal_temp_max: float
    wind_optimal_min: float
    wind_optimal_max: float
    wind_max_tolerable: float
    wave_optimal_max: float
    wave_max_tolerable: float
    pressure_sensitivity: float      # 0.0 (duyarsiz) - 1.0 (cok duyarli)
    active_periods: List[str] = field(default_factory=lambda: ["dawn", "dusk"])
    active_months: List[int] = field(default_factory=list)  # bos = yil boyu
    shore_habitat: str = "kayalik_kiyi"
    shore_technique: str = "spin"
    note: str = ""  # ozel uyari/bilgi (ornek: zehirli diken)


BEHAVIOR_PROFILES: dict[str, BehaviorProfile] = {

    # ---------------- Orijinal 10 tur ----------------
    "Levrek": BehaviorProfile(
        optimal_temp_min=12, optimal_temp_max=20,
        wind_optimal_min=8, wind_optimal_max=25, wind_max_tolerable=40,
        wave_optimal_max=0.8, wave_max_tolerable=1.5,
        pressure_sensitivity=0.8,
        active_periods=["dawn", "dusk", "night"],
        active_months=[10, 11, 12, 1, 2, 3, 4],
        shore_habitat="kayalik_kiyi_dalgakiran",
        shore_technique="maket balık / kaşık (spin), dalgalı havada daha etkili",
    ),
    "Çipura": BehaviorProfile(
        optimal_temp_min=18, optimal_temp_max=24,
        wind_optimal_min=5, wind_optimal_max=20, wind_max_tolerable=35,
        wave_optimal_max=0.6, wave_max_tolerable=1.2,
        pressure_sensitivity=0.5,
        active_periods=["dawn", "day", "dusk"],
        active_months=[5, 6, 7, 8, 9, 10],
        shore_habitat="kumluk_kiyi",
        shore_technique="dip takımı (karides/midye yem)",
    ),
    "Lüfer": BehaviorProfile(
        optimal_temp_min=15, optimal_temp_max=22,
        wind_optimal_min=10, wind_optimal_max=30, wind_max_tolerable=45,
        wave_optimal_max=1.0, wave_max_tolerable=1.8,
        pressure_sensitivity=0.9,
        active_periods=["dawn", "dusk", "night"],
        active_months=[9, 10, 11, 12, 4, 5],
        shore_habitat="iskele_akinti_hatti",
        shore_technique="kıyıdan simülatör/kaşık ile derin atış",
    ),
    "İstavrit": BehaviorProfile(
        optimal_temp_min=14, optimal_temp_max=22,
        wind_optimal_min=5, wind_optimal_max=25, wind_max_tolerable=40,
        wave_optimal_max=0.9, wave_max_tolerable=1.6,
        pressure_sensitivity=0.4,
        active_periods=["night", "dusk"],
        active_months=[],
        shore_habitat="liman_iskele",
        shore_technique="sadece iğne / küçük jig",
    ),
    "Palamut": BehaviorProfile(
        optimal_temp_min=16, optimal_temp_max=23,
        wind_optimal_min=10, wind_optimal_max=30, wind_max_tolerable=45,
        wave_optimal_max=1.0, wave_max_tolerable=1.8,
        pressure_sensitivity=0.7,
        active_periods=["dawn", "day", "dusk"],
        active_months=[9, 10, 11, 12],
        shore_habitat="iskele_akinti_hatti",
        shore_technique="kıyıdan sahte yem (simülatör/kaşık) ile uzun atış",
    ),
    "Karagöz": BehaviorProfile(
        optimal_temp_min=15, optimal_temp_max=23,
        wind_optimal_min=5, wind_optimal_max=22, wind_max_tolerable=35,
        wave_optimal_max=0.7, wave_max_tolerable=1.3,
        pressure_sensitivity=0.4,
        active_periods=["dawn", "dusk"],
        active_months=[],
        shore_habitat="kayalik_kiyi",
        shore_technique="dip takımı (yosun/midye yem)",
    ),
    "Mırmır": BehaviorProfile(
        optimal_temp_min=17, optimal_temp_max=24,
        wind_optimal_min=3, wind_optimal_max=18, wind_max_tolerable=30,
        wave_optimal_max=0.5, wave_max_tolerable=1.0,
        pressure_sensitivity=0.3,
        active_periods=["day", "dusk"],
        active_months=[6, 7, 8, 9],
        shore_habitat="kumluk_kiyi",
        shore_technique="dip takımı (kum kurdu/karides yem)",
    ),
    "Eşkina": BehaviorProfile(
        optimal_temp_min=16, optimal_temp_max=23,
        wind_optimal_min=3, wind_optimal_max=16, wind_max_tolerable=28,
        wave_optimal_max=0.5, wave_max_tolerable=1.0,
        pressure_sensitivity=0.6,
        active_periods=["night", "dusk"],
        active_months=[],
        shore_habitat="kayalik_kiyi",
        shore_technique="dip takımı (gece, sakin sularda)",
    ),
    "Barbun": BehaviorProfile(
        optimal_temp_min=15, optimal_temp_max=23,
        wind_optimal_min=3, wind_optimal_max=18, wind_max_tolerable=30,
        wave_optimal_max=0.5, wave_max_tolerable=1.0,
        pressure_sensitivity=0.3,
        active_periods=["night", "dawn"],
        active_months=[6, 7, 8, 9, 10],
        shore_habitat="kumluk_kiyi",
        shore_technique="dip takımı (kum kurdu yem)",
    ),
    "Kefal": BehaviorProfile(
        optimal_temp_min=14, optimal_temp_max=24,
        wind_optimal_min=3, wind_optimal_max=20, wind_max_tolerable=35,
        wave_optimal_max=0.5, wave_max_tolerable=1.0,
        pressure_sensitivity=0.3,
        active_periods=["day", "dusk"],
        active_months=[],
        shore_habitat="liman_iskele",
        shore_technique="ekmek/mısır yemli yüzer takım",
    ),

    # ---------------- Yeni eklenen 17 tur ----------------
    "Hamsi": BehaviorProfile(
        optimal_temp_min=8, optimal_temp_max=14,
        wind_optimal_min=0, wind_optimal_max=20, wind_max_tolerable=35,
        wave_optimal_max=0.6, wave_max_tolerable=1.2,
        pressure_sensitivity=0.3,
        active_periods=["night", "dusk"],
        active_months=[11, 12, 1, 2, 3],
        shore_habitat="kiyi_yuzey_karadeniz",
        shore_technique="ince iğne takımı (gece, yüzeye yakın, sürü halinde)",
        note="Esas olarak Karadeniz kıyı balıkçılığında görülür",
    ),
    "Uskumru": BehaviorProfile(
        optimal_temp_min=14, optimal_temp_max=20,
        wind_optimal_min=5, wind_optimal_max=22, wind_max_tolerable=38,
        wave_optimal_max=0.7, wave_max_tolerable=1.4,
        pressure_sensitivity=0.4,
        active_periods=["dawn", "day", "dusk"],
        active_months=[4, 5, 10, 11],
        shore_habitat="iskele_akinti_hatti",
        shore_technique="ığrıp iğne veya küçük kaşık (sürü halinde gezer)",
    ),
    "Kolyoz": BehaviorProfile(
        optimal_temp_min=16, optimal_temp_max=22,
        wind_optimal_min=5, wind_optimal_max=22, wind_max_tolerable=38,
        wave_optimal_max=0.7, wave_max_tolerable=1.4,
        pressure_sensitivity=0.4,
        active_periods=["dawn", "day", "dusk"],
        active_months=[5, 6, 9, 10],
        shore_habitat="iskele_akinti_hatti",
        shore_technique="ığrıp iğne veya küçük kaşık",
    ),
    "Zargana": BehaviorProfile(
        optimal_temp_min=12, optimal_temp_max=19,
        wind_optimal_min=3, wind_optimal_max=18, wind_max_tolerable=30,
        wave_optimal_max=0.5, wave_max_tolerable=1.0,
        pressure_sensitivity=0.3,
        active_periods=["dawn", "day"],
        active_months=[3, 4, 5],
        shore_habitat="yuzey_kiyi",
        shore_technique="yüzeyde ince iğne / sahte yem (zargana takımı)",
    ),
    "Mercan": BehaviorProfile(
        optimal_temp_min=15, optimal_temp_max=21,
        wind_optimal_min=3, wind_optimal_max=16, wind_max_tolerable=28,
        wave_optimal_max=0.5, wave_max_tolerable=1.0,
        pressure_sensitivity=0.5,
        active_periods=["dawn", "day"],
        active_months=[4, 5, 6, 9, 10],
        shore_habitat="kayalik_derin_kiyi",
        shore_technique="dip takımı (karides/kalamar yem)",
    ),
    "Sargoz": BehaviorProfile(
        optimal_temp_min=15, optimal_temp_max=22,
        wind_optimal_min=3, wind_optimal_max=18, wind_max_tolerable=30,
        wave_optimal_max=0.5, wave_max_tolerable=1.0,
        pressure_sensitivity=0.4,
        active_periods=["dawn", "dusk"],
        active_months=[],
        shore_habitat="kayalik_kiyi",
        shore_technique="dip takımı (yeşil yosun/midye yem)",
    ),
    "Sarpa": BehaviorProfile(
        optimal_temp_min=17, optimal_temp_max=24,
        wind_optimal_min=3, wind_optimal_max=18, wind_max_tolerable=30,
        wave_optimal_max=0.5, wave_max_tolerable=1.0,
        pressure_sensitivity=0.3,
        active_periods=["day"],
        active_months=[6, 7, 8, 9],
        shore_habitat="kayalik_yosunlu_kiyi",
        shore_technique="ekmek/yosun yemli hafif takım",
    ),
    "Sarıağız": BehaviorProfile(
        optimal_temp_min=16, optimal_temp_max=23,
        wind_optimal_min=8, wind_optimal_max=25, wind_max_tolerable=40,
        wave_optimal_max=0.8, wave_max_tolerable=1.6,
        pressure_sensitivity=0.7,
        active_periods=["night", "dusk"],
        active_months=[9, 10, 11],
        shore_habitat="kayalik_derin_kiyi_veya_kumsal_surf",
        shore_technique="ağır dip takımı / canlı yem (gece, uzun atış)",
    ),
    "İskorpit": BehaviorProfile(
        optimal_temp_min=14, optimal_temp_max=22,
        wind_optimal_min=3, wind_optimal_max=16, wind_max_tolerable=28,
        wave_optimal_max=0.4, wave_max_tolerable=0.9,
        pressure_sensitivity=0.3,
        active_periods=["day", "dusk"],
        active_months=[],
        shore_habitat="kayalik_dip",
        shore_technique="dip takımı",
        note="Dikkat: sırt/kapak dikenleri zehirlidir, tutarken dikkatli olunmalı",
    ),
    "Trakonya": BehaviorProfile(
        optimal_temp_min=15, optimal_temp_max=23,
        wind_optimal_min=3, wind_optimal_max=18, wind_max_tolerable=30,
        wave_optimal_max=0.5, wave_max_tolerable=1.0,
        pressure_sensitivity=0.3,
        active_periods=["day"],
        active_months=[5, 6, 7, 8],
        shore_habitat="kumluk_kiyi",
        shore_technique="dip takımı",
        note="Dikkat: sırt dikeni zehirlidir, genelde kumda gizlenir",
    ),
    "Dil Balığı": BehaviorProfile(
        optimal_temp_min=10, optimal_temp_max=18,
        wind_optimal_min=3, wind_optimal_max=18, wind_max_tolerable=30,
        wave_optimal_max=0.5, wave_max_tolerable=1.0,
        pressure_sensitivity=0.3,
        active_periods=["day"],
        active_months=[10, 11, 4, 5],
        shore_habitat="kumluk_kiyi",
        shore_technique="dip takımı (kum kurdu yem, kumsaldan sörf atışı)",
    ),
    "Tekir": BehaviorProfile(
        optimal_temp_min=16, optimal_temp_max=24,
        wind_optimal_min=3, wind_optimal_max=18, wind_max_tolerable=30,
        wave_optimal_max=0.5, wave_max_tolerable=1.0,
        pressure_sensitivity=0.3,
        active_periods=["night", "dawn"],
        active_months=[4, 5, 9, 10],
        shore_habitat="kumluk_cakilli_kiyi",
        shore_technique="dip takımı (kum kurdu/karides yem)",
    ),
    "Kırlangıç": BehaviorProfile(
        optimal_temp_min=16, optimal_temp_max=23,
        wind_optimal_min=3, wind_optimal_max=18, wind_max_tolerable=30,
        wave_optimal_max=0.5, wave_max_tolerable=1.0,
        pressure_sensitivity=0.3,
        active_periods=["day"],
        active_months=[5, 6],
        shore_habitat="kumluk_kiyi",
        shore_technique="dip takımı (karides yem)",
    ),
    "Gelincik": BehaviorProfile(
        optimal_temp_min=10, optimal_temp_max=17,
        wind_optimal_min=3, wind_optimal_max=16, wind_max_tolerable=28,
        wave_optimal_max=0.4, wave_max_tolerable=0.9,
        pressure_sensitivity=0.4,
        active_periods=["night"],
        active_months=[11, 12, 1, 2],
        shore_habitat="kayalik_dip",
        shore_technique="dip takımı (gece, kayalık diplerde)",
    ),
    "Deniz Yılanı": BehaviorProfile(
        optimal_temp_min=12, optimal_temp_max=20,
        wind_optimal_min=3, wind_optimal_max=20, wind_max_tolerable=35,
        wave_optimal_max=0.6, wave_max_tolerable=1.2,
        pressure_sensitivity=0.4,
        active_periods=["night"],
        active_months=[],
        shore_habitat="kayalik_derin_kiyi",
        shore_technique="ağır dip takımı (gece, güçlü misina gerekir)",
        note="Conger/deniz yılan balığı - kayalık oyuklarda yaşar",
    ),
    "Minekop": BehaviorProfile(
        optimal_temp_min=15, optimal_temp_max=23,
        wind_optimal_min=5, wind_optimal_max=20, wind_max_tolerable=35,
        wave_optimal_max=0.6, wave_max_tolerable=1.2,
        pressure_sensitivity=0.5,
        active_periods=["dusk", "night"],
        active_months=[5, 6, 9, 10],
        shore_habitat="kumluk_kayalik_karisik_kiyi",
        shore_technique="dip takımı (canlı yem, gece/alacakaranlık)",
    ),
    "Gümüş": BehaviorProfile(
        optimal_temp_min=12, optimal_temp_max=22,
        wind_optimal_min=0, wind_optimal_max=15, wind_max_tolerable=28,
        wave_optimal_max=0.4, wave_max_tolerable=0.8,
        pressure_sensitivity=0.2,
        active_periods=["day"],
        active_months=[],
        shore_habitat="sig_kiyi",
        shore_technique="ince iğne takımı (çok sığ suda, kalabalık sürüler)",
    ),
}


def get_profile(common_name_tr: str) -> BehaviorProfile:
    if common_name_tr not in BEHAVIOR_PROFILES:
        raise KeyError(
            f"'{common_name_tr}' icin davranis profili tanimli degil. "
            f"Mevcut turler: {list(BEHAVIOR_PROFILES.keys())}"
        )
    return BEHAVIOR_PROFILES[common_name_tr]


def list_species() -> List[str]:
    return list(BEHAVIOR_PROFILES.keys())
