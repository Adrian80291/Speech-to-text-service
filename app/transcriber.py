"""Pembungkus model Whisper (Transformers ASR pipeline).

Impor pustaka berat (torch/transformers) ditunda hingga load() dipanggil,
sehingga modul lain & test tetap ringan.
"""
from __future__ import annotations

import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class WhisperTranscriber:
    def __init__(
        self,
        model_id: str,
        device: str = "auto",
        torch_dtype: str = "float16",
    ) -> None:
        self.model_id = model_id
        self.requested_device = device
        self.torch_dtype = torch_dtype
        self._pipe = None
        self.resolved_device = "cpu"

    @property
    def is_loaded(self) -> bool:
        return self._pipe is not None

    def load(self) -> None:
        """Muat model ke device. ROCm diakses lewat device API 'cuda'."""
        import torch
        from transformers import pipeline

        use_cuda = torch.cuda.is_available()
        if self.requested_device == "cpu":
            use_cuda = False
        elif self.requested_device == "cuda" and not use_cuda:
            logger.warning("DEVICE=cuda diminta tapi GPU tidak terdeteksi; fallback ke CPU")

        device_index = 0 if use_cuda else -1
        self.resolved_device = "cuda" if use_cuda else "cpu"
        dtype = torch.float16 if (self.torch_dtype == "float16" and use_cuda) else torch.float32

        logger.info("Memuat model %s ke %s (dtype=%s)", self.model_id, self.resolved_device, dtype)
        self._pipe = pipeline(
            task="automatic-speech-recognition",
            model=self.model_id,
            torch_dtype=dtype,
            device=device_index,
            chunk_length_s=30,
            return_timestamps=True,
        )
        logger.info("Model siap.")

    def transcribe(self, audio_path: str, language: Optional[str] = None) -> Dict[str, object]:
        """Transkripsi sebuah berkas audio menjadi teks + segmen."""
        if not self.is_loaded:
            self.load()

        generate_kwargs: Dict[str, object] = {}
        if language:
            generate_kwargs["language"] = language

        result = self._pipe(  # type: ignore[misc]
            audio_path,
            return_timestamps=True,
            generate_kwargs=generate_kwargs or None,
        )
        return self._normalize(result, language)

    @staticmethod
    def _normalize(result: Dict[str, object], language: Optional[str]) -> Dict[str, object]:
        text = str(result.get("text", "")).strip()
        segments: List[Dict[str, object]] = []
        duration = 0.0
        for chunk in result.get("chunks", []) or []:
            ts = chunk.get("timestamp") or (None, None)
            start = float(ts[0]) if ts[0] is not None else 0.0
            end = float(ts[1]) if ts[1] is not None else start
            duration = max(duration, end)
            segments.append({"start": start, "end": end, "text": str(chunk.get("text", "")).strip()})
        return {
            "language": language,
            "duration": round(duration, 3) if duration else None,
            "text": text,
            "segments": segments,
        }
