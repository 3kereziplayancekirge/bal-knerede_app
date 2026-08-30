-- 003_seed_additional_species.sql
--
-- V0.4.2 icin: kiyidan avlanabilen 17 ek deniz turunu 'species'
-- tablosuna ekler ve demo meralarla (fishing_spots) varsayilan
-- eslestirmelerini (spot_species) olusturur.
--
-- Bu dosya database/init/ klasorune 002_seed.sql'den SONRA calisacak
-- sekilde konulmustur (003 numarasi). ANCAK: Postgres init script'leri
-- SADECE veritabani ilk kez olusturulurken (volume BOS iken) calisir.
-- Senin projende postgres verisi zaten mevcut oldugu icin bu dosyayi
-- database/init/ klasorune koymak TEK BASINA YETERLI DEGIL.
--
-- Bu SQL'i mevcut, zaten calisan veritabanina uygulamak icin
-- ASAGIDAKI IKI YONTEMDEN BIRINI kullan:
--
-- YONTEM A (veri kaybetmeden, ONERILEN):
--   1) Bu dosyayi projenin database/init/ klasorune kopyala
--      (ileride "docker compose down -v" ile sifirdan kurulum
--      yapildiginda otomatik calissin diye).
--   2) Mevcut calisan container'a dogrudan uygula:
--
--      docker exec -i fishing-ai-v03-postgres-1 psql -U fishing -d fishing < 003_seed_additional_species.sql
--
--      (Container adi farkliysa "docker ps" ile kontrol et.)
--
-- YONTEM B (demo veriyi sifirlamak sorun degilse):
--   1) Dosyayi database/init/ klasorune koy.
--   2) docker compose down -v   (DIKKAT: volume silinir, tum veri gider)
--   3) docker compose up --build  (init scriptleri sirayla yeniden calisir)

INSERT INTO species (common_name_tr,scientific_name,family,water_type,description,min_depth_m,max_depth_m,min_temperature_c,max_temperature_c) VALUES
('Hamsi','Engraulis encrasicolus','Engraulidae','sea','Karadeniz''in simge turu, kis aylarinda kiyiya yaklasan pelajik balik.',5,50,6,20),
('Uskumru','Scomber scombrus','Scombridae','sea','Gocmen, suru halinde gezen pelajik tur.',5,100,10,24),
('Kolyoz','Scomber japonicus','Scombridae','sea','Uskumruya benzer, daha sicak sulari tercih eden pelajik tur.',5,100,12,25),
('Zargana','Belone belone','Belonidae','sea','Yuzeye yakin gezen, uzun govdeli tur.',0.5,20,9,23),
('Mercan','Pagellus erythrinus','Sparidae','sea','Kayalik kiyilarda ve derin taslik alanlarda bulunur.',5,100,12,24),
('Sargoz','Diplodus sargus','Sparidae','sea','Kayalik kiyilarin yaygin sparid turu.',1,30,10,25),
('Sarpa','Sarpa salpa','Sparidae','sea','Yosunlu kayalik kiyilari seven otcul tur.',1,20,14,27),
('Sarıağız','Argyrosomus regius','Sciaenidae','sea','Buyuk boy, kayalik/kumsal kiyilarda av edilen degerli tur.',5,60,12,26),
('İskorpit','Scorpaena scrofa','Scorpaenidae','sea','Kayalik diplerde yasar, sirt dikenleri zehirlidir.',1,50,10,25),
('Trakonya','Trachinus draco','Trachinidae','sea','Kumluk kiyilarda kumun icine gomulur, sirt dikeni zehirlidir.',1,30,12,26),
('Dil Balığı','Solea solea','Soleidae','sea','Kumluk/camurlu tabanlarda yasayan yassi balik.',5,60,6,21),
('Tekir','Mullus surmuletus','Mullidae','sea','Barbuna benzer, kumluk ve cakilli tabanlarda bulunur.',5,100,12,27),
('Kırlangıç','Chelidonichthys lucerna','Triglidae','sea','Kumluk kiyilarda dip boyunca gezen tur.',5,60,12,26),
('Gelincik','Gaidropsarus mediterraneus','Lotidae','sea','Kayalik diplerde, genellikle gece aktif olan tur.',1,50,7,20),
('Deniz Yılanı','Conger conger','Congridae','sea','Kayalik oyuklarda yasayan, gece avlanan buyuk tur.',2,100,9,23),
('Minekop','Umbrina cirrosa','Sciaenidae','sea','Kumluk ve kayalik karisik tabanlarda bulunan tur.',2,60,12,26),
('Gümüş','Atherina hepsetus','Atherinidae','sea','Cok sig kiyi sularinda kucuk suruler halinde yasar.',0.2,10,9,25)
ON CONFLICT (common_name_tr) DO NOTHING;

-- Yeni turleri (ve varsa henuz eslesmemis eski turleri) mevcut demo
-- meralarla varsayilan (notr) skorlarla eslestirir. Zaten 002_seed.sql
-- ile ozel skor atanmis olan Levrek/Karagoz/Mirmir eslesmeleri
-- ON CONFLICT DO NOTHING sayesinde ETKILENMEZ, oldugu gibi kalir.
INSERT INTO spot_species(spot_id,species_id,abundance_score,seasonal_score,confidence_score)
SELECT s.id, sp.id, 50, 50, 40
FROM fishing_spots s CROSS JOIN species sp
WHERE s.is_demo = TRUE AND sp.water_type = 'sea'
ON CONFLICT DO NOTHING;
