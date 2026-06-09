"""Konfigurasi service, dibaca dari environment variables.

Sengaja tidak bergantung pada pustaka eksternal agar bisa diuji di mesin mana pun.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional


def _as_bool(value: str) -> bool:
    return str(value).strip().lower() in {"1", "true", "yes", "on"}


def _as_int(value: str, default: int) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


@dataclass(frozen=True)
class Settings:
    model_id: str
    device: str          # auto | cuda | cpu
    torch_dtype: str     # float16 | float32
    max_upload_mb: int
    port: int
    log_level: str
    enable_summary: bool
    llm_base_url: str
    llm_model: str
    hf_token: Optional[str]

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024


def get_settings(env: Optional[dict] = None) -> Settings:
    """Bangun Settings dari environment (atau dict yang diberikan untuk pengujian)."""
    e = os.environ if env is None else env
    return Settings(
        model_id=e.get("WHISPER_MODEL", "openai/whisper-large-v3"),
        device=e.get("DEVICE", "auto").strip().lower(),
        torch_dtype=e.get("TORCH_DTYPE", "float16").strip().lower(),
        max_upload_mb=_as_int(e.get("MAX_UPLOAD_MB", "100"), 100),
        port=_as_int(e.get("PORT", "8080"), 8080),
        log_level=e.get("LOG_LEVEL", "INFO").strip().upper(),
        enable_summary=_as_bool(e.get("ENABLE_SUMMARY", "false")),
        llm_base_url=e.get("LLM_BASE_URL", "http://localhost:8000/v1"),
        llm_model=e.get("LLM_MODEL", "Qwen/Qwen2.5-7B-Instruct"),
        hf_token=e.get("HF_TOKEN") or None,
    )
