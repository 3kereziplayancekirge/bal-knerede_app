CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS species (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    common_name_tr VARCHAR(100) NOT NULL UNIQUE,
    scientific_name VARCHAR(150),
    family VARCHAR(100),
    water_type VARCHAR(30) NOT NULL CHECK (water_type IN ('sea','lake','river','dam','lagoon','other')),
    description TEXT,
    min_depth_m NUMERIC(6,2),
    max_depth_m NUMERIC(6,2),
    min_temperature_c NUMERIC(5,2),
    max_temperature_c NUMERIC(5,2),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS fishing_spots (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(200) NOT NULL,
    water_type VARCHAR(30) NOT NULL,
    description TEXT,
    location GEOGRAPHY(POINT,4326) NOT NULL,
    access_type VARCHAR(50),
    coast_type VARCHAR(100),
    bottom_type VARCHAR(100),
    structure_type VARCHAR(100),
    vegetation_type VARCHAR(100),
    average_depth_m NUMERIC(6,2),
    reliability_score NUMERIC(5,2) DEFAULT 50,
    is_demo BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_fishing_spots_location ON fishing_spots USING GIST(location);

CREATE TABLE IF NOT EXISTS spot_species (
    spot_id UUID REFERENCES fishing_spots(id) ON DELETE CASCADE,
    species_id UUID REFERENCES species(id) ON DELETE CASCADE,
    abundance_score NUMERIC(5,2) DEFAULT 50,
    seasonal_score NUMERIC(5,2) DEFAULT 50,
    confidence_score NUMERIC(5,2) DEFAULT 50,
    PRIMARY KEY (spot_id,species_id)
);

CREATE TABLE IF NOT EXISTS weather_observations (
    id BIGSERIAL PRIMARY KEY,
    observed_at TIMESTAMPTZ NOT NULL,
    location GEOGRAPHY(POINT,4326) NOT NULL,
    air_temperature_c NUMERIC(5,2),
    humidity_percent NUMERIC(5,2),
    pressure_hpa NUMERIC(7,2),
    wind_speed_kmh NUMERIC(6,2),
    wind_direction_deg NUMERIC(6,2),
    wind_gust_kmh NUMERIC(6,2),
    cloud_cover_percent NUMERIC(5,2),
    precipitation_mm NUMERIC(7,2),
    source_name VARCHAR(100)
);
CREATE INDEX IF NOT EXISTS idx_weather_location ON weather_observations USING GIST(location);
CREATE INDEX IF NOT EXISTS idx_weather_time ON weather_observations(observed_at);

CREATE TABLE IF NOT EXISTS water_conditions (
    id BIGSERIAL PRIMARY KEY,
    observed_at TIMESTAMPTZ NOT NULL,
    location GEOGRAPHY(POINT,4326) NOT NULL,
    water_temperature_c NUMERIC(5,2),
    wave_height_m NUMERIC(6,2),
    wave_period_s NUMERIC(6,2),
    current_speed_ms NUMERIC(6,3),
    salinity_psu NUMERIC(6,3),
    turbidity_ntu NUMERIC(8,3),
    source_name VARCHAR(100)
);
CREATE INDEX IF NOT EXISTS idx_water_location ON water_conditions USING GIST(location);
CREATE INDEX IF NOT EXISTS idx_water_time ON water_conditions(observed_at);

CREATE TABLE IF NOT EXISTS data_sources (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_type VARCHAR(40) NOT NULL,
    name VARCHAR(200) NOT NULL,
    source_url TEXT,
    publisher VARCHAR(200),
    license TEXT,
    credibility_score NUMERIC(5,2) DEFAULT 50,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS social_media_observations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_id UUID REFERENCES data_sources(id),
    platform VARCHAR(50),
    external_id VARCHAR(255),
    url TEXT,
    title TEXT,
    description TEXT,
    published_at TIMESTAMPTZ,
    channel_name VARCHAR(255),
    language VARCHAR(10),
    transcript TEXT,
    processed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS extracted_observations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    social_observation_id UUID REFERENCES social_media_observations(id) ON DELETE CASCADE,
    species_id UUID REFERENCES species(id),
    extracted_species_name VARCHAR(150),
    species_confidence NUMERIC(5,4),
    location_text TEXT,
    location_confidence NUMERIC(5,4),
    extracted_date DATE,
    date_confidence NUMERIC(5,4),
    extracted_time TIME,
    time_confidence NUMERIC(5,4),
    technique TEXT,
    bait TEXT,
    fish_count INTEGER,
    count_confidence NUMERIC(5,4),
    overall_confidence NUMERIC(5,4),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS catch_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    species_id UUID REFERENCES species(id),
    spot_id UUID REFERENCES fishing_spots(id),
    source_id UUID REFERENCES data_sources(id),
    caught_at TIMESTAMPTZ,
    location GEOGRAPHY(POINT,4326),
    result VARCHAR(20) NOT NULL DEFAULT 'unknown' CHECK (result IN ('caught','not_caught','unknown')),
    fish_count INTEGER DEFAULT 0,
    total_weight_g NUMERIC(10,2),
    fishing_duration_minutes INTEGER,
    technique TEXT,
    bait TEXT,
    confidence_score NUMERIC(5,2),
    created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_catch_location ON catch_events USING GIST(location);
CREATE INDEX IF NOT EXISTS idx_catch_species_date ON catch_events(species_id,caught_at);

CREATE TABLE IF NOT EXISTS model_predictions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    model_name VARCHAR(100) NOT NULL,
    model_version VARCHAR(50) NOT NULL,
    species_id UUID REFERENCES species(id),
    spot_id UUID REFERENCES fishing_spots(id),
    prediction_time TIMESTAMPTZ NOT NULL,
    catch_probability NUMERIC(6,5),
    bite_score NUMERIC(5,2),
    confidence_score NUMERIC(5,2),
    created_at TIMESTAMPTZ DEFAULT NOW()
);
