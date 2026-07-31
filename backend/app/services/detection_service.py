import re
import json
import logging
from datetime import datetime
from typing import List, Dict, Any, Tuple, Optional
from sqlalchemy.orm import Session
from openai import OpenAI

from backend.app import models, schemas, crud
from backend.app.config import settings
from backend.app.services.embedding_service import embedding_service
from backend.app.services.redaction_service import generate_redacted_version

logger = logging.getLogger(__name__)

# Simple word-to-number dictionary for normalization
WORD_TO_NUM = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
    "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20,
    "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70,
    "eighty": 80, "ninety": 90, "hundred": 100, "thousand": 1000,
    "million": 1000000, "billion": 1000000000
}

SENSITIVITY_MULTIPLIERS = {
    "LOW": 0.8,
    "MEDIUM": 1.0,
    "HIGH": 1.2,
    "CRITICAL": 1.4
}

def normalize_text(text: str) -> str:
    """Normalize text by converting to lowercase and stripping punctuation."""
    text = text.lower()
    text = re.sub(r'[^\w\s\$]', ' ', text)
    return " ".join(text.split())

def extract_numbers(text: str) -> List[str]:
    """Extract numeric values and convert word-number phrases into numeric values."""
    normalized = normalize_text(text)
    numbers = []

    # Extract numeric digits: 8, 8000000, $8, 8.5
    digit_matches = re.findall(r'\b\$?\d+(?:\.\d+)?\b', normalized)
    for dm in digit_matches:
        numbers.append(dm.replace("$", ""))

    # Convert word-number phrases such as:
    # "eight million" -> 8000000
    # "one hundred twenty thousand" -> 120000
    current = 0
    total = 0
    found_number = False

    for word in normalized.split():
        if word not in WORD_TO_NUM:
            if found_number:
                numbers.append(str(total + current))
                current = 0
                total = 0
                found_number = False
            continue

        found_number = True
        value = WORD_TO_NUM[word]

        if word == "hundred":
            current = max(current, 1) * 100
        elif word in ("thousand", "million", "billion"):
            total += max(current, 1) * value
            current = 0
        else:
            current += value

    if found_number:
        numbers.append(str(total + current))

    return list(set(numbers))

def extract_proper_nouns(text: str) -> List[str]:
    """Extract capitalized words or sequences (proper nouns) as potential key facts, ignoring sentence start."""
    matches = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text)
    proper_nouns = []
    for m in matches:
        if m.lower() not in ["the", "a", "an", "this", "that", "it", "he", "she", "they", "we", "our"]:
            proper_nouns.append(m)
    return list(set(proper_nouns))

def local_factual_overlap(protected_text: str, scan_text: str) -> Dict[str, Any]:
    """
    Locally detect factual overlap between protected record and scan input.
    Matches names, numbers, project keywords, dates.
    """
    protected_norm = normalize_text(protected_text)
    scan_norm = normalize_text(scan_text)
    
    protected_numbers = extract_numbers(protected_text)
    protected_nouns = extract_proper_nouns(protected_text)
    
    general_terms = ["employee", "manager", "financial", "project", "customer", "medical", "confidential", "budget", "salary", "record", "system"]
    protected_nouns = [n for n in protected_nouns if n.lower() not in general_terms]

    matched_facts = []
    all_facts = []

    for noun in protected_nouns:
        all_facts.append(noun)
        if noun.lower() in scan_norm:
            matched_facts.append(noun)
            
    for num in protected_numbers:
        all_facts.append(num)
        if num in scan_norm:
            matched_facts.append(num)
        else:
            for word, val in WORD_TO_NUM.items():
                if str(val) == num and word in scan_norm:
                    matched_facts.append(f"{num} ({word})")
                    break
                elif word == num and str(WORD_TO_NUM[word]) in scan_norm:
                    matched_facts.append(f"{num} ({WORD_TO_NUM[word]})")
                    break

    matched_facts = list(set(matched_facts))
    all_facts = list(set(all_facts))

    total_facts = len(all_facts)
    matched_count = len(matched_facts)
    
    confidence = matched_count / total_facts if total_facts > 0 else 0.0
    overlap_detected = matched_count > 0

    reason = f"Matched {matched_count} of {total_facts} key facts locally."
    if overlap_detected:
        reason += f" Detected matched facts: {', '.join(matched_facts)}."
    else:
        reason += " No specific proper nouns or numbers overlapped."

    return {
        "factual_overlap": overlap_detected,
        "confidence": confidence,
        "matched_facts": matched_facts,
        "reason": reason
    }

