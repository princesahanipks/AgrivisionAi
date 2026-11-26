"""
OpenWeatherMap API integration service with agricultural weather guidance.
"""

from datetime import datetime, timezone
import httpx

from app.core.config import get_settings


class WeatherServiceError(Exception):
    def __init__(self, message: str, status_code: int = 502):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def generate_farming_guidance(
    temp_c: float, humidity: int, wind_ms: float, condition: str, rain_mm: float | None
) -> list[str]:
    guidance: list[str] = []
    cond_lower = condition.lower()

    if rain_mm and rain_mm > 0 or "rain" in cond_lower or "drizzle" in cond_lower:
        guidance.append("Rainfall detected — postpone foliar pesticide/fertilizer spraying to prevent wash-off.")
        guidance.append("Ensure field drainage channels are clear to avoid waterlogging.")
    else:
        if wind_ms > 5.5:
            guidance.append("High wind speed (>5.5 m/s) — avoid aerial or boom spraying due to drift risk.")
        else:
            guidance.append("Low wind and dry conditions — suitable window for targeted spraying if needed.")

    if temp_c >= 35:
        guidance.append("High heat stress risk (≥35°C) — irrigate during early morning or late evening to minimize evaporation.")
    elif temp_c <= 5:
        guidance.append("Cold/frost risk (≤5°C) — protect sensitive seedlings with mulching or row covers.")

    if humidity >= 85:
        guidance.append("High humidity (≥85%) increases fungal disease pressure (e.g., blight, mildew) — monitor foliage closely.")
    elif humidity <= 30:
        guidance.append("Low humidity (≤30%) accelerates soil moisture loss — check drip/root-zone moisture levels.")

    if not guidance:
        guidance.append("Moderate weather conditions — favorable for routine field operations and crop monitoring.")

    return guidance


async def fetch_current_weather(location: str) -> dict:
    settings = get_settings()
    api_key = (settings.OPENWEATHER_API_KEY or "").strip()

    if not api_key or api_key == "your_openweathermap_api_key_here":
        raise WeatherServiceError(
            "OpenWeatherMap API key is not configured. Set OPENWEATHER_API_KEY in your .env file to fetch live weather.",
            status_code=503,
        )

    url = f"{settings.OPENWEATHER_BASE_URL}/weather"
    params = {"q": location.strip(), "appid": api_key, "units": "metric"}

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(url, params=params)
    except httpx.RequestError as exc:
        raise WeatherServiceError(f"Could not reach OpenWeatherMap API: {exc}", status_code=502)

    if resp.status_code == 401:
        raise WeatherServiceError("Invalid OpenWeatherMap API key.", status_code=502)
    if resp.status_code == 404:
        raise WeatherServiceError(f"Location '{location}' not found.", status_code=404)
    if resp.status_code != 200:
        raise WeatherServiceError(f"OpenWeatherMap error ({resp.status_code}).", status_code=502)

    data = resp.json()
    main = data.get("main", {})
    wind = data.get("wind", {})
    weather_list = data.get("weather", [{}])
    weather0 = weather_list[0] if weather_list else {}
    rain = data.get("rain", {})
    clouds = data.get("clouds", {})
    sys_info = data.get("sys", {})

    temp_c = float(main.get("temp", 0.0))
    feels_like_c = float(main.get("feels_like", temp_c))
    humidity = int(main.get("humidity", 0))
    wind_speed_ms = float(wind.get("speed", 0.0))
    condition = str(weather0.get("main", "Unknown"))
    description = str(weather0.get("description", "N/A")).title()
    rain_1h_mm = float(rain["1h"]) if "1h" in rain else None
    clouds_pct = int(clouds["all"]) if "all" in clouds else None
    icon = weather0.get("icon")

    return {
        "location": data.get("name", location),
        "country": sys_info.get("country"),
        "temperature_c": round(temp_c, 1),
        "feels_like_c": round(feels_like_c, 1),
        "humidity": humidity,
        "wind_speed_ms": round(wind_speed_ms, 1),
        "condition": condition,
        "description": description,
        "rain_1h_mm": rain_1h_mm,
        "clouds_pct": clouds_pct,
        "icon": icon,
        "farming_guidance": generate_farming_guidance(temp_c, humidity, wind_speed_ms, condition, rain_1h_mm),
        "source": "OpenWeatherMap",
        "fetched_at": datetime.now(timezone.utc),
    }
