"""Mocked automated checks and opt-in real Kokoro inference.

Run mocked tests:  python -m backend.VoiceTTS.check
Run real inference: python -m backend.VoiceTTS.check --real
"""

import argparse
from dataclasses import replace
from pathlib import Path
import tempfile
import unittest

import numpy as np

from .config import TTSConfig
from .engine import KokoroEngine, generate_speech
from .indian_engine import IndianEnglishEngine, IndianTTSConfig
from .exceptions import (
    EmptyTextError, InvalidOutputFormatError, TextTooLongError,
    UnsupportedLanguageError, UnsupportedVoiceError,
)


class FakeResult:
    def __init__(self):
        time = np.linspace(0, 0.08, 1920, endpoint=False)
        self.audio = (0.15 * np.sin(2 * np.pi * 220 * time)).astype(np.float32)


class FakePipeline:
    def __init__(self):
        self.calls: list[str] = []

    def __call__(self, text, **_kwargs):
        self.calls.append(text)
        return iter([FakeResult()])


class Factory:
    def __init__(self):
        self.loads = 0
        self.pipeline = FakePipeline()

    def __call__(self, _language, _model, _device):
        self.loads += 1
        return self.pipeline


class VoiceTTSTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        config = replace(
            TTSConfig(), output_dir=Path(self.temporary.name),
            max_input_chars=1000, max_chunk_chars=80,
        )
        self.factory = Factory()
        self.engine = KokoroEngine(config, self.factory)

    def tearDown(self):
        self.temporary.cleanup()

    def test_success_creates_nonempty_wav(self):
        path = Path(self.engine.generate("Authorized awareness simulation."))
        self.assertTrue(path.is_file())
        self.assertGreater(path.stat().st_size, 44)
        self.assertEqual(path.read_bytes()[:4], b"RIFF")

    def test_empty_input_rejected(self):
        with self.assertRaises(EmptyTextError):
            self.engine.generate("   ")

    def test_excessive_input_rejected(self):
        with self.assertRaises(TextTooLongError):
            self.engine.generate("x" * 1001)

    def test_invalid_voice_rejected(self):
        with self.assertRaises(UnsupportedVoiceError):
            self.engine.generate("Hello", voice="real_person_clone")

    def test_unsupported_language_rejected(self):
        with self.assertRaises(UnsupportedLanguageError):
            self.engine.generate("Hello", language="xx")

    def test_invalid_format_rejected(self):
        with self.assertRaises(InvalidOutputFormatError):
            self.engine.generate("Hello", output_format="mp3")

    def test_long_text_is_chunked(self):
        text = "First sentence has several words. " * 12
        self.engine.generate(text)
        self.assertGreater(len(self.factory.pipeline.calls), 1)
        self.assertTrue(all(len(chunk) <= 80 for chunk in self.factory.pipeline.calls))

    def test_consecutive_requests_are_unique_and_reuse_model(self):
        first = self.engine.generate("First request.")
        second = self.engine.generate("Second request.")
        self.assertNotEqual(first, second)
        self.assertEqual(self.factory.loads, 1)
        self.assertEqual(self.engine.loaded_pipeline_count, 1)


class FakeIndianRuntime:
    sample_rate = 24_000

    def __init__(self, _config):
        self.calls = []

    def synthesize(self, text, description):
        self.calls.append((text, description))
        return FakeResult().audio


class IndianEnglishTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        config = replace(
            IndianTTSConfig(), output_dir=Path(self.temporary.name), max_chunk_chars=80
        )
        self.loads = 0

        def factory(factory_config):
            self.loads += 1
            return FakeIndianRuntime(factory_config)

        self.engine = IndianEnglishEngine(config, factory)

    def tearDown(self):
        self.temporary.cleanup()

    def test_indian_voice_uses_human_style_and_creates_audio(self):
        path = Path(self.engine.generate("Hello from AegisPhish.", voice="mary"))
        self.assertGreater(path.stat().st_size, 44)
        description = self.engine._runtime.calls[0][1]
        self.assertIn("Indian English accent", description)
        self.assertIn("conversational", description)

    def test_indian_model_is_reused(self):
        self.engine.generate("First Indian English request.")
        self.engine.generate("Second Indian English request.")
        self.assertEqual(self.loads, 1)
        self.assertTrue(self.engine.model_loaded)

    def test_invalid_indian_voice_is_rejected_before_loading(self):
        with self.assertRaises(UnsupportedVoiceError):
            self.engine.generate("Hello", voice="celebrity_clone")
        self.assertEqual(self.loads, 0)


def real_inference() -> None:
    print("Running real Kokoro inference; the first run downloads model and voice files...")
    output = Path(generate_speech(
        "Hello. This is an authorized AegisPhish security awareness simulation.",
        voice="af_heart", language="en",
    ))
    if not output.is_file() or output.stat().st_size <= 44:
        raise RuntimeError("Real inference did not create a valid audio file")
    print(f"REAL INFERENCE PASSED: {output} ({output.stat().st_size} bytes)")


def mock_output() -> None:
    """Create a persistent tone-only WAV for testing the output pipeline."""
    output_dir = Path(__file__).resolve().parent / "generated_audio"
    config = replace(TTSConfig(), output_dir=output_dir)
    engine = KokoroEngine(config, Factory())
    generated = Path(engine.generate("Mock audio output for pipeline validation."))
    destination = output_dir / "mock_audio.wav"
    generated.replace(destination)
    print(
        f"MOCK AUDIO CREATED: {destination.resolve()} ({destination.stat().st_size} bytes)\n"
        "Note: this is a test tone, not synthesized speech."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--real", action="store_true", help="download Kokoro and generate real speech")
    parser.add_argument("--mock-output", action="store_true", help="create a persistent tone-only test WAV")
    arguments, remaining = parser.parse_known_args()
    if arguments.real:
        real_inference()
    elif arguments.mock_output:
        mock_output()
    else:
        unittest.main(argv=[__file__, *remaining], verbosity=2)
