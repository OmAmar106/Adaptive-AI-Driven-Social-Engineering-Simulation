"""Environment-backed VoiceTTS configuration."""

from dataclasses import dataclass, field
import os
from pathlib import Path


MODULE_DIR = Path(__file__).resolve().parent


def _integer(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer") from exc


def _floating(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        return float(raw)
    except ValueError as exc:
        raise ValueError(f"{name} must be a number") from exc


@dataclass(frozen=True)
class TTSConfig:
    model_name: str = field(default_factory=lambda: os.getenv("AEGIS_TTS_MODEL", "hexgrad/Kokoro-82M"))
    device: str = field(default_factory=lambda: os.getenv("AEGIS_TTS_DEVICE", "auto").lower())
    default_language: str = field(default_factory=lambda: os.getenv("AEGIS_TTS_LANGUAGE", "en-us"))
    default_voice: str = field(default_factory=lambda: os.getenv("AEGIS_TTS_VOICE", "af_heart"))
    output_dir: Path = field(default_factory=lambda: Path(os.getenv(
        "AEGIS_TTS_OUTPUT_DIR", str(MODULE_DIR / "generated_audio")
    )).expanduser().resolve())
    max_input_chars: int = field(default_factory=lambda: _integer("AEGIS_TTS_MAX_CHARS", 10_000))
    max_chunk_chars: int = field(default_factory=lambda: _integer("AEGIS_TTS_CHUNK_CHARS", 350))
    sample_rate: int = field(default_factory=lambda: _integer("AEGIS_TTS_SAMPLE_RATE", 24_000))
    pause_ms: int = field(default_factory=lambda: _integer("AEGIS_TTS_PAUSE_MS", 140))
    speed: float = field(default_factory=lambda: _floating("AEGIS_TTS_SPEED", 1.0))

    def __post_init__(self) -> None:
        if self.device not in {"auto", "cpu", "cuda"}:
            raise ValueError("AEGIS_TTS_DEVICE must be auto, cpu, or cuda")
        if min(self.max_input_chars, self.max_chunk_chars, self.sample_rate) <= 0:
            raise ValueError("VoiceTTS numeric limits must be positive")
        if self.pause_ms < 0 or not 0.5 <= self.speed <= 2.0:
            raise ValueError("VoiceTTS pause/speed configuration is invalid")
