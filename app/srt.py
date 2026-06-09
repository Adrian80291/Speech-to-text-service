"""Utilitas pembentukan subtitle SRT & VTT dari segmen transkrip.

Logika murni (tanpa dependensi) sehingga mudah diuji.
"""
from __future__ import annotations

from typing import Dict, List, Sequence

Segment = Dict[str, object]


def format_timestamp(seconds: float, decimal_sep: str = ",") -> str:
    """Format detik -> 'HH:MM:SS,mmm' (SRT) atau 'HH:MM:SS.mmm' (VTT)."""
    if seconds is None or seconds < 0:
        seconds = 0.0
    total_ms = int(round(float(seconds) * 1000))
    hours, rem = divmod(total_ms, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, millis = divmod(rem, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}{decimal_sep}{millis:03d}"


def _clean_text(text: object) -> str:
    return str(text or "").strip()


def segments_to_srt(segments: Sequence[Segment]) -> str:
    """Bentuk string SRT dari daftar segmen {start, end, text}."""
    blocks: List[str] = []
    for idx, seg in enumerate(segments, start=1):
        start = format_timestamp(seg.get("start", 0.0), ",")
        end = format_timestamp(seg.get("end", 0.0), ",")
        text = _clean_text(seg.get("text"))
        blocks.append(f"{idx}\n{start} --> {end}\n{text}")
    return "\n\n".join(blocks) + ("\n" if blocks else "")


def segments_to_vtt(segments: Sequence[Segment]) -> str:
    """Bentuk string WebVTT dari daftar segmen {start, end, text}."""
    lines: List[str] = ["WEBVTT", ""]
    for seg in segments:
        start = format_timestamp(seg.get("start", 0.0), ".")
        end = format_timestamp(seg.get("end", 0.0), ".")
        text = _clean_text(seg.get("text"))
        lines.append(f"{start} --> {end}")
        lines.append(text)
        lines.append("")
    return "\n".join(lines)


def render(segments: Sequence[Segment], fmt: str) -> str:
    """Render segmen ke format yang diminta: 'srt' atau 'vtt'."""
    fmt = (fmt or "").lower()
    if fmt == "srt":
        return segments_to_srt(segments)
    if fmt == "vtt":
        return segments_to_vtt(segments)
    raise ValueError(f"Format tidak didukung: {fmt!r}")
