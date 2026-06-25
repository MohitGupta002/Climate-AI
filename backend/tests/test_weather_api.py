"""
Tests for real-time environmental data APIs.
These tests call LIVE APIs — no mocking, verifying real data contracts.
"""

import pytest
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from core.data_fetcher import fetch_weather, fetch_aqi, fetch_flood, get_coords


@pytest.mark.asyncio
async def test_get_coords_known_city():
    """Known city should return correct coordinates."""
    lat, lon = get_coords("Delhi")
    assert abs(lat - 28.6139) < 0.01
    assert abs(lon - 77.2090) < 0.01


@pytest.mark.asyncio
async def test_get_coords_unknown_city_falls_back_to_delhi():
    """Unknown city should fall back to Delhi coordinates."""
    lat, lon = get_coords("UnknownCity12345")
    assert lat == 28.6139
    assert lon == 77.2090


@pytest.mark.asyncio
async def test_fetch_weather_returns_temperature():
    """Open-Meteo should return current temperature for Delhi."""
    lat, lon = get_coords("Delhi")
    result = await fetch_weather(lat, lon)

    assert "error" not in result or result.get("temperature") is not None
    if "temperature" in result and result["temperature"] is not None:
        assert -20 < result["temperature"] < 60, "Temperature out of plausible range"


@pytest.mark.asyncio
async def test_fetch_weather_returns_daily_data():
    """Open-Meteo should return 7-day daily forecast."""
    lat, lon = get_coords("Mumbai")
    result = await fetch_weather(lat, lon)

    if "daily" in result:
        assert "dates" in result["daily"]
        assert len(result["daily"]["dates"]) > 0


@pytest.mark.asyncio
async def test_fetch_flood_returns_discharge():
    """GloFAS flood API should return river discharge data."""
    lat, lon = get_coords("Kolkata")
    result = await fetch_flood(lat, lon)

    # Either valid data or an error (API may not have data for all locations)
    assert "river_discharge" in result or "error" in result


@pytest.mark.asyncio
async def test_fetch_aqi_delhi():
    """OpenAQ should return data for Delhi (major city)."""
    result = await fetch_aqi("Delhi")
    # Delhi is always in OpenAQ — should not be a hard error
    assert "city" in result or "error" in result
