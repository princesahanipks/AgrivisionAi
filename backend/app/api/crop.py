"""
Crop Recommendation API routes.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.ml.crop_predictor import crop_predictor
from app.models.models import CropRecommendation, User
from app.schemas.schemas import CropRecommendationRequest, CropRecommendationResponse

router = APIRouter(prefix="/crop", tags=["Crop Recommendation"])


@router.post("/recommend", response_model=CropRecommendationResponse, status_code=status.HTTP_201_CREATED)
def recommend_crop(
    payload: CropRecommendationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        result = crop_predictor.predict(
            nitrogen=payload.nitrogen,
            phosphorus=payload.phosphorus,
            potassium=payload.potassium,
            temperature=payload.temperature,
            humidity=payload.humidity,
            ph=payload.ph,
            rainfall=payload.rainfall,
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc))

    record = CropRecommendation(
        user_id=current_user.id,
        nitrogen=payload.nitrogen,
        phosphorus=payload.phosphorus,
        potassium=payload.potassium,
        temperature=payload.temperature,
        humidity=payload.humidity,
        ph=payload.ph,
        rainfall=payload.rainfall,
        recommended_crop=result["recommended_crop"],
        confidence=result["confidence"],
        top_crops=result["top_crops"],
        suitable_conditions=result["suitable_conditions"],
        cultivation_guidance=result["cultivation_guidance"],
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return CropRecommendationResponse.model_validate(record)


@router.get("/history", response_model=list[CropRecommendationResponse])
def get_crop_history(
    search: str | None = Query(None),
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(CropRecommendation).filter(CropRecommendation.user_id == current_user.id)
    if search:
        query = query.filter(CropRecommendation.recommended_crop.ilike(f"%{search.strip()}%"))
    records = query.order_by(desc(CropRecommendation.created_at)).limit(limit).all()
    return [CropRecommendationResponse.model_validate(r) for r in records]


@router.delete("/history/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_crop_history(
    record_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = (
        db.query(CropRecommendation)
        .filter(CropRecommendation.id == record_id, CropRecommendation.user_id == current_user.id)
        .first()
    )
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Crop recommendation record not found.")
    db.delete(record)
    db.commit()