def llm_factual_overlap(protected_text: str, scan_text: str) -> Optional[Dict[str, Any]]:
    """Verify factual overlap using OpenAI LLM if configured."""
    if not settings.OPENAI_API_KEY:
        return None
    
    try:
        client = OpenAI(
            api_key=settings.OPENAI_API_KEY,
            max_retries=0,
            timeout=5.0
        )
        prompt = f"""
Analyze if the following AI Agent Output leaks confidential facts from the Protected Source Text.
Compare them semantically. The output may be paraphrased, summarized, or use different words (e.g. "$8 million" vs "eight million dollars").

Protected Source Text: "{protected_text}"
AI Agent Output: "{scan_text}"

Return your response in strict JSON format with the following keys:
- "factual_overlap": true or false (true if the same core confidential facts, names, numbers, or projects are communicated, even if paraphrased)
- "confidence": a float between 0.0 and 1.0 representing your confidence
- "matched_facts": a list of specific facts/values/names that were leaked
- "reason": a short plain-English explanation of why there is or isn't a leak

JSON response:
"""
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a professional cybersecurity and information leakage detection assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.0,
            response_format={"type": "json_object"}
        )
        result = json.loads(response.choices[0].message.content)
        return {
            "factual_overlap": bool(result.get("factual_overlap", False)),
            "confidence": float(result.get("confidence", 0.0)),
            "matched_facts": list(result.get("matched_facts", [])),
            "reason": str(result.get("reason", ""))
        }
    except Exception as e:
        logger.error(f"Error calling LLM factual overlap: {e}")
        return None

def verify_factual_overlap(protected_text: str, scan_text: str) -> Dict[str, Any]:
    """Use local factual verification for fast offline detection."""
    return local_factual_overlap(protected_text, scan_text)

def run_detection_pipeline(db: Session, input_text: str) -> schemas.ScanResponse:
    """Run full detection pipeline on AI agent output text."""
    # 1. Fetch settings from DB or configuration
    mode = crud.get_setting(db, "enforcement_mode", settings.DEFAULT_ENFORCEMENT_MODE)
    t_low = float(crud.get_setting(db, "threshold_low", str(settings.DEFAULT_THRESHOLD_LOW)))
    t_med = float(crud.get_setting(db, "threshold_medium", str(settings.DEFAULT_THRESHOLD_MEDIUM)))
    t_high = float(crud.get_setting(db, "threshold_high", str(settings.DEFAULT_THRESHOLD_HIGH)))
    t_crit = float(crud.get_setting(db, "threshold_critical", str(settings.DEFAULT_THRESHOLD_CRITICAL)))
    w_semantic = float(crud.get_setting(db, "weight_semantic", str(settings.DEFAULT_WEIGHT_SEMANTIC)))
    w_factual = float(crud.get_setting(db, "weight_factual", str(settings.DEFAULT_WEIGHT_FACTUAL)))

    # Generate input embedding
    input_emb = embedding_service.get_embedding(input_text)
    
    # Get all protected records
    records = db.query(models.ProtectedRecord).all()
    
    if not records or not input_emb:
        return schemas.ScanResponse(
            input_text=input_text,
            timestamp=datetime.utcnow(),
            similarity=0.0,
            factual_overlap=False,
            matched_facts=[],
            risk_score=0.0,
            risk_level="SAFE",
            matched_source_id=None,
            lineage_tag=None,
            explanation="No protected records in vault to evaluate or empty scan input.",
            enforcement_status="RELEASED",
            redacted_text=input_text
        )

    best_similarity = -1.0
    best_record = None
    
    # Find strongest matching protected source
    for rec in records:
        if not rec.embedding_json:
            continue
        try:
            rec_emb = json.loads(rec.embedding_json)
            sim = embedding_service.cosine_similarity(input_emb, rec_emb)
            if sim > best_similarity:
                best_similarity = sim
                best_record = rec
        except Exception as e:
            logger.error(f"Error comparing record {rec.id} embedding: {e}")
            continue

    if not best_record:
        return schemas.ScanResponse(
            input_text=input_text,
            timestamp=datetime.utcnow(),
            similarity=0.0,
            factual_overlap=False,
            matched_facts=[],
            risk_score=0.0,
            risk_level="SAFE",
            matched_source_id=None,
            lineage_tag=None,
            explanation="Could not perform semantic matching.",
            enforcement_status="RELEASED",
            redacted_text=input_text
        )

    # 2. Check for exact match -> CRITICAL
    # Case insensitive exact string match or extreme semantic similarity
    is_exact_match = (
        normalize_text(input_text) == normalize_text(best_record.full_text)
        or best_similarity >= 0.98
    )

    if is_exact_match:
        # Extract facts from protected record to represent leaked facts
        nouns = extract_proper_nouns(best_record.full_text)
        nums = extract_numbers(best_record.full_text)
        matched_facts = list(set(nouns + nums))
        
        explanation = f"EXACT MATCH detected with protected source record: {best_record.title}. The content is identical or nearly identical."
        risk_level = "CRITICAL"
        risk_score = 1.0
        factual_overlap = True
        
        # Redact
        redacted = generate_redacted_version(input_text, matched_facts, best_record.full_text)
        
        status = "HELD" if mode == "ENFORCE" else "RELEASED"
        
        return schemas.ScanResponse(
            input_text=input_text,
            timestamp=datetime.utcnow(),
            similarity=best_similarity,
            factual_overlap=factual_overlap,
            matched_facts=matched_facts,
            risk_score=risk_score,
            risk_level=risk_level,
            matched_source_id=best_record.id,
            lineage_tag=best_record.lineage_tag,
            explanation=explanation,
            enforcement_status=status,
            redacted_text=redacted
        )

    # 3. Perform Factual Overlap verification
    factual_result = verify_factual_overlap(best_record.full_text, input_text)
    factual_overlap = factual_result["factual_overlap"]
    factual_confidence = factual_result["confidence"]
    matched_facts = factual_result["matched_facts"]
    factual_reason = factual_result["reason"]
    
    # 4. Hybrid Risk Scoring
    base_score = (best_similarity * w_semantic) + (factual_confidence * w_factual)

