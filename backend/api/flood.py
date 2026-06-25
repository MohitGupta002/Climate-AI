"""Flood API routes."""

from fastapi import APIRouter, Query
from core.data_fetcher import fetch_flood, get_coords
from core.risk_engine import _assess_flood

router = APIRouter()


@router.get("/flood")
async def get_flood(city: str = Query("Delhi", description="City name")):
    """Get 7-day river discharge forecast and flood risk level for a city."""
    lat, lon = get_coords(city)
    data = await fetch_flood(lat, lon)
    risk_level, risk_message = _assess_flood(data)
    return {
        "city": city,
        "coordinates": {"lat": lat, "lon": lon},
        "risk_level": risk_level.value,
        "risk_message": risk_message,
        **data,
    }
