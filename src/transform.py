import pandas as pd
from extract import fetch_weather, fetch_air_quality

def categorize_aqi(aqi):
    if aqi is None:
        return "Unknown"
    if aqi <= 50:
        return "Good"
    elif aqi <= 100:
        return "Moderate"
    elif aqi <= 150:
        return "Unhealthy for Sensitive Groups"
    elif aqi <= 200:
        return "Unhealthy"
    elif aqi <= 300:
        return "Very Unhealthy"
    return "Hazardous"

def transform_data(weather_json, aqi_json, city="Surat"):
    w = weather_json["current"]
    a = aqi_json["current"]

    record = {
        "recorded_at": pd.to_datetime(w["time"]),
        "city": city,
        "temperature_c": w.get("temperature_2m"),
        "humidity_pct": w.get("relative_humidity_2m"),
        "wind_speed_kmh": w.get("wind_speed_10m"),
        "pm10": a.get("pm10"),
        "pm2_5": a.get("pm2_5"),
        "us_aqi": a.get("us_aqi"),
        "aqi_category": categorize_aqi(a.get("us_aqi")),
    }

    df = pd.DataFrame([record])
    return df

if __name__ == "__main__":
    weather = fetch_weather()
    aqi = fetch_air_quality()
    df = transform_data(weather, aqi)
    print(df.to_string(index=False))