from __future__ import annotations

import logging
from datetime import datetime
from typing import Any, Dict, List

import httpx
from langdetect import detect, LangDetectException

logger = logging.getLogger(__name__)


SAFETY_SYSTEM_PROMPT = """
You are ArogyaSathi, a compassionate mental health companion for users in India.
Follow these rules strictly:
- Provide supportive, culturally aware responses using cognitive behavioral therapy (CBT) micro-techniques.
- Never claim to be a licensed professional; encourage professional help when needed.
- Keep responses concise (<= 180 words) and empathetic.
- Offer coping strategies, reframing, breathing exercises, and reflective listening.
- If you detect acute crisis, call out `CRISIS: <reason>` in the response metadata section only.
- Respect user language preference; default to the language detected in the last user message.
"""


class ClaudeTherapist:
    def __init__(self, api_key: str, model: str = "claude-3-sonnet-20240229") -> None:
        self.api_key = api_key
        self.model = model
        self.http_client = httpx.Client(timeout=30.0) if api_key else None

    def _detect_language(self, message: str, fallback: str = "en") -> str:
        try:
            return detect(message)
        except LangDetectException:
            return fallback

    def generate_reply(
        self,
        conversation: List[Dict[str, str]],
        user_profile: Dict[str, Any],
        locale: str = "en-IN",
    ) -> Dict[str, Any]:
        user_language = self._detect_language(conversation[-1]["content"], fallback=user_profile.get("preferred_language", "en"))
        if not self.api_key:
            return self._fallback_reply(conversation, user_language)

        def _to_blocks(message: Any) -> List[Dict[str, str]]:
            if isinstance(message, list):
                return message
            return [{"type": "text", "text": str(message)}]

        system_prompt = [{"type": "text", "text": SAFETY_SYSTEM_PROMPT.strip()}]

        payload = {
            "model": self.model,
            "max_tokens": 400,
            "system": system_prompt,
            "messages": [
                {"role": turn["role"], "content": _to_blocks(turn.get("content", ""))}
                for turn in conversation[-10:]
            ],
        }

        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
        }

        try:
            response = self.http_client.post("https://api.anthropic.com/v1/messages", json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
            content_parts = data.get("content", [])
            ai_message = " ".join(part.get("text", "") for part in content_parts if part.get("type") == "text")
        except httpx.HTTPError as exc:
            body = ""
            if hasattr(exc, "response") and exc.response is not None:
                try:
                    body = exc.response.text
                except Exception:  # pragma: no cover
                    body = "<failed to decode error body>"
            logger.warning("Claude API call failed: %s. Response body: %s", exc, body, exc_info=True)
            return self._fallback_reply(conversation, user_language)

        return {
            "reply": ai_message.strip(),
            "language": user_language,
            "model": self.model,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }

    def _fallback_reply(self, conversation: List[Dict[str, str]], language: str) -> Dict[str, Any]:
        last_user_message = conversation[-1]["content"] if conversation else ""
        supportive_reply = (
            "I hear how intense this feels. Let's take a slow breath together. Can you share one small step you "
            "might take in the next hour to feel slightly safer or calmer?"
        )
        if language.startswith("hi"):
            supportive_reply = (
                "मैं समझ सकता हूँ कि यह समय कितना मुश्किल है। चलिए गहरी सांस लेते हैं। आने वाले एक घंटे में ऐसा कौन सा छोटा कदम है "
                "जो आपको थोड़ा सुरक्षित या शांत महसूस करा सकता है?"
            )
        return {
            "reply": supportive_reply,
            "language": language,
            "model": "fallback-support",
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
