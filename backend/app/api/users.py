"""
User profile and dashboard summary API routes.
"""

from fastapi import APIRouter, Depends
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.models import (
    CropRecommendation,
    DiseasePrediction,
    SoilAnalysisRecord,
    User,
    UserProfile,
)
from app.schemas.schemas import (
    CropRecommendationResponse,
    DashboardSummaryResponse,
    DiseasePredictionResponse,
    SoilAnalysisResponse,
    UserProfileUpdate,
    UserResponse,
)

router = APIRouter(prefix="/users", tags=["Users & Dashboard"])


@router.get("/profile", response_model=UserResponse)
def get_profile(current_user: User = Depends(get_current_user)):
    return UserResponse.model_validate(current_user)


@router.put("/profile", response_model=UserResponse)
def update_profile(
    payload: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.full_name is not None:
        current_user.full_name = payload.full_name.strip()

    profile = current_user.profile
    if profile is None:
        profile = UserProfile(user_id=current_user.id)
        db.add(profile)

    for field in ("phone", "location", "farm_size_acres", "primary_crops", "soil_type", "bio"):
        val = getattr(payload, field)
        if val is not None:
            setattr(profile, field, val)

    db.commit()
    db.refresh(current_user)
    return UserResponse.model_validate(current_user)


@router.get("/dashboard", response_model=DashboardSummaryResponse)
def get_dashboard_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    total_disease = db.query(DiseasePrediction).filter(DiseasePrediction.user_id == current_user.id).count()
    healthy_scans = (
        db.query(DiseasePrediction)
        .filter(DiseasePrediction.user_id == current_user.id, DiseasePrediction.is_healthy.is_(True))
        .count()
    )
    diseased_scans = total_disease - healthy_scans

    total_crop = db.query(CropRecommendation).filter(CropRecommendation.user_id == current_user.id).count()
    total_soil = db.query(SoilAnalysisRecord).filter(SoilAnalysisRecord.user_id == current_user.id).count()

    recent_disease = (
        db.query(DiseasePrediction)
        .filter(DiseasePrediction.user_id == current_user.id)
        .order_by(desc(DiseasePrediction.created_at))
        .limit(5)
        .all()
    )
    recent_crop = (
        db.query(CropRecommendation)
        .filter(CropRecommendation.user_id == current_user.id)
        .order_by(desc(CropRecommendation.created_at))
        .limit(5)
        .all()
    )
    recent_soil = (
        db.query(SoilAnalysisRecord)
        .filter(SoilAnalysisRecord.user_id == current_user.id)
        .order_by(desc(SoilAnalysisRecord.created_at))
        .limit(5)
        .all()
    )

    return DashboardSummaryResponse(
        total_disease_scans=total_disease,
        total_crop_recommendations=total_crop,
        total_soil_analyses=total_soil,
        healthy_scans=healthy_scans,
        diseased_scans=diseased_scans,
        recent_disease_predictions=[DiseasePredictionResponse.model_validate(r) for r in recent_disease],
        recent_crop_recommendations=[CropRecommendationResponse.model_validate(r) for r in recent_crop],
        recent_soil_analyses=[SoilAnalysisResponse.model_validate(r) for r in recent_soil],
    )
