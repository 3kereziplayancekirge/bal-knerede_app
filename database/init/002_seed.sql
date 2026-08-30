INSERT INTO species (common_name_tr,scientific_name,family,water_type,description,min_depth_m,max_depth_m,min_temperature_c,max_temperature_c) VALUES
('Levrek','Dicentrarchus labrax','Moronidae','sea','Marmara ve Ege dahil kıyısal sularda yaygın tür.',0.5,30,8,24),
('Çipura','Sparus aurata','Sparidae','sea','Kıyı ve lagünlerde yaygın sparid.',0.5,40,10,27),
('Lüfer','Pomatomus saltatrix','Pomatomidae','sea','Göçmen yırtıcı; Marmara için önemli hedef tür.',1,40,10,24),
('İstavrit','Trachurus mediterraneus','Carangidae','sea','Sürü halinde bulunan pelajik tür.',2,100,8,23),
('Palamut','Sarda sarda','Scombridae','sea','Göçmen pelajik yırtıcı.',2,80,12,25),
('Karagöz','Diplodus vulgaris','Sparidae','sea','Kayalık ve taşlık kıyılarda görülen tür.',1,30,10,25),
('Mırmır','Lithognathus mormyrus','Sparidae','sea','Kumlu tabanlarda kıyı balıkçılığının hedeflerinden.',1,30,12,26),
('Eşkina','Sciaena umbra','Sciaenidae','sea','Kayalık kıyıları seven kıyısal tür.',1,30,12,25),
('Barbun','Mullus barbatus','Mullidae','sea','Kumlu ve çamurlu tabanlarla ilişkili.',5,100,10,25),
('Kefal','Mugil cephalus','Mugilidae','sea','Kıyısal ve geçiş sularında yaygın.',0.5,20,8,28),
('Sazan','Cyprinus carpio','Cyprinidae','lake','Tatlı sularda yaygın.',1,20,5,28),
('Turna','Esox lucius','Esocidae','lake','Yırtıcı tatlı su balığı.',1,25,5,24),
('Sudak','Sander lucioperca','Percidae','lake','Göl ve barajlarda önemli yırtıcı.',2,40,5,24),
('Yayın','Silurus glanis','Siluridae','lake','Büyük tatlı su yırtıcısı.',2,50,10,28),
('Alabalık','Salmo trutta','Salmonidae','river','Soğuk ve oksijenli sularda yaşar.',0.5,15,3,18)
ON CONFLICT (common_name_tr) DO NOTHING;

INSERT INTO fishing_spots(name,water_type,description,location,access_type,coast_type,bottom_type,structure_type,average_depth_m,is_demo)
VALUES
('Demo Mera - Marmara A','sea','Geliştirme amaçlı örnek mera kaydı.',ST_SetSRID(ST_MakePoint(27.50,40.98),4326)::geography,'shore','rocky','mixed','reef',2.5,TRUE),
('Demo Mera - Marmara B','sea','Geliştirme amaçlı örnek mera kaydı.',ST_SetSRID(ST_MakePoint(27.58,40.99),4326)::geography,'shore','sandy','sand','dropoff',4.0,TRUE),
('Demo Mera - Marmara C','sea','Geliştirme amaçlı örnek mera kaydı.',ST_SetSRID(ST_MakePoint(27.45,40.96),4326)::geography,'boat','rocky','rock','reef',7.0,TRUE)
ON CONFLICT DO NOTHING;

INSERT INTO spot_species(spot_id,species_id,abundance_score,seasonal_score,confidence_score)
SELECT s.id,sp.id,
CASE sp.common_name_tr WHEN 'Levrek' THEN 85 WHEN 'Karagöz' THEN 72 WHEN 'Mırmır' THEN 65 ELSE 50 END,
CASE sp.common_name_tr WHEN 'Levrek' THEN 82 WHEN 'Karagöz' THEN 70 WHEN 'Mırmır' THEN 68 ELSE 50 END,
35
FROM fishing_spots s CROSS JOIN species sp
WHERE s.is_demo=TRUE AND sp.common_name_tr IN ('Levrek','Karagöz','Mırmır')
ON CONFLICT DO NOTHING;
