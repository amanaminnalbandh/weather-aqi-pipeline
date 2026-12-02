import os
import psycopg2
from dotenv import load_dotenv
from extract import fetch_weather, fetch_air_quality
from transform import transform_data

load_dotenv()

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS weather_aqi (
    id SERIAL PRIMARY KEY,
    recorded_at TIMESTAMP NOT NULL,
    city VARCHAR(100) NOT NULL,
    temperature_c FLOAT,
    humidity_pct INT,
    wind_speed_kmh FLOAT,
    pm10 FLOAT,
    pm2_5 FLOAT,
    us_aqi INT,
    aqi_category VARCHAR(50),
    UNIQUE (recorded_at, city)
);
"""

INSERT_SQL = """
INSERT INTO weather_aqi (
    recorded_at, city, temperature_c, humidity_pct,
    wind_speed_kmh, pm10, pm2_5, us_aqi, aqi_category
)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
ON CONFLICT (recorded_at, city) DO NOTHING;
"""

def load_to_postgres(df):
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise ValueError("DATABASE_URL not found in .env file.")

    with psycopg2.connect(db_url) as conn:
        with conn.cursor() as cur:
            cur.execute(CREATE_TABLE_SQL)
            for row in df.itertuples(index=False):
                cur.execute(INSERT_SQL, (
                    row.recorded_at.to_pydatetime(),
                    row.city,
                    float(row.temperature_c) if row.temperature_c is not None else None,
                    int(row.humidity_pct) if row.humidity_pct is not None else None,
                    float(row.wind_speed_kmh) if row.wind_speed_kmh is not None else None,
                    float(row.pm10) if row.pm10 is not None else None,
                    float(row.pm2_5) if row.pm2_5 is not None else None,
                    int(row.us_aqi) if row.us_aqi is not None else None,
                    row.aqi_category,
                ))
        conn.commit()
    print("Data loaded successfully into Cloud PostgreSQL.")

if __name__ == "__main__":
    weather = fetch_weather()
    aqi = fetch_air_quality()
    df = transform_data(weather, aqi)
    load_to_postgres(df)