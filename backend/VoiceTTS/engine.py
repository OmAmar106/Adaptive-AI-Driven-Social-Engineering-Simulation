"""Lazy, reusable Kokoro speech engine and public API."""

from collections.abc import Callable
from pathlib import Path
import threading
import uuid

from .audio_utils import join_audio, save_wav, split_text, to_numpy
from .config import TTSConfig
from .exceptions import (
    AudioGenerationError, EmptyTextError, InvalidOutputFormatError,
    ModelLoadingError, TextTooLongError, UnsupportedLanguageError,
    UnsupportedVoiceError, VoiceTTSError,
)
from .schemas import LANGUAGES, canonical_language


PipelineFactory = Callable[[str, str, str | None], object]


def _kokoro_factory(language_code: str, model_name: str, device: str | None) -> object:
    try:
        from kokoro import KPipeline
    except ImportError as exc:
        raise ModelLoadingError(
            "Kokoro is not installed. Install backend/VoiceTTS/requirements.txt "
            "with Python 3.10-3.13."
        ) from exc
    try:
        return KPipeline(lang_code=language_code, repo_id=model_name, device=device)
    except Exception as exc:
        raise ModelLoadingError(f"Could not load Kokoro model on {device or 'auto'}: {exc}") from exc


class KokoroEngine:
    """Thread-safe engine that caches one Kokoro pipeline per language."""

    def __init__(self, config: TTSConfig | None = None, pipeline_factory: PipelineFactory | None = None):
        self.config = config or TTSConfig()
        self._pipeline_factory = pipeline_factory or _kokoro_factory
        self._pipelines: dict[str, object] = {}
        self._lock = threading.RLock()

    @property
    def loaded_pipeline_count(self) -> int:
        return len(self._pipelines)

    def _pipeline(self, language: str) -> object:
        with self._lock:
            if language not in self._pipelines:
                definition = LANGUAGES[language]
                device = None if self.config.device == "auto" else self.config.device
                self._pipelines[language] = self._pipeline_factory(
                    definition.kokoro_code, self.config.model_name, device
                )
            return self._pipelines[language]

    def generate(self, text: str, voice: str = "default", language: str = "en", output_format: str = "wav") -> str:
        if not isinstance(text, str) or not text.strip():
            raise EmptyTextError("Text must contain at least one non-whitespace character")
        text = text.strip()
        if len(text) > self.config.max_input_chars:
            raise TextTooLongError(
                f"Text has {len(text)} characters; maximum is {self.config.max_input_chars}"
            )
        language = canonical_language(language or self.config.default_language)
        if language not in LANGUAGES:
            raise UnsupportedLanguageError(
                f"Unsupported language '{language}'. Supported: {', '.join(LANGUAGES)}"
            )
        definition = LANGUAGES[language]
        selected_voice = self.config.default_voice if voice == "default" else voice.strip().lower()
        if voice == "default" and selected_voice not in definition.voices:
            selected_voice = definition.default_voice
        if selected_voice not in definition.voices:
            raise UnsupportedVoiceError(
                f"Voice '{selected_voice}' is unavailable for {language}. "
                f"Available: {', '.join(definition.voices)}"
            )
        if output_format.strip().lower() != "wav":
            raise InvalidOutputFormatError("Only lossless WAV output is currently supported")

        try:
            pipeline = self._pipeline(language)
            parts = []
            with self._lock:
                for chunk in split_text(text, self.config.max_chunk_chars):
                    results = pipeline(chunk, voice=selected_voice, speed=self.config.speed, split_pattern=None)
                    for result in results:
                        audio = getattr(result, "audio", None)
                        if audio is None and isinstance(result, (tuple, list)) and len(result) >= 3:
                            audio = result[2]
                        if audio is not None:
                            parts.append(to_numpy(audio))
            combined = join_audio(parts, self.config.sample_rate, self.config.pause_ms)
        except VoiceTTSError:
            raise
        except Exception as exc:
            raise AudioGenerationError(f"Speech generation failed: {exc}") from exc

        destination = self.config.output_dir / f"speech_{uuid.uuid4().hex}.wav"
        save_wav(destination, combined, self.config.sample_rate)
        return str(destination.resolve())


_default_engine: KokoroEngine | None = None
_default_lock = threading.Lock()


def _get_default_engine() -> KokoroEngine:
    global _default_engine
    if _default_engine is None:
        with _default_lock:
            if _default_engine is None:
                _default_engine = KokoroEngine()
    return _default_engine


def generate_speech(text: str, voice: str = "default", language: str = "en", output_format: str = "wav") -> str:
    """Generate speech and return the absolute path of a non-empty WAV file."""
    if language.strip().lower().replace("_", "-") in {"en-in", "indian-english"}:
        from .indian_engine import generate_indian_speech
        return generate_indian_speech(text, voice, output_format)
    return _get_default_engine().generate(text, voice, language, output_format)
