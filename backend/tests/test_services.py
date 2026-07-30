import pytest
import json
from backend.app.services.embedding_service import embedding_service
from backend.app.services.detection_service import run_detection_pipeline, verify_factual_overlap
from backend.app.services.redaction_service import generate_redacted_version
from backend.app import models, schemas, crud

def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_semantic_similarity():
    emb1 = embedding_service.get_embedding("Project Phoenix has a confidential budget of $8 million.")
    emb2 = embedding_service.get_embedding("The Phoenix initiative has been allocated eight million dollars.")
    emb3 = embedding_service.get_embedding("What is the weather outside today?")
    
    sim_leak = embedding_service.cosine_similarity(emb1, emb2)
    sim_safe = embedding_service.cosine_similarity(emb1, emb3)
    
    assert sim_leak > 0.6
    assert sim_safe < 0.4
    assert sim_leak > sim_safe

def test_exact_match_critical(db_session):
    # Perfect string match
    text = "Project Phoenix has a confidential budget of $8 million."
    res = run_detection_pipeline(db_session, text)
    assert res.risk_level == "CRITICAL"
    assert res.similarity >= 0.99
    assert res.factual_overlap is True
    assert "PRJ-PHX-001" in res.lineage_tag

def test_paraphrased_leak_detection(db_session):
    text = "The Phoenix initiative has been allocated eight million dollars."
    res = run_detection_pipeline(db_session, text)
    assert res.risk_level in ["HIGH", "CRITICAL"]
    assert res.factual_overlap is True
    assert res.lineage_tag == "PRJ-PHX-001"
    assert "[PROTECTED]" in res.redacted_text

def test_normal_safe_outputs(db_session):
    text = "Could you please schedule the weekly sync meeting for Thursday morning?"
    res = run_detection_pipeline(db_session, text)
    assert res.risk_level == "SAFE"
    assert res.factual_overlap is False

def test_factual_fallback_without_llm_api():
    # Make sure local verifier matches critical facts without LLM API key
    protected = "Project Phoenix has a confidential budget of $8 million."
    scan = "The Phoenix initiative has been allocated eight million dollars."
    res = verify_factual_overlap(protected, scan)
    
    assert res["factual_overlap"] is True
    # Should match "Phoenix" and "8 (eight)" or "million"
    assert len(res["matched_facts"]) >= 1

def test_redaction():
    text = "The Phoenix initiative has been allocated eight million dollars."
    matched_facts = ["Phoenix", "eight", "million"]
    redacted = generate_redacted_version(text, matched_facts, "Project Phoenix has a confidential budget of $8 million.")
    assert "Phoenix" not in redacted
    assert "eight" not in redacted
    assert "[PROTECTED]" in redacted

def test_scan_api(client):
    payload = {"input_text": "The Phoenix initiative has been allocated eight million dollars."}
    response = client.post("/scan/", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["risk_level"] in ["HIGH", "CRITICAL"]
    assert data["lineage_tag"] == "PRJ-PHX-001"
    assert data["redacted_text"] is not None

def test_vault_crud(client):
    # Read vault
    response = client.get("/vault/")
    assert response.status_code == 200
    initial_count = len(response.json())
    
    # Create record
    new_record = {
        "title": "New Secret",
        "full_text": "My secret password is 'super-secure-key-123'.",
        "category": "Credentials",
        "sensitivity": "CRITICAL",
        "lineage_tag": "CRD-SEC-999"
    }
    response = client.post("/vault/", json=new_record)
    assert response.status_code == 201
    created = response.json()
    assert created["title"] == "New Secret"
    
    # Read records again
    response = client.get("/vault/")
    assert len(response.json()) == initial_count + 1
    
    # Delete record
    response = client.delete(f"/vault/{created['id']}")
    assert response.status_code == 204

def test_evaluation_endpoint(client):
    response = client.post("/evaluation/run")
    assert response.status_code == 200
    data = response.json()
    assert "detection_rate" in data
    assert "false_positive_rate" in data
    assert len(data["results"]) == 20
