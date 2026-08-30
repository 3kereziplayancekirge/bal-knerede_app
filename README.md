# Fishing AI V0.3

Bu sürüm, çalışan FastAPI + PostgreSQL/PostGIS + Redis altyapısına gerçek çevresel veri katmanı ekler.

## Yeni

- Open-Meteo Weather API ile anlık hava koşulları
- Open-Meteo Marine API ile dalga, deniz yüzeyi sıcaklığı ve akıntı verileri
- Redis ile 10 dakikalık cache
- Alınan koşulların PostgreSQL'e `weather_observations` ve `water_conditions` olarak kaydı
- `/api/conditions/current` endpointi

Open-Meteo'nun resmi dokümantasyonuna göre Weather API güncel hava değişkenlerini, Marine API ise dalga yüksekliği/yönü/periyodu, deniz yüzeyi sıcaklığı ve okyanus akıntısı gibi değişkenleri sağlayabiliyor. Prototipte bu sağlayıcı kullanılıyor. Üretime çıkarken ticari kullanım/limitler ve atıf/lisans şartları ayrıca değerlendirilmelidir.

## Çalıştırma

Mevcut V0.2 klasörünün yerine bu sürümü kullanın. İlk kurulum:

```powershell
docker compose up --build
```

Swagger:

`http://localhost:8000/docs`

## İlk test

Swagger'da:

`GET /api/conditions/current`

örnek:

- lat: `40.98`
- lon: `27.51`
- save: `true`

Beklenen sonuçta `weather` ve `marine` alanları bulunur.

## Not

PostgreSQL volume'u daha önce oluşturulduysa mevcut init SQL'leri yeniden çalışmaz. Bu sürüm yeni tablo gerektirmediği için mevcut V0.2 veritabanıyla çalışır.
