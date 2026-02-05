"""
Transcription module — uses OpenAI Whisper locally.
No API key needed, no usage caps, no internet required after model download.
"""

import whisper


# Cache the model so repeated calls don't reload from disk.
_MODEL_CACHE: dict[str, whisper.Whisper] = {}


def load_model(model_name: str = "base") -> whisper.Whisper:
    """Load (and cache) a Whisper model.

    Available sizes: tiny, base, small, medium, large, large-v2, large-v3.
    Larger models are more accurate but slower and need more VRAM / RAM.
    """
    if model_name not in _MODEL_CACHE:
        print(f"[transcriber] Loading Whisper model '{model_name}' …")
        _MODEL_CACHE[model_name] = whisper.load_model(model_name)
    return _MODEL_CACHE[model_name]


def transcribe(audio_path: str, model_name: str = "base",
               language: str | None = None) -> dict:
    """Transcribe an audio file and return the full Whisper result dict.

    Parameters
    ----------
    audio_path : str
        Path to a WAV / MP3 / M4A / etc. file.
    model_name : str
        Whisper model size (see ``load_model``).
    language : str | None
        ISO-639-1 code (e.g. ``"en"``).  ``None`` = auto-detect.

    Returns
    -------
    dict
        Whisper result with keys ``text``, ``segments``, ``language``.
    """
    model = load_model(model_name)
    print(f"[transcriber] Transcribing: {audio_path}")
    options: dict = {}
    if language:
        options["language"] = language
    result = model.transcribe(audio_path, **options)
    print(f"[transcriber] Done — detected language: {result.get('language')}")
    return result
