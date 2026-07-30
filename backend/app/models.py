from sqlalchemy import Column, Integer, String, Float, Boolean, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import json
from backend.app.database import Base

class ProtectedRecord(Base):
    __tablename__ = "protected_records"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True, nullable=False)
    full_text = Column(Text, nullable=False)
    category = Column(String, index=True, nullable=False)
    sensitivity = Column(String, nullable=False)  # LOW, MEDIUM, HIGH, CRITICAL
    lineage_tag = Column(String, unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    embedding_json = Column(Text, nullable=True)  # JSON serialized list of floats

    scans = relationship("ScanHistory", back_populates="matched_source")

class ScanHistory(Base):
    __tablename__ = "scan_history"

    id = Column(Integer, primary_key=True, index=True)
    input_text = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    similarity = Column(Float, nullable=False)
    factual_overlap = Column(Boolean, default=False)
    matched_facts = Column(Text, nullable=True)  # JSON list of strings/facts
    risk_score = Column(Float, nullable=False)
    risk_level = Column(String, nullable=False)  # SAFE, LOW, MEDIUM, HIGH, CRITICAL
    matched_source_id = Column(Integer, ForeignKey("protected_records.id", ondelete="SET NULL"), nullable=True)
    lineage_tag = Column(String, nullable=True)
    explanation = Column(Text, nullable=False)
    enforcement_status = Column(String, nullable=False)  # RELEASED, HELD
    redacted_text = Column(Text, nullable=True)

    matched_source = relationship("ProtectedRecord", back_populates="scans")

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    event_type = Column(String, nullable=False)  # PROTECTED_RECORD_CREATED, etc.
    related_id = Column(String, nullable=True)
    description = Column(Text, nullable=False)

class SystemSetting(Base):
    __tablename__ = "system_settings"

    key = Column(String, primary_key=True, index=True)
    value = Column(Text, nullable=False)
