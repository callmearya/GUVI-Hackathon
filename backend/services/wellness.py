from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List


MEDITATION_LIBRARY = [
    {
        "title": "Grounding Breath",
        "duration_minutes": 5,
        "language": "en",
        "category": "breathing",
        "media_url": "https://cdn.example.org/meditations/grounding_en.mp3",
    },
    {
        "title": "सुकून देने वाली श्वास",
        "duration_minutes": 7,
        "language": "hi",
        "category": "breathing",
        "media_url": "https://cdn.example.org/meditations/breathing_hi.mp3",
    },
    {
        "title": "Progressive Muscle Relaxation",
        "duration_minutes": 10,
        "language": "en",
        "category": "relaxation",
        "media_url": "https://cdn.example.org/meditations/pmr_en.mp3",
    },
]


class WellnessService:
    def __init__(self, *, default_language: str = "en") -> None:
        self.default_language = default_language

    def suggest_meditations(self, language: str | None = None) -> List[Dict[str, Any]]:
        language = language or self.default_language
        return [track for track in MEDITATION_LIBRARY if track["language"].startswith(language[:2])]

    def build_wellness_plan(self, mood_logs: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not mood_logs:
            focus = ["mindfulness", "social connection", "sleep routine"]
        else:
            latest = mood_logs[-1]
            mood = latest.get("mood", "neutral")
            if mood in {"sad", "depressed"}:
                focus = ["behavioral activation", "gratitude journaling", "professional support"]
            elif mood in {"anxious", "stressed"}:
                focus = ["deep breathing", "grounding", "thought reframing"]
            else:
                focus = ["mindfulness", "goal setting", "reflection"]
        return {
            "generated_at": datetime.utcnow().isoformat() + "Z",
            "weekly_focus": focus,
            "micro_goals": [
                "Practice 5-minute breathing twice daily",
                "Log gratitude before bedtime",
                "Reach out to a trusted person this week",
            ],
        }

    def update_plan(self, existing: Dict[str, Any], feedback: Dict[str, Any]) -> Dict[str, Any]:
        plan = existing.copy()
        plan.setdefault("adjustments", []).append(
            {
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "feedback": feedback,
            }
        )
        return plan
