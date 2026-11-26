"""
Weather information API routes using OpenWeatherMap.
"""

from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.deps import get_current_user
from app.models.models import User
from app.schemas.schemas import WeatherResponse
from app.services.weather_service import WeatherServiceError, fetch_current_weather

router = APIRouter(prefix="/weather", tags=["Weather"])


@router.get("/current", response_model=WeatherResponse)
async def get_current_weather(
    location: str = Query(..., min_length=2, max_length=120, description="City name, e.g. 'Pune,IN' or 'London'"),
    current_user: User = Depends(get_current_user),
):
    try:
        data = await fetch_current_weather(location)
        return WeatherResponse(**data)
    except WeatherServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message)
