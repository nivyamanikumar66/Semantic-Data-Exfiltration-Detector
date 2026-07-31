from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from pypdf import PdfReader
from io import BytesIO
from sqlalchemy.orm import Session
from typing import List
import json

from backend.app import schemas, crud, models
from backend.app.database import get_db
from backend.app.services.embedding_service import embedding_service


router = APIRouter(prefix="/vault", tags=["Vault"])


# ============================================================
# PDF TEXT EXTRACTION
# ============================================================

@router.post("/extract-pdf")
async def extract_pdf(file: UploadFile = File(...)):
    """
    Upload a PDF and extract readable text from it.
    The extracted text can then be used as confidential
    protected content in the vault.
    """

    # Validate file
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    try:
        # Read uploaded PDF
        pdf_bytes = await file.read()

        if not pdf_bytes:
            raise HTTPException(
                status_code=400,
                detail="Uploaded PDF is empty"
            )

        # Open PDF from memory
        reader = PdfReader(BytesIO(pdf_bytes))

        extracted_pages = []

        # Extract text from every page
        for page in reader.pages:
            page_text = page.extract_text()

            if page_text:
                extracted_pages.append(page_text.strip())

        extracted_text = "\n\n".join(extracted_pages).strip()

        # PDF may contain only scanned images
        if not extracted_text:
            raise HTTPException(
                status_code=400,
                detail="No readable text found in the PDF"
            )

        return {
            "filename": file.filename,
            "pages": len(reader.pages),
            "text": extracted_text
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to read PDF: {str(e)}"
        )


# ============================================================
# GET ALL PROTECTED RECORDS
# ============================================================

@router.get("/", response_model=List[schemas.ProtectedRecordResponse])
def read_vault(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    return crud.get_protected_records(
        db,
        skip=skip,
        limit=limit
    )


# ============================================================
# GET SINGLE PROTECTED RECORD
# ============================================================

@router.get(
    "/{record_id}",
    response_model=schemas.ProtectedRecordResponse
)
def read_record(
    record_id: int,
    db: Session = Depends(get_db)
):
    db_record = crud.get_protected_record(
        db,
        record_id
    )

    if not db_record:
        raise HTTPException(
            status_code=404,
            detail="Record not found"
        )

    return db_record


# ============================================================
# CREATE PROTECTED RECORD
# ============================================================

@router.post(
    "/",
    response_model=schemas.ProtectedRecordResponse,
    status_code=status.HTTP_201_CREATED
)
def create_record(
    record: schemas.ProtectedRecordCreate,
    db: Session = Depends(get_db)
):
    # Check if lineage tag already exists
    existing = crud.get_protected_record_by_lineage(
        db,
        record.lineage_tag
    )

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Lineage tag already exists"
        )

    # Generate embedding
    try:
        emb = embedding_service.get_embedding(
            record.full_text
        )

        emb_json = json.dumps(emb)

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate embedding: {str(e)}"
        )

    # Save protected record + embedding
    return crud.create_protected_record(
        db,
        record,
        emb_json
    )


# ============================================================
# UPDATE PROTECTED RECORD
# ============================================================

@router.put(
    "/{record_id}",
    response_model=schemas.ProtectedRecordResponse
)
def update_record(
    record_id: int,
    record: schemas.ProtectedRecordCreate,
    db: Session = Depends(get_db)
):
    db_record = crud.get_protected_record(
        db,
        record_id
    )

    if not db_record:
        raise HTTPException(
            status_code=404,
            detail="Record not found"
        )

    # Generate updated embedding
    try:
        emb = embedding_service.get_embedding(
            record.full_text
        )

        emb_json = json.dumps(emb)

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate embedding: {str(e)}"
        )

    return crud.update_protected_record(
        db,
        record_id,
        record,
        emb_json
    )


# ============================================================
# DELETE PROTECTED RECORD
# ============================================================

@router.delete(
    "/{record_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_record(
    record_id: int,
    db: Session = Depends(get_db)
):
    success = crud.delete_protected_record(
        db,
        record_id
    )

    if not success:
        raise HTTPException(
            status_code=404,
            detail="Record not found"
        )

    return None