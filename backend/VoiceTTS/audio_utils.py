"""Sentence chunking and lossless WAV assembly helpers."""

from pathlib import Path
import re
import wave

import numpy as np

from .exceptions import AudioSavingError


_SENTENCE_BOUNDARY = re.compile(r"(?<=[.!?])\s+")


def split_text(text: str, max_chars: int) -> list[str]:
    """Split text near sentence/word boundaries without losing content."""
    chunks: list[str] = []
    for sentence in _SENTENCE_BOUNDARY.split(text.strip()):
        sentence = sentence.strip()
        while len(sentence) > max_chars:
            cut = sentence.rfind(" ", 0, max_chars + 1)
            if cut < max_chars // 2:
                cut = max_chars
            chunks.append(sentence[:cut].strip())
            sentence = sentence[cut:].strip()
        if not sentence:
            continue
        if chunks and len(chunks[-1]) + len(sentence) + 1 <= max_chars:
            chunks[-1] += " " + sentence
        else:
            chunks.append(sentence)
    return chunks


def to_numpy(audio: object) -> np.ndarray:
    """Convert a torch tensor or array-like model result to mono float32."""
    value = audio
    if hasattr(value, "detach"):
        value = value.detach()
    if hasattr(value, "cpu"):
        value = value.cpu()
    if hasattr(value, "numpy"):
        value = value.numpy()
    array = np.asarray(value, dtype=np.float32).squeeze()
    if array.ndim != 1 or array.size == 0 or not np.isfinite(array).all():
        raise ValueError("The model returned invalid audio samples")
    peak = float(np.max(np.abs(array)))
    if peak > 1.0:
        array = array / peak
    return array


def join_audio(parts: list[np.ndarray], sample_rate: int, pause_ms: int) -> np.ndarray:
    if not parts:
        raise ValueError("No audio chunks were generated")
    silence = np.zeros(round(sample_rate * pause_ms / 1000), dtype=np.float32)
    combined: list[np.ndarray] = []
    for index, part in enumerate(parts):
        if index and silence.size:
            combined.append(silence)
        combined.append(part)
    return np.concatenate(combined)


def save_wav(path: Path, audio: np.ndarray, sample_rate: int) -> None:
    """Atomically save normalized mono PCM16 WAV audio."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp.wav")
    pcm = (np.clip(audio, -1.0, 1.0) * 32767).astype("<i2")
    try:
        with wave.open(str(temporary), "wb") as output:
            output.setnchannels(1)
            output.setsampwidth(2)
            output.setframerate(sample_rate)
            output.writeframes(pcm.tobytes())
        temporary.replace(path)
        if not path.is_file() or path.stat().st_size <= 44:
            raise OSError("saved WAV is empty")
    except Exception as exc:
        temporary.unlink(missing_ok=True)
        raise AudioSavingError(f"Could not save audio file: {exc}") from exc
