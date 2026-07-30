from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Dict, Any

from backend.app.database import get_db
from backend.app.services.evaluation_service import run_evaluation_suite

router = APIRouter(prefix="/evaluation", tags=["Evaluation"])

@router.post("/run", response_model=Dict[str, Any])
def run_evaluation(db: Session = Depends(get_db)):
    return run_evaluation_suite(db)
