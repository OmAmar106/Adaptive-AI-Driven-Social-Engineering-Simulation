"""Generate one complete spoken WAV from a sentence or paragraph.

Run from the repository root:
    python -m backend.VoiceTTS.generate_audio

Edit TEXT, VOICE, and LANGUAGE below before running.
"""

from pathlib import Path

from . import VoiceTTSError, generate_speech


# Replace this content with the sentence or paragraph you want spoken.
TEXT = """
क्या यह आवाज़ हिंदी एडिशन में काम करेगी?
""".strip()

# Lightweight options (Kokoro-82M; no multi-gigabyte Parler download):
# Standard English:        LANGUAGE = "en", VOICE = "af_heart"
# Hindi/Hinglish tone:     LANGUAGE = "hi", VOICE = "hm_omega"
# Hindi female voice:      LANGUAGE = "hi", VOICE = "hf_alpha"
LANGUAGE = "hi"
VOICE = "hf_alpha"


def main() -> int:
    try:
        audio_path = Path(
            generate_speech(
                text=TEXT,
                voice=VOICE,
                language=LANGUAGE,
                output_format="wav",
            )
        )
    except VoiceTTSError as exc:
        print(f"Audio generation failed: {exc}")
        return 1

    print("Audio generated successfully.")
    print(f"File: {audio_path}")
    print(f"Size: {audio_path.stat().st_size:,} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
