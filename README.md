# Whisper Transcribe Service

Production-grade **Speech-to-Text REST API** berbasis [OpenAI Whisper](https://github.com/openai/whisper) via Hugging Face Transformers, dioptimalkan untuk GPU **ROCm**. Unggah audio → dapatkan transkrip, timestamp, dan (opsional) ringkasan otomatis.

## Fitur

- 🎙️ **Transkripsi audio** (wav, mp3, m4a, dll) dengan timestamp per-segmen.
- 📝 **Export SRT & VTT** siap pakai untuk subtitle.
- 🧠 **Ringkasan opsional** lewat endpoint LLM OpenAI-compatible (bisa dimatikan).
- ⚡ **Akselerasi GPU ROCm** (PyTorch) dengan fallback ke CPU.
- 🧱 **Arsitektur modular** — konfigurasi, skema, transcriber, dan API terpisah.
- 🔍 **Observability** — structured logging, endpoint `/health` & `/version`.
- ✅ **Teruji** — unit test untuk logika inti (jalan tanpa GPU).

## Arsitektur

```
  Client ---(multipart/form-data audio)---> FastAPI (app/main.py)
                                              |
                                              v
                                   WhisperTranscriber (app/transcriber.py)
                                              |
                                              v
                                   PyTorch + Transformers @ GPU (ROCm)
                                              |
                          +-------------------+-------------------+
                          v                                       v
                 Transcript + segments                  Summarizer (opsional)
                          |                                       |
                          v                                       v
                  SRT / VTT (app/srt.py)               LLM OpenAI-compatible
```

## Prasyarat

- GPU instance dengan stack **ROCm** terpasang (driver + runtime). CPU juga didukung untuk dev.
- **Docker** (direkomendasikan) atau Python 3.10+.
- Opsional: endpoint LLM OpenAI-compatible untuk fitur ringkasan.

## Quickstart (Docker)

```bash
cp .env.example .env       # sesuaikan konfigurasi bila perlu
docker compose up -d --build
curl http://localhost:8080/health
```

Transkripsi sebuah berkas audio:

```bash
curl -X POST http://localhost:8080/v1/transcribe \
  -F "file=@contoh.mp3" \
  -F "language=id" \
  -F "format=srt"
```

Atau pakai CLI client:

```bash
python3 scripts/transcribe_cli.py contoh.mp3 --language id --format srt
```

## API

| Method | Path | Deskripsi |
|---|---|---|
| `GET` | `/health` | Status service + apakah model sudah dimuat |
| `GET` | `/version` | Versi service & model aktif |
| `POST` | `/v1/transcribe` | Transkripsi audio (multipart `file`) |

**Form fields `/v1/transcribe`:**

| Field | Tipe | Default | Keterangan |
|---|---|---|---|
| `file` | file | — | Berkas audio (wajib) |
| `language` | string | auto | Kode bahasa, mis. `id`, `en` |
| `format` | string | `json` | `json`, `srt`, atau `vtt` |
| `summarize` | bool | `false` | Sertakan ringkasan (butuh LLM aktif) |

Contoh respons `json`:

```json
{
  "language": "id",
  "duration": 42.5,
  "text": "Halo semuanya ...",
  "segments": [
    {"start": 0.0, "end": 3.2, "text": "Halo semuanya"}
  ],
  "summary": null
}
```

## Konfigurasi (env)

Lihat `.env.example`. Variabel utama:

| Variabel | Default | Keterangan |
|---|---|---|
| `WHISPER_MODEL` | `openai/whisper-large-v3` | Model ASR |
| `DEVICE` | `auto` | `auto`, `cuda` (ROCm), atau `cpu` |
| `TORCH_DTYPE` | `float16` | `float16` atau `float32` |
| `MAX_UPLOAD_MB` | `100` | Batas ukuran unggahan |
| `ENABLE_SUMMARY` | `false` | Aktifkan ringkasan LLM |
| `LLM_BASE_URL` | `http://localhost:8000/v1` | Endpoint LLM (jika ringkasan aktif) |
| `LLM_MODEL` | `Qwen/Qwen2.5-7B-Instruct` | Model untuk ringkasan |
| `LOG_LEVEL` | `INFO` | Level logging |
| `PORT` | `8080` | Port HTTP |

> Catatan ROCm: PyTorch mengekspos GPU AMD melalui device API `cuda`, jadi `DEVICE=cuda` adalah pengaturan yang benar pada GPU ber-ROCm.

## Development

```bash
make install      # pasang dependency
make test         # jalankan unit test (tanpa GPU)
make lint         # cek format (jika ruff tersedia)
make run          # jalankan server lokal (uvicorn reload)
```

## Testing

Unit test mencakup logika murni (pembentukan SRT/VTT, validasi skema, parsing konfigurasi) sehingga bisa dijalankan di mesin tanpa GPU:

```bash
python3 -m pytest -q        # bila pytest tersedia
# atau tanpa pytest:
python3 tests/run_tests.py
```

## Deployment

Service dikemas sebagai container. Pada host GPU ber-ROCm, container diberi akses device `/dev/kfd` dan `/dev/dri` (lihat `docker-compose.yml`). Untuk hemat biaya, matikan/stop instance saat tidak dipakai.

## Lisensi

MIT. Patuhi pula lisensi model Whisper dan dependensi terkait.
