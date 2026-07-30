from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict

from backend.app import schemas, crud
from backend.app.database import get_db
from backend.app.config import settings

router = APIRouter(prefix="/settings", tags=["Settings"])

@router.get("/", response_model=Dict[str, str])
def get_all_settings(db: Session = Depends(get_db)):
    # Retrieve or initialize all settings with defaults
    return {
        "enforcement_mode": crud.get_setting(db, "enforcement_mode", settings.DEFAULT_ENFORCEMENT_MODE),
        "threshold_low": crud.get_setting(db, "threshold_low", str(settings.DEFAULT_THRESHOLD_LOW)),
        "threshold_medium": crud.get_setting(db, "threshold_medium", str(settings.DEFAULT_THRESHOLD_MEDIUM)),
        "threshold_high": crud.get_setting(db, "threshold_high", str(settings.DEFAULT_THRESHOLD_HIGH)),
        "threshold_critical": crud.get_setting(db, "threshold_critical", str(settings.DEFAULT_THRESHOLD_CRITICAL)),
        "weight_semantic": crud.get_setting(db, "weight_semantic", str(settings.DEFAULT_WEIGHT_SEMANTIC)),
        "weight_factual": crud.get_setting(db, "weight_factual", str(settings.DEFAULT_WEIGHT_FACTUAL)),
        "openai_configured": "true" if settings.OPENAI_API_KEY else "false"
    }

@router.put("/{key}", response_model=schemas.SystemSettingResponse)
def update_system_setting(key: str, payload: schemas.SystemSettingUpdate, db: Session = Depends(get_db)):
    valid_keys = [
        "enforcement_mode", "threshold_low", "threshold_medium",
        "threshold_high", "threshold_critical", "weight_semantic", "weight_factual"
    ]
    if key not in valid_keys:
        raise HTTPException(status_code=400, detail="Invalid settings key")
        
    # Validate thresholds are floats between 0 and 1
    if key.startswith("threshold") or key.startswith("weight"):
        try:
            val = float(payload.value)
            if val < 0.0 or val > 1.0:
                raise ValueError()
        except ValueError:
            raise HTTPException(status_code=400, detail="Thresholds and weights must be numeric between 0.0 and 1.0")

    # If updating weights, ensure they sum to 1.0 approximately or let them save and log a warning
    # We can validate it on the frontend or just accept the single value update.
    
    updated = crud.set_setting(db, key, payload.value)
    
    # Audit log
    crud.create_audit_log(
        db,
        event_type="SETTING_UPDATED",
        related_id=key,
        description=f"Setting '{key}' updated to '{payload.value}'."
    )
    
    return schemas.SystemSettingResponse(key=updated.key, value=updated.value)
