"""FastAPI app untuk Whisper Transcribe Service."""
from __future__ import annotations

import logging
import os
import tempfile
from contextlib import asynccontextmanager

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import JSONResponse, PlainTextResponse

from app import __version__
from app.config import get_settings
from app.logging_config import configure_logging
from app.schemas import (
    HealthResponse,
    TranscriptionResponse,
    VersionResponse,
)
from app import srt as srt_util
from app.transcriber import WhisperTranscriber
from app.summarizer import Summarizer

settings = get_settings()
configure_logging(settings.log_level)
logger = logging.getLogger("whisper.api")

SUPPORTED_FORMATS = {"json", "srt", "vtt"}


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.transcriber = WhisperTranscriber(
        model_id=settings.model_id,
        device=settings.device,
        torch_dtype=settings.torch_dtype,
    )
    app.state.summarizer = (
        Summarizer(settings.llm_base_url, settings.llm_model)
        if settings.enable_summary
        else None
    )
    # Pemuatan model dilakukan lazy pada permintaan pertama agar startup cepat.
    logger.info("Service siap (model akan dimuat saat permintaan pertama).")
    yield
    logger.info("Service dimatikan.")


app = FastAPI(
    title="Whisper Transcribe Service",
    version=__version__,
    description="Speech-to-Text REST API berbasis Whisper, dioptimalkan untuk GPU ROCm.",
    lifespan=lifespan,
)


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    transcriber: WhisperTranscriber = app.state.transcriber
    return HealthResponse(
        status="ok",
        model_loaded=transcriber.is_loaded,
        device=transcriber.resolved_device,
    )


@app.get("/version", response_model=VersionResponse)
def version() -> VersionResponse:
    return VersionResponse(
        service="whisper-transcribe-service",
        version=__version__,
        model=settings.model_id,
    )


@app.post("/v1/transcribe")
async def transcribe(
    file: UploadFile = File(...),
    language: str | None = Form(default=None),
    format: str = Form(default="json"),
    summarize: bool = Form(default=False),
):
    fmt = (format or "json").lower()
    if fmt not in SUPPORTED_FORMATS:
        raise HTTPException(status_code=400, detail=f"format harus salah satu dari {sorted(SUPPORTED_FORMATS)}")

    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="berkas audio kosong")
    if len(data) > settings.max_upload_bytes:
        raise HTTPException(status_code=413, detail=f"berkas melebihi batas {settings.max_upload_mb} MB")

    suffix = os.path.splitext(file.filename or "")[1] or ".bin"
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(data)
            tmp_path = tmp.name

        transcriber: WhisperTranscriber = app.state.transcriber
        try:
            result = transcriber.transcribe(tmp_path, language=language)
        except Exception as exc:  # noqa: BLE001
            logger.exception("Transkripsi gagal")
            raise HTTPException(status_code=500, detail=f"transkripsi gagal: {exc}") from exc

        if fmt in {"srt", "vtt"}:
            body = srt_util.render(result["segments"], fmt)
            media = "application/x-subrip" if fmt == "srt" else "text/vtt"
            return PlainTextResponse(content=body, media_type=media)

        summary = None
        if summarize:
            summarizer: Summarizer | None = app.state.summarizer
            if summarizer is None:
                raise HTTPException(status_code=400, detail="ringkasan dinonaktifkan (ENABLE_SUMMARY=false)")
            summary = summarizer.summarize(result["text"])

        response = TranscriptionResponse(
            language=result.get("language"),
            duration=result.get("duration"),
            text=result["text"],
            segments=result["segments"],
            summary=summary,
        )
        return JSONResponse(content=response.model_dump())
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.unlink(tmp_path)
