"""
Risk Engine: aggregates weather, AQI, and flood data into
a structured risk report with severity levels (LOW / MODERATE / HIGH / CRITICAL).
Based on NDMA heatwave guidelines, WHO AQI standards, and GloFAS thresholds.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class RiskLevel(str, Enum):
    LOW = "LOW"
    MODERATE = "MODERATE"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


# ─── Risk color coding ────────────────────────────────────────────────────────
RISK_COLORS = {
    RiskLevel.LOW: "#22c55e",
    RiskLevel.MODERATE: "#f59e0b",
    RiskLevel.HIGH: "#ef4444",
    RiskLevel.CRITICAL: "#7c3aed",
}

RISK_ICONS = {
    RiskLevel.LOW: "✅",
    RiskLevel.MODERATE: "⚠️",
    RiskLevel.HIGH: "🔴",
    RiskLevel.CRITICAL: "🆘",
}


@dataclass
class RiskReport:
    heat: RiskLevel
    air: RiskLevel
    flood: RiskLevel
    overall: RiskLevel
    heat_message: str
    air_message: str
    flood_message: str
    overall_message: str
    temperature: Optional[float]
    pm25: Optional[float]
    max_discharge: Optional[float]

    def to_dict(self) -> dict:
        return {
            "heat": {
                "level": self.heat.value,
                "message": self.heat_message,
                "color": RISK_COLORS[self.heat],
                "icon": RISK_ICONS[self.heat],
            },
            "air": {
                "level": self.air.value,
                "message": self.air_message,
                "color": RISK_COLORS[self.air],
                "icon": RISK_ICONS[self.air],
            },
            "flood": {
                "level": self.flood.value,
                "message": self.flood_message,
                "color": RISK_COLORS[self.flood],
                "icon": RISK_ICONS[self.flood],
            },
            "overall": {
                "level": self.overall.value,
                "message": self.overall_message,
                "color": RISK_COLORS[self.overall],
                "icon": RISK_ICONS[self.overall],
            },
            "metrics": {
                "temperature_c": self.temperature,
                "pm25_ugm3": self.pm25,
                "river_discharge_m3s": self.max_discharge,
            },
        }


# ─── Individual risk assessors ────────────────────────────────────────────────

def _assess_heat(weather: dict) -> tuple[RiskLevel, str]:
    """
    NDMA Heatwave criteria (India):
    - Normal: < 37°C
    - Watch: 37–39°C
    - Alert: 40–44°C (heatwave threshold for plains)
    - Critical: ≥ 45°C (severe heatwave)
    """
    temp = weather.get("temperature")
    if temp is None:
        return RiskLevel.LOW, "Temperature data unavailable."

    if temp >= 45:
        return RiskLevel.CRITICAL, (
            f"🆘 SEVERE HEATWAVE: {temp}°C. Stay indoors, avoid all outdoor activity. "
            "Drink water every hour. Follow NDMA emergency guidelines."
        )
    elif temp >= 40:
        return RiskLevel.HIGH, (
            f"🔴 HEATWAVE ALERT: {temp}°C. Limit outdoor exposure to early morning only. "
            "Stay hydrated, wear light clothing. Check on vulnerable people."
        )
    elif temp >= 37:
        return RiskLevel.MODERATE, (
            f"⚠️ HEAT WATCH: {temp}°C. Avoid peak-hour outdoor activity (11AM–4PM). "
            "Carry water, seek shade regularly."
        )
    else:
        return RiskLevel.LOW, (
            f"✅ Normal temperature: {temp}°C. No heat risk at the moment."
        )


def _assess_air(aqi_data: dict) -> tuple[RiskLevel, str]:
    """
    WHO / CPCB AQI thresholds for PM2.5 (µg/m³):
    - Good: 0–30
    - Moderate: 31–60
    - Poor: 61–90
    - Very Poor: 91–120
    - Severe: > 120
    """
    pm25 = aqi_data.get("pm25")
    if pm25 is None:
        return RiskLevel.LOW, "Air quality data unavailable for this city."

    if pm25 > 150:
        return RiskLevel.CRITICAL, (
            f"🆘 SEVERE AIR QUALITY: PM2.5={pm25}µg/m³. Avoid all outdoor exposure. "
            "Use N95 mask. People with respiratory conditions should seek medical advice."
        )
    elif pm25 > 90:
        return RiskLevel.HIGH, (
            f"🔴 VERY POOR AIR: PM2.5={pm25}µg/m³. Minimize outdoor activity. "
            "Use masks. Sensitive groups (children, elderly, asthma) stay indoors."
        )
    elif pm25 > 60:
        return RiskLevel.MODERATE, (
            f"⚠️ POOR AIR QUALITY: PM2.5={pm25}µg/m³. Reduce prolonged outdoor exertion. "
            "Use mask during outdoor activities."
        )
    else:
        return RiskLevel.LOW, (
            f"✅ Acceptable air quality: PM2.5={pm25}µg/m³. Normal outdoor activity is fine."
        )


def _assess_flood(flood_data: dict) -> tuple[RiskLevel, str]:
    """
    GloFAS river discharge thresholds (approximate):
    - Normal: < 500 m³/s
    - Elevated: 500–1500 m³/s
    - High: 1500–3000 m³/s
    - Critical: > 3000 m³/s
    These are regional approximations; actual thresholds vary by river.
    """
    discharge = flood_data.get("max_discharge")
    if discharge is None:
        return RiskLevel.LOW, "Flood data unavailable for this location."

    if discharge > 3000:
        return RiskLevel.CRITICAL, (
            f"🆘 CRITICAL FLOOD RISK: River discharge={discharge:.0f} m³/s. "
            "Follow evacuation orders. Move to higher ground immediately."
        )
    elif discharge > 1500:
        return RiskLevel.HIGH, (
            f"🔴 HIGH FLOOD RISK: River discharge={discharge:.0f} m³/s. "
            "Avoid river banks and low-lying areas. Monitor NDMA alerts."
        )
    elif discharge > 500:
        return RiskLevel.MODERATE, (
            f"⚠️ ELEVATED FLOOD RISK: River discharge={discharge:.0f} m³/s. "
            "Stay away from flood-prone zones. Keep emergency kit ready."
        )
    else:
        return RiskLevel.LOW, (
            f"✅ Normal river levels: {discharge:.0f} m³/s. No immediate flood risk."
        )


def _overall_risk(*risks: RiskLevel) -> RiskLevel:
    """Return the highest risk level among inputs."""
    order = [RiskLevel.LOW, RiskLevel.MODERATE, RiskLevel.HIGH, RiskLevel.CRITICAL]
    return max(risks, key=lambda r: order.index(r))


# ─── Main public function ─────────────────────────────────────────────────────

def compute_risk_score(weather: dict, aqi_data: dict, flood_data: dict) -> RiskReport:
    """
    Compute a structured risk report from raw API data.
    Returns a RiskReport dataclass with per-hazard and overall assessment.
    """
    heat_level, heat_msg = _assess_heat(weather)
    air_level, air_msg = _assess_air(aqi_data)
    flood_level, flood_msg = _assess_flood(flood_data)
    overall = _overall_risk(heat_level, air_level, flood_level)

    overall_msg_map = {
        RiskLevel.LOW: "All environmental conditions are within safe limits. Normal activities can proceed.",
        RiskLevel.MODERATE: "Some environmental risks detected. Exercise caution and stay informed.",
        RiskLevel.HIGH: "Significant environmental hazard(s) present. Limit outdoor exposure and follow advisories.",
        RiskLevel.CRITICAL: "CRITICAL conditions detected. Follow emergency protocols immediately.",
    }

    return RiskReport(
        heat=heat_level,
        air=air_level,
        flood=flood_level,
        overall=overall,
        heat_message=heat_msg,
        air_message=air_msg,
        flood_message=flood_msg,
        overall_message=overall_msg_map[overall],
        temperature=weather.get("temperature"),
        pm25=aqi_data.get("pm25"),
        max_discharge=flood_data.get("max_discharge"),
    )
