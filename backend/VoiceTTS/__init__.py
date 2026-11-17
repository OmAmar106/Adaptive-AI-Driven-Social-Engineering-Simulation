"""Independent text-to-speech support for AegisPhish."""

from .engine import generate_speech
from .indian_engine import generate_indian_speech
from .exceptions import VoiceTTSError

__all__ = ["generate_speech", "generate_indian_speech", "VoiceTTSError"]
