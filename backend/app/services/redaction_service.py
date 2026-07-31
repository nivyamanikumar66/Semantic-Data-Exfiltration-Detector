import re
from typing import List


def local_redact(text: str, matched_facts: List[str]) -> str:
    """Redact matched facts from text by replacing them with [PROTECTED]."""
    redacted = text

    for fact in sorted(matched_facts, key=len, reverse=True):
        # Example: "8 (eight)" -> ["8", "eight"]
        parts = [fact]

        match = re.match(r"(.+?)\s*\((.+?)\)", fact)
        if match:
            parts = [
                match.group(1).strip(),
                match.group(2).strip()
            ]

        for part in parts:
            if not part:
                continue

            escaped = re.escape(part)

            # Normal words / numbers
            pattern = re.compile(
                rf"\b{escaped}\b",
                re.IGNORECASE
            )
            redacted = pattern.sub(
                "[PROTECTED]",
                redacted
            )

            # Handle values such as $8
            if part.startswith("$"):
                raw_num = part.replace("$", "")

                pattern_with_sign = re.compile(
                    rf"\${re.escape(raw_num)}\b",
                    re.IGNORECASE
                )

                redacted = pattern_with_sign.sub(
                    "[PROTECTED]",
                    redacted
                )

    return redacted


def llm_redact(
    text: str,
    matched_facts: List[str],
    protected_text: str
) -> str:
    """
    Redact sensitive information locally.

    The function name is kept for compatibility with
    existing backend code, but no external LLM API call
    is made here.
    """
    return local_redact(text, matched_facts)


def generate_redacted_version(
    text: str,
    matched_facts: List[str],
    protected_text: str
) -> str:
    """Generate a safe redacted version of the scanned text."""
    return local_redact(text, matched_facts)