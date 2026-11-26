"""
Soil Health Analysis API routes (transparent agronomic rule-based evaluation).
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.models import SoilAnalysisRecord, User
from app.schemas.schemas import SoilAnalysisRequest, SoilAnalysisResponse
from app.services.knowledge_base import analyze_soil_rule_based

router = APIRouter(prefix="/soil", tags=["Soil Health Analysis"])


@router.post("/analyze", response_model=SoilAnalysisResponse, status_code=status.HTTP_201_CREATED)
def analyze_soil(
    payload: SoilAnalysisRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = analyze_soil_rule_based(
        nitrogen=payload.nitrogen,
        phosphorus=payload.phosphorus,
        potassium=payload.potassium,
        ph=payload.ph,
        moisture=payload.moisture,
        soil_type=payload.soil_type,
    )

    record = SoilAnalysisRecord(
        user_id=current_user.id,
        nitrogen=payload.nitrogen,
        phosphorus=payload.phosphorus,
        potassium=payload.potassium,
        ph=payload.ph,
        moisture=payload.moisture,
        soil_type=payload.soil_type,
        fertility_status=result["fertility_status"],
        fertility_score=result["fertility_score"],
        ph_interpretation=result["ph_interpretation"],
        nutrient_status=result["nutrient_status"],
        deficiencies=result["deficiencies"],
        suitable_crops=result["suitable_crops"],
        recommendations=result["recommendations"],
        analysis_method=result["analysis_method"],
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return SoilAnalysisResponse.model_validate(record)


@router.get("/history", response_model=list[SoilAnalysisResponse])
def get_soil_history(
    search: str | None = Query(None),
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(SoilAnalysisRecord).filter(SoilAnalysisRecord.user_id == current_user.id)
    if search:
        pattern = f"%{search.strip()}%"
        query = query.filter(
            (SoilAnalysisRecord.fertility_status.ilike(pattern))
            | (SoilAnalysisRecord.soil_type.ilike(pattern))
        )
    records = query.order_by(desc(SoilAnalysisRecord.created_at)).limit(limit).all()
    return [SoilAnalysisResponse.model_validate(r) for r in records]


@router.delete("/history/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_soil_history(
    record_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = (
        db.query(SoilAnalysisRecord)
        .filter(SoilAnalysisRecord.id == record_id, SoilAnalysisRecord.user_id == current_user.id)
        .first()
    )
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Soil analysis record not found.")
    db.delete(record)
    db.commit()
