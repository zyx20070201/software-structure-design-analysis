import os
import tempfile
import threading
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import JSONResponse
from faster_whisper import WhisperModel


MODEL_SIZE = os.getenv("ASR_MODEL_SIZE", "small")
DEVICE = os.getenv("ASR_DEVICE", "cpu")
COMPUTE_TYPE = os.getenv("ASR_COMPUTE_TYPE", "int8")
BEAM_SIZE = int(os.getenv("ASR_BEAM_SIZE", "5"))

app = FastAPI(title="PP1 faster-whisper ASR", version="1.0.0")

_model: Optional[WhisperModel] = None
_model_lock = threading.Lock()


def get_model() -> WhisperModel:
    global _model
    if _model is None:
        with _model_lock:
            if _model is None:
                _model = WhisperModel(
                    MODEL_SIZE,
                    device=DEVICE,
                    compute_type=COMPUTE_TYPE,
                    download_root=os.getenv("ASR_MODEL_DIR") or None,
                )
    return _model


@app.get("/health")
def health():
    return {
        "ok": True,
        "provider": "faster-whisper",
        "model": MODEL_SIZE,
        "device": DEVICE,
        "computeType": COMPUTE_TYPE,
        "loaded": _model is not None,
    }


@app.post("/transcribe")
async def transcribe(
    file: UploadFile = File(...),
    language: str = Form("auto"),
):
    suffix = Path(file.filename or "audio.webm").suffix or ".webm"
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            temp_path = temp_file.name
            while True:
                chunk = await file.read(1024 * 1024)
                if not chunk:
                    break
                temp_file.write(chunk)

        selected_language = None if not language or language == "auto" else language
        segments_iter, info = get_model().transcribe(
            temp_path,
            language=selected_language,
            beam_size=BEAM_SIZE,
            vad_filter=True,
        )
        segments = [
            {
                "id": f"s{index + 1}",
                "start": float(segment.start),
                "end": float(segment.end),
                "text": segment.text.strip(),
                "source": "faster-whisper",
            }
            for index, segment in enumerate(segments_iter)
            if segment.text and segment.text.strip()
        ]
        return {
            "provider": "faster-whisper",
            "language": getattr(info, "language", selected_language or "auto"),
            "duration": getattr(info, "duration", None),
            "text": "\n".join(segment["text"] for segment in segments),
            "segments": segments,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    finally:
        if temp_path:
            Path(temp_path).unlink(missing_ok=True)


@app.exception_handler(Exception)
async def handle_exception(_request, exc):
    return JSONResponse(status_code=500, content={"detail": str(exc)})
