"""AQI API routes."""

from fastapi import APIRouter, Query
from core.data_fetcher import fetch_aqi

router = APIRouter()


@router.get("/aqi")
async def get_aqi(city: str = Query("Delhi", description="City name")):
    """Get current air quality index data for a city."""
    data = await fetch_aqi(city)
    return {"city": city, **data}
