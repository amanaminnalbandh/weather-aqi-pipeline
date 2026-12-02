import requests

LATITUDE = 21.1959
LONGITUDE = 72.8302
TIMEZONE = "Asia/Kolkata"

def fetch_weather():
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
        "timezone": TIMEZONE,
    }
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    return response.json()

def fetch_air_quality():
    url = "https://air-quality-api.open-meteo.com/v1/air-quality"
    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "current": "pm10,pm2_5,us_aqi",
        "timezone": TIMEZONE,
    }
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    return response.json()

if __name__ == "__main__":
    weather_data = fetch_weather()
    aqi_data = fetch_air_quality()

    print("Weather:", weather_data["current"])
    print("AQI:", aqi_data["current"])