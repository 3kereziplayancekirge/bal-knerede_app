-- 004_add_data_source_app.sql
--
-- V0.5: Kullanici av kaydi (catch_events) ozelligi icin gereken
-- data_sources kaydini ekler. catch_events tablosu zaten 001_schema.sql
-- icinde tanimliydi (source_id sutunu ile) ama hicbir 'app' kaynagi
-- olusturulmamisti.
--
-- Nasil uygulanir (calisan veritabanina, veri kaybetmeden):
--   docker exec -i fishing-ai-v03-postgres-1 psql -U fishing -d fishing < 004_add_data_source_app.sql
--
-- Sifirdan kurulumda otomatik calismasi icin dosyayi ayrica
-- database/init/ klasorune de koyun.

INSERT INTO data_sources (source_type, name, source_url, publisher, license, credibility_score)
SELECT 'app',
       'Kullanıcı Av Kaydı (Mobil/Web Uygulaması)',
       NULL,
       'Fishing AI Kullanıcıları',
       'Kullanıcı beyanına dayalı, uygulama içi gönüllü paylaşım',
       60
WHERE NOT EXISTS (
    SELECT 1 FROM data_sources WHERE source_type = 'app'
);
