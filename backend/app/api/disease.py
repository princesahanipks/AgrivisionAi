"""
Plant Disease Detection API routes.
"""

from pathlib import Path
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from PIL import Image, UnidentifiedImageError
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.database.session import get_db
from app.ml.disease_predictor import disease_predictor
from app.models.models import DiseasePrediction, User
from app.schemas.schemas import DiseasePredictionResponse

router = APIRouter(prefix="/disease", tags=["Plant Disease Detection"])

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


@router.post("/predict", response_model=DiseasePredictionResponse, status_code=status.HTTP_201_CREATED)
async def predict_plant_disease(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    orig_name = file.filename or "leaf_image.jpg"
    ext = Path(orig_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type '{ext}'. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
        )

    content = await file.read()
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if len(content) == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty.")
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Image exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE_MB} MB.",
        )

    upload_dir = Path(settings.UPLOAD_DIR) / str(current_user.id)
    upload_dir.mkdir(parents=True, exist_ok=True)
    saved_name = f"{uuid.uuid4().hex}{ext}"
    saved_path = upload_dir / saved_name
    saved_path.write_bytes(content)

    # Verify it is a valid image before running inference
    try:
        with Image.open(saved_path) as img:
            img.verify()
    except (UnidentifiedImageError, Exception):
        saved_path.unlink(missing_ok=True)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or corrupted image file.")

    try:
        result = disease_predictor.predict(saved_path)
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc))

    record = DiseasePrediction(
        user_id=current_user.id,
        image_filename=orig_name,
        image_path=str(saved_path),
        plant_name=result["plant_name"],
        disease_name=result["disease_name"],
        raw_label=result["raw_label"],
        confidence=result["confidence"],
        is_healthy=result["is_healthy"],
        is_uncertain=result["is_uncertain"],
        symptoms=result["symptoms"],
        management_practices=result["management_practices"],
        prevention_tips=result["prevention_tips"],
        top_predictions=result["top_predictions"],
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    resp = DiseasePredictionResponse.model_validate(record)
    resp.uncertainty_reason = result.get("uncertainty_reason")
    return resp


@router.get("/history", response_model=list[DiseasePredictionResponse])
def get_disease_history(
    search: str | None = Query(None),
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(DiseasePrediction).filter(DiseasePrediction.user_id == current_user.id)
    if search:
        pattern = f"%{search.strip()}%"
        query = query.filter(
            (DiseasePrediction.plant_name.ilike(pattern))
            | (DiseasePrediction.disease_name.ilike(pattern))
            | (DiseasePrediction.image_filename.ilike(pattern))
        )
    records = query.order_by(desc(DiseasePrediction.created_at)).limit(limit).all()
    return [DiseasePredictionResponse.model_validate(r) for r in records]


@router.delete("/history/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_disease_history(
    record_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = (
        db.query(DiseasePrediction)
        .filter(DiseasePrediction.id == record_id, DiseasePrediction.user_id == current_user.id)
        .first()
    )
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Disease prediction record not found.")
    db.delete(record)
    db.commit()
