"""Tes util SRT/VTT (logika murni, tanpa GPU)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.srt import format_timestamp, segments_to_srt, segments_to_vtt, render  # noqa: E402

SEGMENTS = [
    {"start": 0.0, "end": 2.5, "text": "Halo semuanya"},
    {"start": 2.5, "end": 5.0, "text": "selamat datang"},
]


def test_format_timestamp_srt():
    assert format_timestamp(0) == "00:00:00,000"
    assert format_timestamp(1.5) == "00:00:01,500"
    assert format_timestamp(3661.234) == "01:01:01,234"


def test_format_timestamp_vtt_separator():
    assert format_timestamp(1.5, ".") == "00:00:01.500"


def test_format_timestamp_negative_failsafe():
    assert format_timestamp(-5) == "00:00:00,000"


def test_segments_to_srt():
    out = segments_to_srt(SEGMENTS)
    assert "1\n00:00:00,000 --> 00:00:02,500\nHalo semuanya" in out
    assert "2\n00:00:02,500 --> 00:00:05,000\nselamat datang" in out


def test_segments_to_vtt():
    out = segments_to_vtt(SEGMENTS)
    assert out.startswith("WEBVTT")
    assert "00:00:00.000 --> 00:00:02.500" in out


def test_render_dispatch():
    assert render(SEGMENTS, "srt").strip().startswith("1")
    assert render(SEGMENTS, "vtt").startswith("WEBVTT")


def test_render_invalid_format():
    try:
        render(SEGMENTS, "txt")
    except ValueError:
        return
    raise AssertionError("harusnya ValueError untuk format tak didukung")


def test_empty_segments():
    assert segments_to_srt([]) == ""
    assert segments_to_vtt([]).startswith("WEBVTT")
