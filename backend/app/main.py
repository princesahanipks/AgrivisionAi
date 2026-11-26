"""
AgriVision AI FastAPI Application Entrypoint.
"""

from contextlib import asynccontextmanager
import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth, crop, disease, reports, soil, users, weather
from app.core.config import get_settings
from app.core.logging_config import setup_logging
from app.database.session import Base, engine
from app.ml.crop_predictor import crop_predictor
from app.ml.disease_predictor import disease_predictor

settings = get_settings()
logger = setup_logging(debug=settings.DEBUG)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting %s v%s (%s)", settings.APP_NAME, settings.APP_VERSION, settings.APP_ENV)
    Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)
    disease_predictor.load()
    crop_predictor.load()
    yield
    logger.info("Shutting down %s", settings.APP_NAME)


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Intelligent Agriculture Assistance Platform — Plant Disease Detection, Crop Recommendation, Soil Health Analysis & Weather Guidance.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(users.router, prefix="/api")
app.include_router(disease.router, prefix="/api")
app.include_router(crop.router, prefix="/api")
app.include_router(soil.router, prefix="/api")
app.include_router(weather.router, prefix="/api")
app.include_router(reports.router, prefix="/api")


@app.get("/api/health", tags=["Health"])
def health_check():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "models_loaded": {
            "plant_disease_mobilenetv2": disease_predictor.loaded,
            "crop_recommendation_rf": crop_predictor.loaded,
        },
        "weather_configured": bool(
            settings.OPENWEATHER_API_KEY and settings.OPENWEATHER_API_KEY != "your_openweathermap_api_key_here"
        ),
    }
