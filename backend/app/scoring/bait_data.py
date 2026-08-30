"""
bait_data.py

Genisletilmis yem kutuphanesi. Turkiye kiyi balikciligi forum ve
rehberlerinde (surfcastingtakimi.com.tr, trakav.com, canlikurt.com,
baliksevdam.com forumu, cinkurdu.com gibi kaynaklarda tekrar eden
bilgiler derlenerek) olusturulmus V1 referans veridir - bilimsel
kesinlik iddia etmez, yaygin amator pratigini yansitir.

Her tur icin BAIT_OPTIONS listesi ONCELIK SIRALI'dir: ilk eleman en
sik onerilen/en etkili kabul edilen yemdir.
"""

from dataclasses import dataclass


@dataclass
class BaitInfo:
    display_name: str
    category: str          # "kurt", "kabuklu", "canlı_balık", "diğer"
    description: str
    storage_tip: str


BAIT_LIBRARY: dict[str, BaitInfo] = {
    "sulunez": BaitInfo(
        "Sülünez", "kabuklu",
        "Kumluk zeminde dik yaşayan, 8-10 cm boyunda midye cinsi bir deniz kabuklusu. "
        "Neredeyse tüm dip balıkları için etkilidir.",
        "Islak beze veya gazete kağıdına sarıp serin yerde sakla; canlı kullanımda en iyi sonucu verir.",
    ),
    "cin_kurdu": BaitInfo(
        "Çin Kurdu", "kurt",
        "Küçük-orta boy dip balıkları için çok tercih edilen canlı kurt türü, özellikle sparid (mırmır, çipura, sargoz) grubunda etkili.",
        "Nemli ortamda, serin ve karanlık yerde sakla; kuruması durumunda etkisini kaybeder.",
    ),
    "boru_kurdu": BaitInfo(
        "Boru Kurdu", "kurt",
        "Dayanıklı yapısı sayesinde uzun süre oltada kalabilen, surf casting ve derin dip avında tercih edilen kurt türü.",
        "Nemli kumla dolu kapta serin yerde saklanmalı; çin kurduna göre daha dayanıklıdır.",
    ),
    "mamun": BaitInfo(
        "Mamun (Bibi)", "kabuklu",
        "Küçük-orta boy balıklar için hareketli yapısıyla dikkat çeken bir kabuklu deniz canlısı.",
        "Serin ve nemli ortamda saklanmalı, uzun süre bekletilmemeli.",
    ),
    "subye": BaitInfo(
        "Sübye", "diğer",
        "Yumuşak dokusu ve güçlü kokusuyla özellikle istavrit gibi türleri cezbeden kalamar/mürekkep balığı bazlı yem.",
        "Dilimlenip dondurularak uzun süre saklanabilir.",
    ),
    "teke": BaitInfo(
        "Teke", "canlı_balık",
        "Palamut avında en çok tercih edilen canlı yemlerden biri; güçlü çekiş ve hareketlilik sağlar.",
        "Canlı yem kovasında, oksijeni bol ve serin suda saklanmalı.",
    ),
    "karides": BaitInfo(
        "Karides", "diğer",
        "Çok yönlü, neredeyse tüm dip balıklarında işe yarayan klasik yem.",
        "Taze veya dondurulmuş kullanılabilir; canlısı daha etkilidir.",
    ),
    "midye": BaitInfo(
        "Midye", "kabuklu",
        "Yumuşak yapısı ve doğal kokusuyla birçok tür için ideal, kolay bulunan bir yem.",
        "Kabuğundan çıkarılmış hali serin yerde kısa süre saklanabilir.",
    ),
    "yengec": BaitInfo(
        "Yengeç (küçük)", "canlı_balık",
        "Özellikle Palamut ve Sarıağız gibi büyük/güçlü avcı balıklar için etkili, dayanıklı bir yemdir.",
        "Canlı yem kovasında nemli tutulmalı.",
    ),
    "canli_balik": BaitInfo(
        "Canlı Küçük Balık (istavrit/izmarit/sardalya)", "canlı_balık",
        "Lüfer gibi büyük avcı balıklar için en etkili yemlerden biri; canlı hareketiyle dikkat çeker.",
        "Canlı yem kovasında havalandırmalı suda taşınmalı.",
    ),
    "yosun": BaitInfo(
        "Yeşil Yosun", "diğer",
        "Otçul/karışık beslenen türler (Sargoz, Sarpa gibi) için etkili bitkisel yem.",
        "Taze tutulmalı, kurumaya bırakılmamalı.",
    ),
    "ekmek_misir": BaitInfo(
        "Ekmek İçi / Mısır", "diğer",
        "Kefal ve Gümüş gibi yüzeye yakın, karışık beslenen türler için klasik ve ucuz yem.",
        "Kuru saklanabilir, kullanmadan önce hafif nemlendirilmesi tavsiye edilir.",
    ),
    "kum_kurdu": BaitInfo(
        "Kum Kurdu", "kurt",
        "Kumluk kıyılarda dip balıkları (Barbun, Tekir, Dil Balığı) için standart yemlerden biri.",
        "Nemli kum içinde serin yerde saklanmalı.",
    ),
    "sahte_yem": BaitInfo(
        "Sahte Yem (Kaşık/Simülatör)", "diğer",
        "Lüfer, Palamut, Zargana gibi hareketli avcı balıklar için canlı yem yerine kullanılan yapay uyaran.",
        "Saklama gerekmez; paslanmaya karşı kuru tutulmalı.",
    ),
    "balik_parcasi": BaitInfo(
        "Ölü Balık Parçası", "diğer",
        "Gece avlanan dipçi türler (Gelincik, Deniz Yılanı) için güçlü koku bırakan etkili yem.",
        "Dondurularak uzun süre saklanabilir.",
    ),
}


