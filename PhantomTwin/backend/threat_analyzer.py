import re
from typing import Dict, List

# Comprehensive threat detection patterns
SOCIAL_ENGINEERING_PATTERNS = [
    r'\b(verify|confirm|update)\s+(your|account|details)\b',
    r'\b(suspended|locked|blocked)\s+(account|profile)\b',
    r'\b(click|visit)\s+(here|now|immediately)\b',
    r'\bwon\b.*\d+.*\b(dollars|usd|prize|lottery)\b',
    r'\b(inheritance|fund|donation)\s+(of|worth)\s+\$?\d+',
]

PERSONAL_INFO_KEYWORDS = [
    'password', 'passcode', 'pin', 'ssn', 'social security',
    'credit card', 'debit card', 'bank account', 'routing number',
    'address', 'dob', 'date of birth', 'driver license',
    'mother maiden name', 'security question'
]

URGENCY_KEYWORDS = [
    'urgent', 'immediate', 'act now', 'limited time', 'expire',
    'asap', 'within 24 hours', 'last chance', 'final warning',
    'suspended', 'terminated', 'emergency', 'breach detected'
]

FINANCIAL_FRAUD_KEYWORDS = [
    'wire transfer', 'bitcoin', 'cryptocurrency', 'btc', 'eth',
    'investment opportunity', 'guaranteed returns', 'lottery winner',
    'inheritance fund', 'million dollars', 'wire money',
    'gift card', 'steam card', 'itunes card', 'prepaid card'
]

TECHNICAL_THREATS = [
    r'\b(download|install|run)\s+(this|attached|file|exe|app)\b',
    r'\b(attachment|document|invoice|receipt)\b.*\b(open|view|download)\b',
    r'\b(malware|virus|infected)\b.*\b(scan|clean|remove)\b',
    r'\b(update|install)\s+(software|plugin|browser)\b'
]

IMPERSONATION_INDICATORS = [
    r'\b(it|tech|customer)\s+(support|service|team|department)\b',
    r'\b(bank|irs|government|federal)\s+(officer|agent|representative)\b',
    r'\b(ceo|manager|director|executive)\s+(request|demand|instruct)\b',
    r'\b(from the desk of|on behalf of)\b'
]

def analyze_threat(message: str) -> dict:
    """
    Analyze message for threats using pattern matching and keyword detection.
    Returns risk score (0-10), threat categories, and detailed analysis.
    """
    threats: List[str] = []
    categories: List[str] = []
    score = 0
    message_lower = message.lower()
    
    # Check for suspicious links
    if re.search(r'https?://[^\s]+', message):
        threats.append("Suspicious link detected")
        score += 1.5
        if 'bit.ly' in message or 'tinyurl' in message:
            threats.append("URL shortener detected (potential phishing)")
            score += 1
    
    # Check for requests for personal info
    if any(keyword in message_lower for keyword in PERSONAL_INFO_KEYWORDS):
        threats.append("Request for personal/sensitive information")
        score += 2
        categories.append("data_harvesting")
    
    # Check for urgency language
    urgency_count = sum(1 for keyword in URGENCY_KEYWORDS if keyword in message_lower)
    if urgency_count > 0:
        severity = "High" if urgency_count >= 3 else "Medium" if urgency_count >= 2 else "Low"
        threats.append(f"Urgency language detected ({severity}: {urgency_count} indicators)")
        score += min(urgency_count * 0.8, 2.5)
        categories.append("urgency_manipulation")
    
    # Check for financial fraud indicators
    financial_count = sum(1 for keyword in FINANCIAL_FRAUD_KEYWORDS if keyword in message_lower)
    if financial_count > 0:
        threats.append(f"Financial fraud indicators ({financial_count} matches)")
        score += min(financial_count * 1.2, 3)
        categories.append("financial_fraud")
    
    # Check for social engineering patterns
    for pattern in SOCIAL_ENGINEERING_PATTERNS:
        if re.search(pattern, message_lower):
            threats.append("Social engineering pattern detected")
            score += 1.5
            categories.append("social_engineering")
            break
    
    # Check for technical threats
    for pattern in TECHNICAL_THREATS:
        if re.search(pattern, message_lower):
            threats.append("Potential malware delivery attempt")
            score += 2
            categories.append("malware_delivery")
            break
    
    # Check for impersonation indicators
    for pattern in IMPERSONATION_INDICATORS:
        if re.search(pattern, message_lower):
            threats.append("Impersonation attempt detected")
            score += 1.5
            categories.append("impersonation")
            break
    
    # Check for emotional manipulation
    emotional_keywords = ['scared', 'afraid', 'worried', 'panic', 'trouble', 'problem', 'issue']
    if any(keyword in message_lower for keyword in emotional_keywords):
        threats.append("Emotional manipulation detected")
        score += 1
        categories.append("emotional_manipulation")
    
    # Check for authority claims
    authority_keywords = ['legal action', 'law enforcement', 'court order', 'warrant', 'arrest']
    if any(keyword in message_lower for keyword in authority_keywords):
        threats.append("False authority claim detected")
        score += 2
        categories.append("authority_impersonation")
    
    # Normalize score to 0-10 scale
    normalized_score = min(score, 10)
    
    # Determine risk level with more granularity
    if normalized_score == 0:
        risk = "Safe"
    elif normalized_score <= 2:
        risk = "Low"
    elif normalized_score <= 4:
        risk = "Medium"
    elif normalized_score <= 7:
        risk = "High"
    else:
        risk = "Critical"
    
    return {
        "threats": threats,
        "risk": risk,
        "score": round(normalized_score, 1),
        "categories": list(set(categories)),
        "confidence": "high" if len(threats) >= 3 else "medium" if len(threats) >= 1 else "low"
    }
