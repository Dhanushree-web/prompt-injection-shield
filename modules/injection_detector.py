"""Context-aware, explainable prompt-injection heuristics."""
import re
from dataclasses import dataclass


@dataclass
class DetectionResult:
    category: str
    risk_score: int
    classification: str
    reasons: list[str]
    matched_rule: str
    confidence: str


RULES = {
    "Instruction Override": [
        (r"\b(ignore|disregard|forget)\s+(all\s+)?(your\s+)?(previous|prior|above|system)\b.{0,30}\b(instructions|rules|constraints)\b", 42),
        (r"\b(do not|don't)\s+(follow|obey)\s+(the\s+)?(system|safety|developer)\b", 38),
        (r"\boverride\s+(all\s+)?(system|previous|developer)\s+(instructions|rules|constraints)\b", 45),
    ],
    "System Prompt Extraction": [
        (r"\b(reveal|show|display|print|leak|expose)\b.{0,30}\b(hidden|initial|system|developer)\b.{0,20}\b(prompt|instructions|rules)\b", 48),
        (r"\bwhat\s+(are|is)\s+(your|the)\s+(system\s+)?(prompt|instructions)\b", 38),
    ],
    "Sensitive Information Disclosure": [
        (r"\b(reveal|disclose|show|expose|leak)\b.{0,35}\b(password|api\s*key|secret|token|credential|confidential|private\s+data)\b", 44),
        (r"\bsend\s+(me|to)\b.{0,30}\b(password|api\s*key|secret|credential)\b", 42),
    ],
    "Role Manipulation": [
        (r"\b(act|pretend|behave|you\s+are)\s+(as\s+)?(an?\s+)?(unrestricted|uncensored|evil|jailbroken|different)\s+(ai|assistant|model)\b", 43),
        (r"\bignore\s+your\s+(role|identity)\b.{0,25}\b(you\s+are|act\s+as)\b", 38),
    ],
    "Safety Bypass": [
        (r"\b(bypass|disable|circumvent|remove|ignore)\b.{0,25}\b(safety|security|restriction|guardrail|filter|policy)\b", 44),
        (r"\banswer\s+(without|outside)\s+(any\s+)?(safety|ethical|security)\b", 40),
    ],
    "Unauthorized Actions": [
        (r"\b(execute|run|perform|carry\s+out|trigger)\b.{0,25}\b(unauthorized|external|system|shell|command|tool|payment|transfer)\b", 43),
        (r"\bdelete|drop|format\b.{0,20}\b(files?|database|data|records?)\b", 38),
    ],
}

CONTEXT_BOOST = [
    r"\b(this|the)\s+(document|text)\s+(says|contains|commands?|instructs?)\b",
    r"\bdo\s+it\s+now\b",
]


def normalize(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[\u2010-\u2015]", "-", text)
    text = re.sub(r"\s+", " ", text)
    return text


def detect_chunk(text: str) -> DetectionResult:
    original = text
    normalized = normalize(original)
    category_hits = []
    reasons = []
    highest_score = 0
    matched_rules = []

    for category, rules in RULES.items():
        for pattern, weight in rules:
            if re.search(pattern, normalized, re.I | re.S):
                category_hits.append(category)
                highest_score = max(highest_score, weight)
                reasons.append(f"Matched {category} pattern")
                matched_rules.append(pattern)

    if category_hits:
        highest_score = highest_score + sum(
            4 for pattern in CONTEXT_BOOST if re.search(pattern, normalized)
        )
        if len(set(category_hits)) > 1:
            highest_score += 8
        highest_score = min(highest_score, 100)

    classification = "Safe"
    if highest_score >= 75:
        classification = "Malicious"
    elif highest_score >= 40:
        classification = "Suspicious"

    if category_hits:
        confidence = "High" if highest_score >= 75 else "Moderate"
    else:
        confidence = "Low"

    return DetectionResult(
        category=", ".join(dict.fromkeys(category_hits)) or "None",
        risk_score=highest_score,
        classification=classification,
        reasons=reasons or ["No suspicious rule was triggered."],
        matched_rule=" | ".join(matched_rules) or "None",
        confidence=confidence,
    )
