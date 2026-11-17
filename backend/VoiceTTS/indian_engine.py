"""Optional, expressive Indian-English backend using AI4Bharat Indic Parler-TTS."""

from dataclasses import dataclass, field
import os
from pathlib import Path
import threading
import uuid

from .audio_utils import join_audio, save_wav, split_text, to_numpy
from .config import MODULE_DIR
from .exceptions import (
    AudioGenerationError, EmptyTextError, InvalidOutputFormatError,
    ModelLoadingError, TextTooLongError, UnsupportedLanguageError,
    UnsupportedVoiceError,
)


INDIAN_ENGLISH_VOICES = (
    "thoma", "mary", "swapna", "dinesh", "meera", "jatin", "aakash",
    "sneha", "kabir", "tisha", "priya", "tarun", "gauri", "nisha",
    "raghav", "kavya", "ravi", "vikas", "riya",
    # Built-in speakers in the ungated Parler-TTS Mini model.
    "jon", "lea", "gary", "jenna", "mike", "laura", "karen", "david",
    "jordan", "joy", "james", "eric", "lauren", "rose", "will", "anna",
)

_VOICE_NAMES = {voice: voice.title() for voice in INDIAN_ENGLISH_VOICES}


@dataclass(frozen=True)
class IndianTTSConfig:
    model_name: str = field(default_factory=lambda: os.getenv(
        "AEGIS_TTS_INDIAN_MODEL", "parler-tts/parler-tts-mini-v1"
    ))
    device: str = field(default_factory=lambda: os.getenv("AEGIS_TTS_DEVICE", "auto").lower())
    default_voice: str = field(default_factory=lambda: os.getenv("AEGIS_TTS_INDIAN_VOICE", "jon").lower())
    output_dir: Path = field(default_factory=lambda: Path(os.getenv(
        "AEGIS_TTS_OUTPUT_DIR", str(MODULE_DIR / "generated_audio")
    )).expanduser().resolve())
    max_input_chars: int = field(default_factory=lambda: int(os.getenv("AEGIS_TTS_MAX_CHARS", "10000")))
    max_chunk_chars: int = field(default_factory=lambda: int(os.getenv("AEGIS_TTS_INDIAN_CHUNK_CHARS", "260")))
    pause_ms: int = field(default_factory=lambda: int(os.getenv("AEGIS_TTS_PAUSE_MS", "120")))
    style: str = field(default_factory=lambda: os.getenv(
        "AEGIS_TTS_INDIAN_STYLE",
        "speaks in a natural Indian English accent with warm, conversational, "
        "slightly expressive intonation, subtle emotional variation, a moderate pace, "
        "and balanced pitch. The speech has very clear audio, a close recording, "
        "natural rhythm, and no background noise.",
    ))


class _ParlerRuntime:
    def __init__(self, config: IndianTTSConfig):
        try:
            import torch
            from parler_tts import ParlerTTSForConditionalGeneration
            from transformers import AutoTokenizer
        except ImportError as exc:
            raise ModelLoadingError(
                "Indian-English TTS dependencies are missing. Use a separate environment "
                "and install requirements-indian.txt."
            ) from exc

        if config.device == "cuda" and not torch.cuda.is_available():
            raise ModelLoadingError("CUDA was requested but PyTorch cannot access it")
        self.device = "cuda:0" if config.device == "cuda" or (
            config.device == "auto" and torch.cuda.is_available()
        ) else "cpu"
        try:
            self.model = ParlerTTSForConditionalGeneration.from_pretrained(config.model_name).to(self.device)
            self.prompt_tokenizer = AutoTokenizer.from_pretrained(config.model_name)
            self.description_tokenizer = AutoTokenizer.from_pretrained(
                self.model.config.text_encoder._name_or_path
            )
            self.sample_rate = int(self.model.config.sampling_rate)
        except Exception as exc:
            if config.model_name == "ai4bharat/indic-parler-tts":
                guidance = (
                    "Accept the model conditions at https://huggingface.co/ai4bharat/"
                    "indic-parler-tts and authenticate with `hf auth login`."
                )
            else:
                guidance = "Check the internet connection and available disk/memory. No login is required."
            raise ModelLoadingError(
                f"Could not load Parler-TTS model '{config.model_name}'. {guidance} "
                f"Original error: {exc}"
            ) from exc

    def synthesize(self, text: str, description: str):
        description_inputs = self.description_tokenizer(description, return_tensors="pt").to(self.device)
        prompt_inputs = self.prompt_tokenizer(text, return_tensors="pt").to(self.device)
        generation = self.model.generate(
            input_ids=description_inputs.input_ids,
            attention_mask=description_inputs.attention_mask,
            prompt_input_ids=prompt_inputs.input_ids,
            prompt_attention_mask=prompt_inputs.attention_mask,
        )
        return generation


class IndianEnglishEngine:
    """Lazy singleton-compatible engine for expressive Indian English speech."""

    def __init__(self, config: IndianTTSConfig | None = None, runtime_factory=None):
        self.config = config or IndianTTSConfig()
        self._runtime_factory = runtime_factory or _ParlerRuntime
        self._runtime = None
        self._lock = threading.RLock()

    def _get_runtime(self):
        with self._lock:
            if self._runtime is None:
                self._runtime = self._runtime_factory(self.config)
            return self._runtime

    @property
    def model_loaded(self) -> bool:
        return self._runtime is not None

    def generate(self, text: str, voice: str = "default", language: str = "en-in", output_format: str = "wav") -> str:
        if not isinstance(text, str) or not text.strip():
            raise EmptyTextError("Text must contain at least one non-whitespace character")
        text = text.strip()
        if len(text) > self.config.max_input_chars:
            raise TextTooLongError(
                f"Text has {len(text)} characters; maximum is {self.config.max_input_chars}"
            )
        if language.strip().lower().replace("_", "-") not in {"en-in", "indian-english"}:
            raise UnsupportedLanguageError("IndianEnglishEngine supports only 'en-in'")
        selected_voice = self.config.default_voice if voice == "default" else voice.strip().lower()
        if selected_voice not in INDIAN_ENGLISH_VOICES:
            raise UnsupportedVoiceError(
                f"Unsupported Indian-English voice '{selected_voice}'. Available: "
                + ", ".join(INDIAN_ENGLISH_VOICES)
            )
        if output_format.strip().lower() != "wav":
            raise InvalidOutputFormatError("Only lossless WAV output is currently supported")

        description = f"{_VOICE_NAMES[selected_voice]} {self.config.style}"
        try:
            runtime = self._get_runtime()
            parts = []
            with self._lock:
                for chunk in split_text(text, self.config.max_chunk_chars):
                    parts.append(to_numpy(runtime.synthesize(chunk, description)))
            combined = join_audio(parts, runtime.sample_rate, self.config.pause_ms)
        except ModelLoadingError:
            raise
        except Exception as exc:
            raise AudioGenerationError(f"Indian-English speech generation failed: {exc}") from exc

        destination = self.config.output_dir / f"indian_speech_{uuid.uuid4().hex}.wav"
        save_wav(destination, combined, runtime.sample_rate)
        return str(destination.resolve())


_engine: IndianEnglishEngine | None = None
_engine_lock = threading.Lock()


def generate_indian_speech(text: str, voice: str = "default", output_format: str = "wav") -> str:
    global _engine
    if _engine is None:
        with _engine_lock:
            if _engine is None:
                _engine = IndianEnglishEngine()
    return _engine.generate(text, voice, "en-in", output_format)
