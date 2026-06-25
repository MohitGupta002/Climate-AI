"""Weather API routes and environmental data aggregation."""

from fastapi import APIRouter, Query
from core.data_fetcher import fetch_weather, fetch_all_environmental_data, get_coords
from core.risk_engine import compute_risk_score

router = APIRouter()


@router.get("/weather")
async def get_weather(city: str = Query("Delhi", description="City name (India)")):
    """Get current weather and 7-day forecast for a city."""
    lat, lon = get_coords(city)
    data = await fetch_weather(lat, lon, city=city)
    return {"city": city, "coordinates": {"lat": lat, "lon": lon}, **data}


@router.get("/environmental-data")
async def get_environmental_data(city: str = Query("Delhi", description="City name (India)")):
    """Get weather, air quality, flood, and risk analysis for a city."""
    env_data = await fetch_all_environmental_data(city)
    risk_report = compute_risk_score(env_data["weather"], env_data["aqi"], env_data["flood"])
    return {
        "city": city,
        "coordinates": env_data["coordinates"],
        "weather": env_data["weather"],
        "aqi": env_data["aqi"],
        "flood": env_data["flood"],
        "risk": risk_report.to_dict(),
    }
