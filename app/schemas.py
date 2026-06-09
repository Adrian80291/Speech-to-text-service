"""Skema request/response (Pydantic v2)."""
from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class TranscriptSegment(BaseModel):
    start: float = Field(..., ge=0, description="Waktu mulai (detik)")
    end: float = Field(..., ge=0, description="Waktu selesai (detik)")
    text: str = Field(..., description="Teks segmen")


class TranscriptionResponse(BaseModel):
    language: Optional[str] = Field(None, description="Bahasa terdeteksi/dipakai")
    duration: Optional[float] = Field(None, ge=0, description="Durasi audio (detik)")
    text: str = Field(..., description="Transkrip penuh")
    segments: List[TranscriptSegment] = Field(default_factory=list)
    summary: Optional[str] = Field(None, description="Ringkasan (jika diminta)")


class HealthResponse(BaseModel):
    status: str = "ok"
    model_loaded: bool = False
    device: str = "unknown"


class VersionResponse(BaseModel):
    service: str
    version: str
    model: str


class ErrorResponse(BaseModel):
    detail: str
