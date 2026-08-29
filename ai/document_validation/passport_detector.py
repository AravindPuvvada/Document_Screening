import re


def normalize_text(text: str) -> str:
    """Convert OCR text to a clean uppercase form."""
    return re.sub(r"\s+", " ", text.upper()).strip()


def detect_passport(ocr_text: str) -> dict:
    """Prototype passport detector using OCR indicators."""

    text = normalize_text(ocr_text)

    score = 0
    reasons = []

    if "PASSPORT" in text:
        score += 40
        reasons.append("PASSPORT keyword found")

    if "P<" in text:
        score += 35
        reasons.append("Passport MRZ prefix found")

    if "P<" not in text and re.search(r"\bP\s*<", text):
        score += 35
        reasons.append("Passport MRZ prefix detected")

    passport_keywords = [
        "NATIONALITY",
        "DATE OF BIRTH",
        "DATE OF EXPIRY",
        "SURNAME",
        "GIVEN NAMES",
        "PLACE OF BIRTH",
        "AUTHORITY",
    ]

    found_keywords = []

    for keyword in passport_keywords:
        if keyword in text:
            found_keywords.append(keyword)

    score += min(len(found_keywords) * 5, 20)

    if found_keywords:
        reasons.append(
            f"Passport fields found: {len(found_keywords)}"
        )

    lines = [
        line.strip().upper()
        for line in ocr_text.splitlines()
        if line.strip()
    ]

    mrz_like_lines = []

    for line in lines:
        cleaned = re.sub(r"[^A-Z0-9<]", "", line)

        if len(cleaned) >= 40 and "<" in cleaned:
            mrz_like_lines.append(cleaned)

    if len(mrz_like_lines) >= 2:
        score += 15
        reasons.append("Two MRZ-like lines found")

    score = min(score, 100)

    if score >= 60:
        document_type = "PASSPORT"
        is_passport = True
        status = "PASS"

    elif score >= 30:
        document_type = "POSSIBLE PASSPORT"
        is_passport = False
        status = "REVIEW"

    else:
        document_type = "NON-PASSPORT"
        is_passport = False
        status = "REJECT"

    return {
        "document_type": document_type,
        "is_passport": is_passport,
        "confidence": score / 100,
        "status": status,
        "reasons": reasons,
        "passport_keywords_found": found_keywords,
        "mrz_like_lines": mrz_like_lines,
    }