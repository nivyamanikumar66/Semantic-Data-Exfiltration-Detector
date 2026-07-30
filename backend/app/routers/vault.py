from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import json

from backend.app import schemas, crud, models
from backend.app.database import get_db
from backend.app.services.embedding_service import embedding_service

router = APIRouter(prefix="/vault", tags=["Vault"])

@router.get("/", response_model=List[schemas.ProtectedRecordResponse])
def read_vault(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_protected_records(db, skip=skip, limit=limit)

@router.get("/{record_id}", response_model=schemas.ProtectedRecordResponse)
def read_record(record_id: int, db: Session = Depends(get_db)):
    db_record = crud.get_protected_record(db, record_id)
    if not db_record:
        raise HTTPException(status_code=404, detail="Record not found")
    return db_record

@router.post("/", response_model=schemas.ProtectedRecordResponse, status_code=status.HTTP_201_CREATED)
def create_record(record: schemas.ProtectedRecordCreate, db: Session = Depends(get_db)):
    # Check if lineage tag already exists
    existing = crud.get_protected_record_by_lineage(db, record.lineage_tag)
    if existing:
        raise HTTPException(status_code=400, detail="Lineage tag already exists")
    
    # Generate and cache embedding
    try:
        emb = embedding_service.get_embedding(record.full_text)
        emb_json = json.dumps(emb)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate embedding: {str(e)}")

    return crud.create_protected_record(db, record, emb_json)

@router.put("/{record_id}", response_model=schemas.ProtectedRecordResponse)
def update_record(record_id: int, record: schemas.ProtectedRecordCreate, db: Session = Depends(get_db)):
    db_record = crud.get_protected_record(db, record_id)
    if not db_record:
        raise HTTPException(status_code=404, detail="Record not found")
        
    # Generate and cache embedding
    try:
        emb = embedding_service.get_embedding(record.full_text)
        emb_json = json.dumps(emb)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate embedding: {str(e)}")

    return crud.update_protected_record(db, record_id, record, emb_json)

@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_record(record_id: int, db: Session = Depends(get_db)):
    success = crud.delete_protected_record(db, record_id)
    if not success:
        raise HTTPException(status_code=404, detail="Record not found")
    return None
