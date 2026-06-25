"""
Data fetcher for all real-time environmental APIs.
Covers: Open-Meteo (weather), Open-Meteo Flood (GloFAS), OpenAQ (air quality).
All APIs are free-tier / no-key required (except OpenAQ optional).
"""

import httpx
import asyncio
from typing import Optional
from config import get_settings

settings = get_settings()

# ─── City geocode lookup (minimal set for India) ─────────────────────────────
CITY_COORDS: dict[str, tuple[float, float]] = {
    "delhi": (28.6139, 77.2090),
    "new delhi": (28.6139, 77.2090),
    "mumbai": (19.0760, 72.8777),
    "bangalore": (12.9716, 77.5946),
    "bengaluru": (12.9716, 77.5946),
    "hyderabad": (17.3850, 78.4867),
    "chennai": (13.0827, 80.2707),
    "kolkata": (22.5726, 88.3639),
    "pune": (18.5204, 73.8567),
    "ahmedabad": (23.0225, 72.5714),
    "jaipur": (26.9124, 75.7873),
    "lucknow": (26.8467, 80.9462),
    "bhopal": (23.2599, 77.4126),
    "patna": (25.5941, 85.1376),
    "bhubaneswar": (20.2961, 85.8245),
    "guwahati": (26.1445, 91.7362),
    "chandigarh": (30.7333, 76.7794),
    "srinagar": (34.0837, 74.7973),
    "shimla": (31.1048, 77.1734),
    "dehradun": (30.3165, 78.0322),
    "nagpur": (21.1458, 79.0882),
    "surat": (21.1702, 72.8311),
    "visakhapatnam": (17.6868, 83.2185),
    "varanasi": (25.3176, 82.9739),
    "indore": (22.7196, 75.8577),
}


def get_coords(city: str) -> tuple[float, float]:
    """Return (lat, lon) for a city name. Falls back to Delhi if unknown."""
    return CITY_COORDS.get(city.lower().strip(), (28.6139, 77.2090))


# ─── Weather (Open-Meteo) ─────────────────────────────────────────────────────
async def fetch_weather(lat: float, lon: float, city: str = "") -> dict:
    """
    Fetch current weather and 7-day forecast.
    Uses WeatherAPI.com forecast endpoint if settings.weatherapi_key is set,
    otherwise falls back to Open-Meteo.
    """
    if settings.weatherapi_key and settings.weatherapi_key != "your_weatherapi_key_here":
        url = "http://api.weatherapi.com/v1/forecast.json"
        # WeatherAPI works better with city names than coordinates
        query = city if city else f"{lat},{lon}"
        params = {
            "key": settings.weatherapi_key,
            "q": query,
            "days": 7,
            "aqi": "yes",
            "alerts": "no",
        }
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                res = await client.get(url, params=params)
                res.raise_for_status()
                data = res.json()

            current = data.get("current", {})
            forecastday = data.get("forecast", {}).get("forecastday", [])

            dates = []
            max_temp = []
            min_temp = []
            precipitation = []
            max_windspeed = []

            for fd in forecastday:
                dates.append(fd.get("date"))
                day_data = fd.get("day", {})
                max_temp.append(day_data.get("maxtemp_c"))
                min_temp.append(day_data.get("mintemp_c"))
                precipitation.append(day_data.get("totalprecip_mm"))
                max_windspeed.append(day_data.get("maxwind_kph"))

            # Extract AQI data from WeatherAPI.com response
            air_quality = current.get("air_quality", {})

            return {
                "temperature": current.get("temp_c"),
                "windspeed": current.get("wind_kph"),
                "weathercode": None,
                "is_day": current.get("is_day") == 1,
                "humidity": current.get("humidity"),
                "feels_like": current.get("feelslike_c"),
                "condition": current.get("condition", {}).get("text", ""),
                "uv": current.get("uv"),
                "daily": {
                    "dates": dates[:7],
                    "max_temp": max_temp[:7],
                    "min_temp": min_temp[:7],
                    "precipitation": precipitation[:7],
                    "max_windspeed": max_windspeed[:7],
                },
                "air_quality": air_quality if air_quality else None,
                "provider": "WeatherAPI.com"
            }
        except Exception as e:
            print(f"[WARNING] WeatherAPI.com failed: {e}. Falling back to Open-Meteo.")

    # Fallback to Open-Meteo
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current_weather": True,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,windspeed_10m_max",
        "hourly": "relativehumidity_2m,apparent_temperature",
        "timezone": "Asia/Kolkata",
        "forecast_days": 7,
    }
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            res = await client.get(url, params=params)
            res.raise_for_status()
            data = res.json()

        current = data.get("current_weather", {})
        daily = data.get("daily", {})
        hourly = data.get("hourly", {})

        # Get today's humidity (first value)
        humidity = hourly.get("relativehumidity_2m", [None])[0]
        feels_like = hourly.get("apparent_temperature", [None])[0]

        return {
            "temperature": current.get("temperature"),
            "windspeed": current.get("windspeed"),
            "weathercode": current.get("weathercode"),
            "is_day": current.get("is_day"),
            "humidity": humidity,
            "feels_like": feels_like,
            "daily": {
                "dates": daily.get("time", [])[:7],
                "max_temp": daily.get("temperature_2m_max", [])[:7],
                "min_temp": daily.get("temperature_2m_min", [])[:7],
                "precipitation": daily.get("precipitation_sum", [])[:7],
                "max_windspeed": daily.get("windspeed_10m_max", [])[:7],
            },
            "provider": "Open-Meteo"
        }
    except Exception as e:
        return {"error": str(e), "temperature": None, "provider": "None"}


