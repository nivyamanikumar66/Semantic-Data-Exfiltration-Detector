from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

# Protected Record Schemas
class ProtectedRecordBase(BaseModel):
    title: str
    full_text: str
    category: str
    sensitivity: str
    lineage_tag: str

class ProtectedRecordCreate(ProtectedRecordBase):
    pass

class ProtectedRecordResponse(ProtectedRecordBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# Scan Schemas
class ScanRequest(BaseModel):
    input_text: str

class ScanResponse(BaseModel):
    id: Optional[int] = None
    input_text: str
    timestamp: datetime
    similarity: float
    factual_overlap: bool
    matched_facts: List[str]
    risk_score: float
    risk_level: str
    matched_source_id: Optional[int] = None
    lineage_tag: Optional[str] = None
    explanation: str
    enforcement_status: str
    redacted_text: Optional[str] = None

    class Config:
        from_attributes = True

# Audit Log Schemas
class AuditLogResponse(BaseModel):
    id: int
    timestamp: datetime
    event_type: str
    related_id: Optional[str] = None
    description: str

    class Config:
        from_attributes = True

# System Setting Schemas
class SystemSettingResponse(BaseModel):
    key: str
    value: str

    class Config:
        from_attributes = True

class SystemSettingUpdate(BaseModel):
    value: str

# Dashboard Metrics Schema
class DashboardMetrics(BaseModel):
    total_scans: int
    safe_outputs: int
    potential_leaks: int
    high_critical_events: int
    protected_records_count: int
    risk_distribution: dict
    category_distribution: dict
    timeline: List[dict]