# Tur -> oncelik sirali yem anahtar listesi (BAIT_LIBRARY anahtarlariyla eslesir)
SPECIES_BAITS: dict[str, list[str]] = {
    "Levrek":       ["sulunez", "mamun", "cin_kurdu", "karides"],
    "Çipura":       ["sulunez", "mamun", "yengec", "karides", "midye"],
    "Lüfer":        ["canli_balik", "sahte_yem", "balik_parcasi"],
    "İstavrit":     ["sulunez", "cin_kurdu", "boru_kurdu", "subye"],
    "Palamut":      ["teke", "canli_balik", "yengec", "midye", "sahte_yem"],
    "Karagöz":      ["cin_kurdu", "midye", "yosun"],
    "Mırmır":       ["sulunez", "cin_kurdu", "mamun", "karides"],
    "Eşkina":       ["karides", "cin_kurdu"],
    "Barbun":       ["kum_kurdu", "boru_kurdu", "karides"],
    "Kefal":        ["ekmek_misir", "kum_kurdu"],
    "Hamsi":        ["subye"],
    "Uskumru":      ["sahte_yem", "subye"],
    "Kolyoz":       ["sahte_yem", "subye"],
    "Zargana":      ["sahte_yem", "subye"],
    "Mercan":       ["karides", "sulunez", "midye"],
    "Sargoz":       ["cin_kurdu", "midye", "yosun"],
    "Sarpa":        ["ekmek_misir", "yosun"],
    "Sarıağız":     ["canli_balik", "yengec", "balik_parcasi"],
    "İskorpit":     ["karides", "cin_kurdu"],
    "Trakonya":     ["kum_kurdu", "boru_kurdu"],
    "Dil Balığı":   ["kum_kurdu", "boru_kurdu"],
    "Tekir":        ["kum_kurdu", "sulunez", "karides"],
    "Kırlangıç":    ["karides", "kum_kurdu"],
    "Gelincik":     ["balik_parcasi", "karides"],
    "Deniz Yılanı": ["balik_parcasi", "canli_balik"],
    "Minekop":      ["sulunez", "canli_balik"],
    "Gümüş":        ["ekmek_misir"],
}


def get_bait_options(species_name: str) -> list[dict]:
    keys = SPECIES_BAITS.get(species_name, [])
    result = []
    for k in keys:
        info = BAIT_LIBRARY.get(k)
        if info:
            result.append({
                "name": info.display_name,
                "category": info.category,
                "description": info.description,
                "storage_tip": info.storage_tip,
            })
    return result
