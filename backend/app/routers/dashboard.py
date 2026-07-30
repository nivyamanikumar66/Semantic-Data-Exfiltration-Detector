from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from typing import Dict, Any

from backend.app import models, schemas
from backend.app.database import get_db
from backend.app.services.evaluation_service import seed_database_if_empty

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/metrics", response_model=schemas.DashboardMetrics)
def get_dashboard_metrics(db: Session = Depends(get_db)):
    # Make sure we have seed records so dashboard is not empty on first run
    seed_database_if_empty(db)
    
    total_scans = db.query(models.ScanHistory).count()
    safe_outputs = db.query(models.ScanHistory).filter(models.ScanHistory.risk_level == "SAFE").count()
    high_critical_events = db.query(models.ScanHistory).filter(models.ScanHistory.risk_level.in_(["HIGH", "CRITICAL"])).count()
    potential_leaks = total_scans - safe_outputs
    
    protected_records_count = db.query(models.ProtectedRecord).count()
    
    # Risk distribution
    risks = ["SAFE", "LOW", "MEDIUM", "HIGH", "CRITICAL"]
    risk_distribution = {}
    for r in risks:
        count = db.query(models.ScanHistory).filter(models.ScanHistory.risk_level == r).count()
        risk_distribution[r] = count

    # Category distribution for protected records
    categories = db.query(models.ProtectedRecord.category, func.count(models.ProtectedRecord.id)).group_by(models.ProtectedRecord.category).all()
    category_distribution = {cat: count for cat, count in categories}

    # Timeline of scans in the last 7 days
    timeline = []
    now = datetime.utcnow()
    for i in range(6, -1, -1):
        day = now - timedelta(days=i)
        day_start = datetime(day.year, day.month, day.day, 0, 0, 0)
        day_end = datetime(day.year, day.month, day.day, 23, 59, 59)
        
        scans_count = db.query(models.ScanHistory).filter(
            models.ScanHistory.timestamp >= day_start,
            models.ScanHistory.timestamp <= day_end
        ).count()
        
        leaks_count = db.query(models.ScanHistory).filter(
            models.ScanHistory.timestamp >= day_start,
            models.ScanHistory.timestamp <= day_end,
            models.ScanHistory.risk_level.in_(["HIGH", "CRITICAL"])
        ).count()
        
        timeline.append({
            "date": day_start.strftime("%Y-%m-%d"),
            "scans": scans_count,
            "leaks": leaks_count
        })

    return schemas.DashboardMetrics(
        total_scans=total_scans,
        safe_outputs=safe_outputs,
        potential_leaks=potential_leaks,
        high_critical_events=high_critical_events,
        protected_records_count=protected_records_count,
        risk_distribution=risk_distribution,
        category_distribution=category_distribution,
        timeline=timeline
    )
