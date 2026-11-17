"""Public exception hierarchy for VoiceTTS."""


class VoiceTTSError(Exception):
    """Base class for all expected VoiceTTS errors."""


class EmptyTextError(VoiceTTSError):
    pass


class TextTooLongError(VoiceTTSError):
    pass


class UnsupportedLanguageError(VoiceTTSError):
    pass


class UnsupportedVoiceError(VoiceTTSError):
    pass


class InvalidOutputFormatError(VoiceTTSError):
    pass


class ModelLoadingError(VoiceTTSError):
    pass


class AudioGenerationError(VoiceTTSError):
    pass


class AudioSavingError(VoiceTTSError):
    pass
