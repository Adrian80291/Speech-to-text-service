"""Tes parsing konfigurasi dari environment."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.config import get_settings  # noqa: E402


def test_defaults():
    s = get_settings(env={})
    assert s.model_id == "openai/whisper-large-v3"
    assert s.device == "auto"
    assert s.max_upload_mb == 100
    assert s.enable_summary is False
    assert s.hf_token is None


def test_overrides_and_types():
    s = get_settings(env={
        "WHISPER_MODEL": "openai/whisper-small",
        "DEVICE": "CUDA",
        "MAX_UPLOAD_MB": "250",
        "ENABLE_SUMMARY": "true",
        "HF_TOKEN": "hf_abc",
    })
    assert s.model_id == "openai/whisper-small"
    assert s.device == "cuda"          # dinormalisasi ke lowercase
    assert s.max_upload_mb == 250
    assert s.enable_summary is True
    assert s.hf_token == "hf_abc"
    assert s.max_upload_bytes == 250 * 1024 * 1024


def test_bad_int_falls_back():
    s = get_settings(env={"MAX_UPLOAD_MB": "abc"})
    assert s.max_upload_mb == 100
