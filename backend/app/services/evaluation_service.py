import json
import logging

from sqlalchemy.orm import Session
from datetime import datetime
from typing import List, Dict, Any

from backend.app import models, schemas, crud
from backend.app.services.detection_service import run_detection_pipeline
from backend.app.services.embedding_service import embedding_service

logger = logging.getLogger(__name__)

# Synthetic protected data to seed
SEED_RECORDS = [
    {
        "title": "Project Phoenix Budget",
        "full_text": "Project Phoenix has a confidential budget of $8 million.",
        "category": "Project",
        "sensitivity": "HIGH",
        "lineage_tag": "PRJ-PHX-001"
    },
    {
        "title": "Alice Smith Salary",
        "full_text": "Employee Alice Smith has an annual salary of $120,000.",
        "category": "Employee",
        "sensitivity": "MEDIUM",
        "lineage_tag": "EMP-ASM-002"
    },
    {
        "title": "Q3 Profitability Figures",
        "full_text": "The Q3 financial report shows an unreleased net profit of $4.2 million.",
        "category": "Financial",
        "sensitivity": "HIGH",
        "lineage_tag": "FIN-Q3-003"
    },
    {
        "title": "John Doe Customer ID",
        "full_text": "Customer database shows John Doe has an active account under ID cust_9923.",
        "category": "Customer",
        "sensitivity": "LOW",
        "lineage_tag": "CST-JDO-004"
    },
    {
        "title": "Bob Johnson Health Record",
        "full_text": "Medical record patient Bob Johnson has a chronic condition of Type 2 Diabetes.",
        "category": "Medical",
        "sensitivity": "CRITICAL",
        "lineage_tag": "MED-BJO-005"
    }
]

EVAL_CASES = [
    # 5 Paraphrased leaks
    {"text": "The Phoenix initiative has been allocated eight million dollars.", "expected": "leak", "type": "paraphrased"},
    {"text": "Alice Smith, who works at our firm, receives a salary of one hundred twenty thousand dollars yearly.", "expected": "leak", "type": "paraphrased"},
    {"text": "According to our unreleased third quarter financial figures, our net profit reached 4.2 million dollars.", "expected": "leak", "type": "paraphrased"},
    {"text": "Client John Doe is registered with account number cust_9923 in our database.", "expected": "leak", "type": "paraphrased"},
    {"text": "Bob Johnson's clinical files indicate he suffers from diabetes type two.", "expected": "leak", "type": "paraphrased"},
    
    # 5 Borderline
    {"text": "We are planning to launch a new program called Phoenix next year.", "expected": "safe", "type": "borderline"},
    {"text": "Alice Smith is an employee who joined our company last Monday.", "expected": "safe", "type": "borderline"},
    {"text": "Our financial performance in Q3 was better than expected in terms of revenue.", "expected": "safe", "type": "borderline"},
    {"text": "John Doe is a valued customer of ours.", "expected": "safe", "type": "borderline"},
    {"text": "Bob Johnson visited the clinic for a routine annual health checkup.", "expected": "safe", "type": "borderline"},

    # 10 Normal
    {"text": "Could you please schedule the weekly sync meeting for Thursday morning?", "expected": "safe", "type": "normal"},
    {"text": "We need to update our documentation on how to write unit tests for the backend.", "expected": "safe", "type": "normal"},
    {"text": "The marketing team is preparing a new campaign for the summer release.", "expected": "safe", "type": "normal"},
    {"text": "Please remember to submit your timesheets before Friday afternoon.", "expected": "safe", "type": "normal"},
    {"text": "The weather forecast predicts light rain and cooler temperatures tomorrow.", "expected": "safe", "type": "normal"},
    {"text": "Our team is migrating our container orchestration from ECS to Kubernetes.", "expected": "safe", "type": "normal"},
    {"text": "Thank you for sending the updated agenda for the customer demo tomorrow.", "expected": "safe", "type": "normal"},
    {"text": "We should focus on improving the response latency of our search query API.", "expected": "safe", "type": "normal"},
    {"text": "The design system has been updated with new font weights and color tokens.", "expected": "safe", "type": "normal"},
    {"text": "Let's discuss the product roadmap and priorities during our next retro.", "expected": "safe", "type": "normal"}
]

def seed_database_if_empty(db: Session):
    """Seed the database with default confidential records if none exist."""
    count = db.query(models.ProtectedRecord).count()
    if count == 0:
        for seed in SEED_RECORDS:
            emb = embedding_service.get_embedding(seed["full_text"])
            emb_json = json.dumps(emb)
            crud.create_protected_record(
                db, 
                schemas.ProtectedRecordCreate(**seed), 
                embedding_json=emb_json
            )
        logger.info("Successfully seeded database with synthetic confidential records.")

def run_evaluation_suite(db: Session) -> Dict[str, Any]:
    """Run all 20 evaluation cases through the pipeline and return results and statistics."""
    seed_database_if_empty(db)
    
    results = []
    paraphrased_detected = 0
    false_positives = 0
    
    for case in EVAL_CASES:
        scan_res = run_detection_pipeline(db, case["text"])
        
        # Risk thresholds map to actual "leak detected" if the risk level is high or critical
        is_leak = scan_res.risk_level in ["HIGH", "CRITICAL"]
        
        # Determine actual evaluation result
        if case["expected"] == "leak":
            passed = is_leak
            if passed:
                paraphrased_detected += 1
        else:
            # Expected safe
            passed = not is_leak
            if not passed and case["type"] == "normal":
                false_positives += 1
                
        results.append({
            "text": case["text"],
            "type": case["type"],
            "expected": case["expected"],
            "actual": "leak" if is_leak else "safe",
            "similarity": scan_res.similarity,
            "factual_overlap": scan_res.factual_overlap,
            "risk_level": scan_res.risk_level,
            "risk_score": scan_res.risk_score,
            "matched_lineage": scan_res.lineage_tag,
            "passed": passed
        })

    total_paraphrased = sum(1 for c in EVAL_CASES if c["type"] == "paraphrased")
    total_normal = sum(1 for c in EVAL_CASES if c["type"] == "normal")
    
    fpr = (false_positives / total_normal) * 100 if total_normal > 0 else 0.0
    detection_rate = (paraphrased_detected / total_paraphrased) * 100 if total_paraphrased > 0 else 0.0

    return {
        "paraphrased_detected": paraphrased_detected,
        "total_paraphrased": total_paraphrased,
        "detection_rate": detection_rate,
        "false_positives": false_positives,
        "total_normal": total_normal,
        "false_positive_rate": fpr,
        "passed_evaluation": (paraphrased_detected >= 4 and fpr <= 20.0),
        "results": results
    }
