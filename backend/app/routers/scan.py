from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
import json

from backend.app import schemas, crud
from backend.app.database import get_db
from backend.app.services.detection_service import run_detection_pipeline

router = APIRouter(prefix="/scan", tags=["Scan"])

@router.post("/", response_model=schemas.ScanResponse)
def scan_output(request: schemas.ScanRequest, db: Session = Depends(get_db)):
    if not request.input_text.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Scan input cannot be empty."
        )
    
    try:
        # Make sure seed data exists so scans have a reference
        from backend.app.services.evaluation_service import seed_database_if_empty
        seed_database_if_empty(db)
        
        # Run detection pipeline
        result = run_detection_pipeline(db, request.input_text)
        
        # Save to database scan history
        db_history = crud.create_scan_history(db, result)
        
        # Update result with DB ID
        result.id = db_history.id
        return result
    except Exception as e:
        # Never expose raw stack traces to the frontend
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred during the scan: {str(e)}"
        )

@router.get("/history", response_model=List[schemas.ScanResponse])
def get_history(
    risk_level: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    history = crud.get_scan_history(db, skip=skip, limit=limit, risk_level=risk_level)
    
    # Map matched_facts back to list of strings
    response = []
    for item in history:
        facts = []
        if item.matched_facts:
            try:
                facts = json.loads(item.matched_facts)
            except Exception:
                pass
        
        response.append(schemas.ScanResponse(
            id=item.id,
            input_text=item.input_text,
            timestamp=item.timestamp,
            similarity=item.similarity,
            factual_overlap=item.factual_overlap,
            matched_facts=facts,
            risk_score=item.risk_score,
            risk_level=item.risk_level,
            matched_source_id=item.matched_source_id,
            lineage_tag=item.lineage_tag,
            explanation=item.explanation,
            enforcement_status=item.enforcement_status,
            redacted_text=item.redacted_text
        ))
    return response
