import re
from typing import List
from openai import OpenAI
from backend.app.config import settings

def local_redact(text: str, matched_facts: List[str]) -> str:
    """Redact matched facts from text by replacing them with [PROTECTED]."""
    redacted = text
    for fact in sorted(matched_facts, key=len, reverse=True):
        # If the fact contains format info like "8 (eight)", extract the parts
        parts = [fact]
        match = re.match(r"(.+?)\s*\((.+?)\)", fact)
        if match:
            parts = [match.group(1).strip(), match.group(2).strip()]
            
        for part in parts:
            if not part:
                continue
            # Regex word boundary case-insensitive search and replace
            # Escape proper nouns for regex
            escaped = re.escape(part)
            # Replace currency amounts or raw numbers
            pattern = re.compile(rf"\b{escaped}\b", re.IGNORECASE)
            redacted = pattern.sub("[PROTECTED]", redacted)
            
            # Handle currency symbols if they were in the original text but escaped
            if part.startswith("$"):
                raw_num = part.replace("$", "")
                pattern_with_sign = re.compile(rf"\${re.escape(raw_num)}\b", re.IGNORECASE)
                redacted = pattern_with_sign.sub("[PROTECTED]", redacted)
                
    return redacted

def llm_redact(text: str, matched_facts: List[str], protected_text: str) -> str:
    """Use LLM to redact text if OpenAI API is available, otherwise fallback."""
    if not settings.OPENAI_API_KEY:
        return local_redact(text, matched_facts)
        
    try:
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        prompt = f"""
You are a data loss prevention utility. Redact only the sensitive facts from the input text that correspond to the protected information.
Replace the sensitive facts with "[PROTECTED]". Do not change other non-sensitive sentence content.

Protected Source: "{protected_text}"
Sensitive Facts Identified: {matched_facts}
Input Text to Redact: "{text}"

Return only the redacted text, without quotes, explanations or formatting.
Redacted Output:
"""
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a data redaction system."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.0
        )
        return response.choices[0].message.content.strip()
    except Exception:
        return local_redact(text, matched_facts)

def generate_redacted_version(text: str, matched_facts: List[str], protected_text: str) -> str:
    """Generate a safe version of the text, removing sensitive facts."""
    if settings.OPENAI_API_KEY:
        return llm_redact(text, matched_facts, protected_text)
    return local_redact(text, matched_facts)
