"""
Tests for the risk scoring engine.
All tests are pure unit tests — no API calls.
"""

import sys
import os
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from core.risk_engine import compute_risk_score, RiskLevel


def test_high_temperature_gives_high_heat_risk():
    """Temperature ≥40°C should trigger HIGH heat risk (NDMA threshold)."""
    risk = compute_risk_score({"temperature": 42.0}, {}, {})
    assert risk.heat == RiskLevel.HIGH


def test_critical_temperature_gives_critical_heat_risk():
    """Temperature ≥45°C should trigger CRITICAL (severe heatwave)."""
    risk = compute_risk_score({"temperature": 46.0}, {}, {})
    assert risk.heat == RiskLevel.CRITICAL


def test_normal_temperature_gives_low_heat_risk():
    """Temperature < 37°C should be LOW risk."""
    risk = compute_risk_score({"temperature": 30.0}, {}, {})
    assert risk.heat == RiskLevel.LOW


def test_moderate_temperature_gives_moderate_heat_risk():
    """Temperature 37–40°C should be MODERATE (heat watch)."""
    risk = compute_risk_score({"temperature": 38.5}, {}, {})
    assert risk.heat == RiskLevel.MODERATE


def test_high_pm25_gives_high_air_risk():
    """PM2.5 > 90 µg/m³ should give HIGH air risk (WHO standard)."""
    risk = compute_risk_score({}, {"pm25": 95.0}, {})
    assert risk.air == RiskLevel.HIGH


def test_severe_pm25_gives_critical_air_risk():
    """PM2.5 > 150 µg/m³ should give CRITICAL air risk."""
    risk = compute_risk_score({}, {"pm25": 200.0}, {})
    assert risk.air == RiskLevel.CRITICAL


def test_good_pm25_gives_low_air_risk():
    """PM2.5 < 60 µg/m³ should give LOW air risk."""
    risk = compute_risk_score({}, {"pm25": 25.0}, {})
    assert risk.air == RiskLevel.LOW


def test_high_flood_discharge_gives_high_flood_risk():
    """River discharge > 1500 m³/s should give HIGH flood risk."""
    risk = compute_risk_score({}, {}, {"max_discharge": 2000.0})
    assert risk.flood == RiskLevel.HIGH


def test_overall_risk_is_max_of_components():
    """Overall risk should be the highest individual risk level."""
    risk = compute_risk_score(
        {"temperature": 46.0},  # CRITICAL heat
        {"pm25": 25.0},         # LOW air
        {"max_discharge": 100}, # LOW flood
    )
    assert risk.overall == RiskLevel.CRITICAL


def test_missing_data_gives_low_risk_gracefully():
    """Missing data fields should not raise exceptions, default to LOW."""
    risk = compute_risk_score({}, {}, {})
    assert risk.heat == RiskLevel.LOW
    assert risk.air == RiskLevel.LOW
    assert risk.flood == RiskLevel.LOW


def test_risk_report_to_dict():
    """RiskReport.to_dict() should return properly structured dict."""
    risk = compute_risk_score({"temperature": 42.0}, {"pm25": 95.0}, {})
    d = risk.to_dict()

    assert "heat" in d
    assert "air" in d
    assert "flood" in d
    assert "overall" in d
    assert "level" in d["heat"]
    assert "message" in d["heat"]
    assert "color" in d["heat"]
