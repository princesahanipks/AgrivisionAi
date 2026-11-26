"""
Reports API routes: fetch single report details or export as PDF.
Supports composite IDs like 'disease-1', 'crop-2', 'soil-3' or numeric ID with ?type=disease|crop|soil.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.models import CropRecommendation, DiseasePrediction, SoilAnalysisRecord, User
from app.schemas.schemas import (
    CropRecommendationResponse,
    DiseasePredictionResponse,
    SoilAnalysisResponse,
)
from app.services.pdf_service import generate_report_pdf

router = APIRouter(prefix="/reports", tags=["Reports"])


def _resolve_report(report_id: str, report_type: str | None, user_id: int, db: Session):
    parsed_type = report_type
    if "-" in report_id:
        parts = report_id.split("-", 1)
        parsed_type = parts[0].lower()
        raw_id = parts[1]
    else:
        raw_id = report_id

    try:
        numeric_id = int(raw_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid report_id format.")

    rtype = (parsed_type or "disease").lower()
    if rtype == "disease":
        rec = (
            db.query(DiseasePrediction)
            .filter(DiseasePrediction.id == numeric_id, DiseasePrediction.user_id == user_id)
            .first()
        )
        if not rec:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")
        return "disease", DiseasePredictionResponse.model_validate(rec).model_dump()
    if rtype == "crop":
        rec = (
            db.query(CropRecommendation)
            .filter(CropRecommendation.id == numeric_id, CropRecommendation.user_id == user_id)
            .first()
        )
        if not rec:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")
        return "crop", CropRecommendationResponse.model_validate(rec).model_dump()
    if rtype == "soil":
        rec = (
            db.query(SoilAnalysisRecord)
            .filter(SoilAnalysisRecord.id == numeric_id, SoilAnalysisRecord.user_id == user_id)
            .first()
        )
        if not rec:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")
        return "soil", SoilAnalysisResponse.model_validate(rec).model_dump()

    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="type must be 'disease', 'crop', or 'soil'.")


@router.get("/{report_id}")
def get_report_detail(
    report_id: str,
    type: str | None = Query(None, description="Report type: disease, crop, or soil"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rtype, data = _resolve_report(report_id, type, current_user.id, db)
    return {"report_type": rtype, "data": data}


@router.get("/{report_id}/pdf")
def export_report_pdf(
    report_id: str,
    type: str | None = Query(None, description="Report type: disease, crop, or soil"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rtype, data = _resolve_report(report_id, type, current_user.id, db)
    pdf_bytes = generate_report_pdf(rtype, data, current_user.full_name)
    filename = f"agrivision_{rtype}_report_{report_id}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