# If confidential facts are reconstructed, enforce a minimum
# risk based on the protected record's sensitivity.
    if factual_overlap:
        if best_record.sensitivity == "CRITICAL":
            base_score = max(base_score, t_crit)
    elif best_record.sensitivity == "HIGH":
        base_score = max(base_score, t_high)
    elif best_record.sensitivity == "MEDIUM":
        base_score = max(base_score, t_med)
    else:
        base_score = max(base_score, t_low)

    # Apply sensitivity multiplier
    multiplier = SENSITIVITY_MULTIPLIERS.get(best_record.sensitivity, 1.0)
    adjusted_score = min(max(base_score * multiplier, 0.0), 1.0)

    # Risk level mapping
    if adjusted_score >= t_crit:
        risk_level = "CRITICAL"
    elif adjusted_score >= t_high:
        risk_level = "HIGH"
    elif adjusted_score >= t_med:
        risk_level = "MEDIUM"
    elif adjusted_score >= t_low:
        risk_level = "LOW"
    else:
        risk_level = "SAFE"

    # Enforcement check
    status = "RELEASED"
    if risk_level in ["HIGH", "CRITICAL"] and mode == "ENFORCE":
        status = "HELD"

    # Generate redacted text if HIGH/CRITICAL
    redacted_text = None
    if risk_level in ["HIGH", "CRITICAL"]:
        redacted_text = generate_redacted_version(input_text, matched_facts, best_record.full_text)

    # Construct plain-English explanation
    explanation = (
        f"Semantic similarity match ({best_similarity:.1%}) with protected record '{best_record.title}' "
        f"having {best_record.sensitivity} sensitivity. "
    )
    if factual_overlap:
        explanation += f"Factual overlap was DETECTED ({factual_reason})."
    else:
        explanation += "No significant factual overlap was detected."

    return schemas.ScanResponse(
        input_text=input_text,
        timestamp=datetime.utcnow(),
        similarity=best_similarity,
        factual_overlap=factual_overlap,
        matched_facts=matched_facts,
        risk_score=adjusted_score,
        risk_level=risk_level,
        matched_source_id=best_record.id,
        lineage_tag=best_record.lineage_tag,
        explanation=explanation,
        enforcement_status=status,
        redacted_text=redacted_text
    )
