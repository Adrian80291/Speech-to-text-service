#!/usr/bin/env python3
"""CLI client untuk Whisper Transcribe Service.

Contoh:
    python3 scripts/transcribe_cli.py audio.mp3 --language id --format srt
    BASE=http://<IP>:8080 python3 scripts/transcribe_cli.py audio.wav --summarize
"""
import argparse
import os
import sys

try:
    import requests
except ImportError:
    sys.exit("Install dulu: pip install requests")


def main():
    ap = argparse.ArgumentParser(description="Client transkripsi audio")
    ap.add_argument("audio", help="path berkas audio")
    ap.add_argument("--base", default=os.environ.get("BASE", "http://localhost:8080"))
    ap.add_argument("--language", default=None)
    ap.add_argument("--format", default="json", choices=["json", "srt", "vtt"])
    ap.add_argument("--summarize", action="store_true")
    ap.add_argument("--output", default=None, help="simpan hasil ke berkas")
    args = ap.parse_args()

    if not os.path.exists(args.audio):
        sys.exit(f"Berkas tidak ditemukan: {args.audio}")

    url = args.base.rstrip("/") + "/v1/transcribe"
    data = {"format": args.format, "summarize": str(args.summarize).lower()}
    if args.language:
        data["language"] = args.language

    with open(args.audio, "rb") as fh:
        files = {"file": (os.path.basename(args.audio), fh)}
        print(f">> POST {url} ({args.format})")
        resp = requests.post(url, data=data, files=files, timeout=600)

    if resp.status_code != 200:
        sys.exit(f"Error {resp.status_code}: {resp.text}")

    out = resp.text
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(out)
        print(f">> Disimpan ke {args.output}")
    else:
        print(out)


if __name__ == "__main__":
    main()