# ─── Flood Risk (Open-Meteo / GloFAS) ────────────────────────────────────────
async def fetch_flood(lat: float, lon: float) -> dict:
    """
    Fetch 7-day river discharge forecast from GloFAS via Open-Meteo Flood API.
    """
    url = "https://flood-api.open-meteo.com/v1/flood"
    params = {
        "latitude": lat,
        "longitude": lon,
        "daily": "river_discharge",
        "forecast_days": 7,
    }
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            res = await client.get(url, params=params)
            res.raise_for_status()
            data = res.json()

        daily = data.get("daily", {})
        discharges = daily.get("river_discharge", [])
        max_discharge = max(discharges) if discharges else None

        return {
            "dates": daily.get("time", [])[:7],
            "river_discharge": discharges[:7],
            "max_discharge": max_discharge,
            "unit": "m³/s",
        }
    except Exception as e:
        return {"error": str(e), "max_discharge": None}


# ─── Air Quality (OpenAQ / Open-Meteo Fallback) ───────────────────────────────
async def fetch_aqi(city: str) -> dict:
    """
    Fetch latest air quality measurements for a city.
    First tries OpenAQ if a valid key is provided, otherwise uses the free Open-Meteo Air Quality API.
    """
    has_valid_key = settings.openaq_api_key and settings.openaq_api_key != "your_openaq_key_here"
    if has_valid_key:
        url = "https://api.openaq.org/v3/locations"
        headers = {"X-API-Key": settings.openaq_api_key}
        params = {"city": city, "limit": 5, "order_by": "lastUpdated"}
        try:
            async with httpx.AsyncClient(timeout=10, headers=headers) as client:
                res = await client.get(url, params=params)
                res.raise_for_status()
                data = res.json()

            results = data.get("results", [])
            if results:
                readings = {}
                for loc in results:
                    for sensor in loc.get("sensors", []):
                        param = sensor.get("parameter", {}).get("name", "").lower()
                        latest = sensor.get("latest", {})
                        value = latest.get("value")
                        if param and value is not None and param not in readings:
                            readings[param] = round(value, 2)

                return {
                    "city": city,
                    "pm25": readings.get("pm25"),
                    "pm10": readings.get("pm10"),
                    "no2": readings.get("no2"),
                    "o3": readings.get("o3"),
                    "co": readings.get("co"),
                    "stations_found": len(results),
                    "provider": "OpenAQ",
                }
        except Exception:
            pass  # Fall back to Open-Meteo on failure

    # Fallback to Open-Meteo Air Quality API (does not require key)
    lat, lon = get_coords(city)
    url = "https://air-quality-api.open-meteo.com/v1/air-quality"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "pm2_5,pm10,nitrogen_dioxide,ozone,carbon_monoxide",
        "timezone": "Asia/Kolkata",
    }
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            res = await client.get(url, params=params)
            res.raise_for_status()
            data = res.json()

        current = data.get("current", {})
        return {
            "city": city,
            "pm25": current.get("pm2_5"),
            "pm10": current.get("pm10"),
            "no2": current.get("nitrogen_dioxide"),
            "o3": current.get("ozone"),
            "co": current.get("carbon_monoxide"),
            "provider": "Open-Meteo",
        }
    except Exception as e:
        return {"error": str(e), "pm25": None, "provider": "None"}


# ─── Convenience: fetch all data in parallel ─────────────────────────────────
async def fetch_all_environmental_data(city: str) -> dict:
    """Concurrently fetch weather, AQI, and flood data for a city."""
    lat, lon = get_coords(city)
    weather, aqi, flood = await asyncio.gather(
        fetch_weather(lat, lon, city=city),
        fetch_aqi(city),
        fetch_flood(lat, lon),
    )

    # If WeatherAPI.com returned AQI data and our separate AQI fetch has no PM2.5,
    # merge the WeatherAPI.com air_quality into the AQI result
    weather_aqi = weather.pop("air_quality", None)
    if weather_aqi and aqi.get("pm25") is None:
        aqi = {
            "city": city,
            "pm25": weather_aqi.get("pm2_5"),
            "pm10": weather_aqi.get("pm10"),
            "no2": weather_aqi.get("no2"),
            "o3": weather_aqi.get("o3"),
            "co": weather_aqi.get("co"),
            "provider": "WeatherAPI.com",
        }
    elif weather_aqi and aqi.get("pm25") is not None:
        # Both have data — prefer WeatherAPI.com for real-time consistency
        aqi = {
            "city": city,
            "pm25": weather_aqi.get("pm2_5"),
            "pm10": weather_aqi.get("pm10"),
            "no2": weather_aqi.get("no2"),
            "o3": weather_aqi.get("o3"),
            "co": weather_aqi.get("co"),
            "provider": "WeatherAPI.com",
        }
    return {
        "city": city,
        "coordinates": {"lat": lat, "lon": lon},
        "weather": weather,
        "aqi": aqi,
        "flood": flood,
    }
