"""Ringkasan transkrip opsional via endpoint LLM OpenAI-compatible."""
from __future__ import annotations

import logging
from typing import Optional

logger = logging.getLogger(__name__)

_SYSTEM = (
    "Kamu asisten yang merangkum transkrip audio secara ringkas, "
    "akurat, dan dalam Bahasa Indonesia. Sertakan poin-poin penting."
)


class Summarizer:
    def __init__(self, base_url: str, model: str, api_key: str = "EMPTY") -> None:
        self.base_url = base_url
        self.model = model
        self.api_key = api_key
        self._client = None

    def _ensure_client(self):
        if self._client is None:
            from openai import OpenAI
            self._client = OpenAI(base_url=self.base_url, api_key=self.api_key)
        return self._client

    def summarize(self, text: str, max_tokens: int = 400) -> Optional[str]:
        text = (text or "").strip()
        if not text:
            return None
        try:
            client = self._ensure_client()
            resp = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": _SYSTEM},
                    {"role": "user", "content": f"Ringkas transkrip berikut:\n\n{text}"},
                ],
                max_tokens=max_tokens,
                temperature=0.3,
            )
            return resp.choices[0].message.content.strip()
        except Exception as exc:  # noqa: BLE001
            logger.error("Ringkasan gagal: %s", exc)
            return None
