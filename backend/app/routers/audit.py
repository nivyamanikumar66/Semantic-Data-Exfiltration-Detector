from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from backend.app import schemas, crud
from backend.app.database import get_db

router = APIRouter(prefix="/audit", tags=["Audit"])

@router.get("/logs", response_model=List[schemas.AuditLogResponse])
def read_audit_logs(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_audit_logs(db, skip=skip, limit=limit)
