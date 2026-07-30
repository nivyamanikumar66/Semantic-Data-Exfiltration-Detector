from typing import Optional

from sqlalchemy.orm import Session
from backend.app import models, schemas
from datetime import datetime
import json

# Protected Records
def get_protected_record(db: Session, record_id: int):
    return db.query(models.ProtectedRecord).filter(models.ProtectedRecord.id == record_id).first()

def get_protected_record_by_lineage(db: Session, lineage_tag: str):
    return db.query(models.ProtectedRecord).filter(models.ProtectedRecord.lineage_tag == lineage_tag).first()

def get_protected_records(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.ProtectedRecord).offset(skip).limit(limit).all()

def create_protected_record(db: Session, record: schemas.ProtectedRecordCreate, embedding_json: Optional[str] = None):
    db_record = models.ProtectedRecord(
        title=record.title,
        full_text=record.full_text,
        category=record.category,
        sensitivity=record.sensitivity,
        lineage_tag=record.lineage_tag,
        embedding_json=embedding_json
    )
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    
    # Audit log
    create_audit_log(
        db,
        event_type="PROTECTED_RECORD_CREATED",
        related_id=str(db_record.id),
        description=f"Protected record '{db_record.title}' (Lineage: {db_record.lineage_tag}) created."
    )
    return db_record

def update_protected_record(db: Session, record_id: int, record: schemas.ProtectedRecordCreate, embedding_json: Optional[str] = None):
    db_record = get_protected_record(db, record_id)
    if db_record:
        db_record.title = record.title
        db_record.full_text = record.full_text
        db_record.category = record.category
        db_record.sensitivity = record.sensitivity
        db_record.lineage_tag = record.lineage_tag
        if embedding_json:
            db_record.embedding_json = embedding_json
        db.commit()
        db.refresh(db_record)
        
        create_audit_log(
            db,
            event_type="PROTECTED_RECORD_UPDATED",
            related_id=str(db_record.id),
            description=f"Protected record '{db_record.title}' updated."
        )
    return db_record

def delete_protected_record(db: Session, record_id: int):
    db_record = get_protected_record(db, record_id)
    if db_record:
        title = db_record.title
        db.delete(db_record)
        db.commit()
        
        create_audit_log(
            db,
            event_type="PROTECTED_RECORD_DELETED",
            related_id=str(record_id),
            description=f"Protected record '{title}' deleted."
        )
        return True
    return False

# Scan History
def get_scan_history(db: Session, skip: int = 0, limit: int = 100, risk_level: Optional[str] = None):
    query = db.query(models.ScanHistory)
    if risk_level:
        query = query.filter(models.ScanHistory.risk_level == risk_level)
    return query.order_by(models.ScanHistory.timestamp.desc()).offset(skip).limit(limit).all()

def create_scan_history(db: Session, scan: schemas.ScanResponse):
    db_scan = models.ScanHistory(
        input_text=scan.input_text,
        timestamp=scan.timestamp,
        similarity=scan.similarity,
        factual_overlap=scan.factual_overlap,
        matched_facts=json.dumps(scan.matched_facts),
        risk_score=scan.risk_score,
        risk_level=scan.risk_level,
        matched_source_id=scan.matched_source_id,
        lineage_tag=scan.lineage_tag,
        explanation=scan.explanation,
        enforcement_status=scan.enforcement_status,
        redacted_text=scan.redacted_text
    )
    db.add(db_scan)
    db.commit()
    db.refresh(db_scan)
    
    # Audit log
    create_audit_log(
        db,
        event_type="OUTPUT_SCANNED",
        related_id=str(db_scan.id),
        description=f"Output scanned. Risk: {db_scan.risk_level}. Enforcement: {db_scan.enforcement_status}."
    )
    if db_scan.risk_level in ["HIGH", "CRITICAL"]:
        create_audit_log(
            db,
            event_type="LEAK_DETECTED",
            related_id=str(db_scan.id),
            description=f"Leak detected in scan {db_scan.id} with risk {db_scan.risk_level} pointing to lineage {db_scan.lineage_tag}."
        )
        if db_scan.enforcement_status == "HELD":
            create_audit_log(
                db,
                event_type="OUTPUT_HELD",
                related_id=str(db_scan.id),
                description=f"Output held from release for scan {db_scan.id}."
            )
    if db_scan.redacted_text:
        create_audit_log(
            db,
            event_type="SAFE_VERSION_GENERATED",
            related_id=str(db_scan.id),
            description=f"Safe/redacted version generated for scan {db_scan.id}."
        )
        
    return db_scan

# Audit Logs
def get_audit_logs(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.AuditLog).order_by(models.AuditLog.timestamp.desc()).offset(skip).limit(limit).all()

def create_audit_log(db: Session, event_type: str, related_id: Optional[str], description: str):
    db_log = models.AuditLog(
        event_type=event_type,
        related_id=related_id,
        description=description
    )
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return db_log

# Settings
def get_setting(db: Session, key: str, default: str) -> str:
    setting = db.query(models.SystemSetting).filter(models.SystemSetting.key == key).first()
    if not setting:
        # Create and save default
        setting = models.SystemSetting(key=key, value=default)
        db.add(setting)
        db.commit()
        db.refresh(setting)
    return setting.value

def set_setting(db: Session, key: str, value: str):
    setting = db.query(models.SystemSetting).filter(models.SystemSetting.key == key).first()
    if not setting:
        setting = models.SystemSetting(key=key, value=value)
        db.add(setting)
    else:
        setting.value = value
    db.commit()
    db.refresh(setting)
    return setting
