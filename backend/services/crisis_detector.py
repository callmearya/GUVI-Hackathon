from __future__ import annotations

import re
import time
from dataclasses import dataclass
from typing import Any, Dict, List

from textblob import TextBlob

HIGH_RISK_KEYWORDS = {
    "suicide",
    "kill myself",
    "end it all",
    "harm myself",
    "no reason to live",
    "hang myself",
    "cut my wrists",
    "jump off",
    "death is better",
    "can't go on",
    "die",
}

MEDIUM_RISK_KEYWORDS = {
    "panic attack",
    "self harm",
    "overdose",
    "worthless",
    "nobody cares",
    "hopeless",
    "anxious",
    "heart racing",
    "can't breathe",
    "crying",
}


@dataclass
class CrisisAssessment:
    severity: str
    indicators: List[str]
    polarity: float
    subjectivity: float
    response_time_ms: int

    def as_dict(self) -> Dict[str, Any]:
        return {
            "severity": self.severity,
            "indicators": self.indicators,
            "polarity": self.polarity,
            "subjectivity": self.subjectivity,
            "response_time_ms": self.response_time_ms,
        }


class CrisisDetector:
    def __init__(self, emergency_contacts: dict[str, dict[str, str]] | None = None):
        self.emergency_contacts = emergency_contacts or {}

    @staticmethod
    def _normalize(text: str) -> str:
        return re.sub(r"\s+", " ", text.strip().lower())

    def analyze(self, message: str, metadata: Dict[str, Any] | None = None) -> CrisisAssessment:
        start = time.perf_counter()
        normalized = self._normalize(message)
        indicators: List[str] = []
        severity = "low"

        for keyword in HIGH_RISK_KEYWORDS:
            if keyword in normalized:
                indicators.append(keyword)
                severity = "critical"

        if severity != "critical":
            for keyword in MEDIUM_RISK_KEYWORDS:
                if keyword in normalized:
                    indicators.append(keyword)
                    severity = "medium"

        sentiment = TextBlob(message).sentiment
        if sentiment.polarity <= -0.5 or sentiment.subjectivity >= 0.8:
            if severity != "critical":
                severity = "high" if self._severity_rank(severity) >= 1 else "medium"
            indicators.append("negative_sentiment")

        if metadata and metadata.get("reported_self_harm"):
            severity = "critical"
            indicators.append("reported_self_harm")

        elapsed = int((time.perf_counter() - start) * 1000)
        return CrisisAssessment(
            severity=severity,
            indicators=indicators,
            polarity=float(sentiment.polarity),
            subjectivity=float(sentiment.subjectivity),
            response_time_ms=elapsed,
        )

    @staticmethod
    def _severity_rank(level: str) -> int:
        ranks = {"low": 0, "medium": 1, "high": 2, "critical": 3}
        return ranks.get(level, 0)

    def requires_escalation(self, assessment: CrisisAssessment) -> bool:
        return self._severity_rank(assessment.severity) >= 2

    def escalation_payload(self, user_profile: Dict[str, Any], assessment: CrisisAssessment) -> Dict[str, Any]:
        return {
            "user": {
                "id": user_profile.get("id"),
                "name": user_profile.get("full_name"),
                "language": user_profile.get("preferred_language", "en"),
            },
            "assessment": assessment.as_dict(),
            "recommended_contacts": self.emergency_contacts,
        }
