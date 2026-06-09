"""Tes skema Pydantic."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.schemas import TranscriptSegment, TranscriptionResponse  # noqa: E402


def test_segment_valid():
    seg = TranscriptSegment(start=0.0, end=1.5, text="hai")
    assert seg.end == 1.5


def test_segment_rejects_negative():
    try:
        TranscriptSegment(start=-1, end=1, text="x")
    except Exception:
        return
    raise AssertionError("start negatif harusnya ditolak")


def test_transcription_response_defaults():
    resp = TranscriptionResponse(text="halo dunia")
    assert resp.segments == []
    assert resp.summary is None
    dumped = resp.model_dump()
    assert dumped["text"] == "halo dunia"


def test_transcription_response_with_segments():
    resp = TranscriptionResponse(
        text="a b",
        segments=[{"start": 0, "end": 1, "text": "a"}, {"start": 1, "end": 2, "text": "b"}],
        language="id",
    )
    assert len(resp.segments) == 2
    assert resp.segments[0].text == "a"
