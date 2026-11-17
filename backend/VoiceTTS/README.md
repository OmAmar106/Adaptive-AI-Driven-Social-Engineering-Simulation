# VoiceTTS

VoiceTTS is an independent, local text-to-speech module for authorized AegisPhish security-awareness simulations. It is not integrated with Email, SMS, Call, Executions, or Jobs.

The recommended setup uses **Kokoro-82M**. It is substantially smaller than the optional 3.51 GB Parler model, runs on CPU, requires no account or authentication, and provides predefined synthetic voices only.

## Recommended quick start (Windows)

Run all commands from the project root:

```text
C:\Users\asus\Desktop\Final Year Project
```

Kokoro supports Python 3.10–3.13. Python 3.12 is recommended.

### 1. Create the lightweight environment

```powershell
uv python install 3.12
uv venv --python 3.12 backend\VoiceTTS\.venv
uv pip install --python backend\VoiceTTS\.venv\Scripts\python.exe -r backend\VoiceTTS\requirements.txt
```

`uv venv` may create an environment without the `pip` command. That is expected; use `uv pip install --python ...` exactly as shown above.

### 2. Edit the text

Open `backend\VoiceTTS\generate_audio.py` and replace `TEXT`:

```python
TEXT = """
Namaste. This is an authorized security awareness simulation.
Please verify unexpected messages before clicking any links.
""".strip()
```

The ready-to-run lightweight Hindi/Hinglish configuration is:

```python
LANGUAGE = "hi"
VOICE = "hm_omega"
```

Other useful lightweight configurations:

```python
# Hindi/Hinglish female
LANGUAGE = "hi"
VOICE = "hf_alpha"

# Standard English female
LANGUAGE = "en"
VOICE = "af_heart"

# British English female
LANGUAGE = "en-gb"
VOICE = "bf_emma"
```

### 3. Generate the complete sentence or paragraph

You do not need to activate the environment:

```powershell
.\backend\VoiceTTS\.venv\Scripts\python.exe -m backend.VoiceTTS.generate_audio
```

Alternatively, activate it first:

```powershell
.\backend\VoiceTTS\.venv\Scripts\Activate.ps1
python -m backend.VoiceTTS.generate_audio
```

Do not place a trailing `\` after `generate_audio`.

The command prints the absolute WAV path and file size. Audio is written to `backend\VoiceTTS\generated_audio\`.

The first request downloads the Kokoro model and selected predefined voice. Later requests use the local Hugging Face cache. No login or token is required.

## Python API

Import the stable function from another backend module:

```python
from backend.VoiceTTS import generate_speech

audio_path = generate_speech(
    text="Namaste. Please verify this message before taking action.",
    voice="hm_omega",
    language="hi",
    output_format="wav",
)

print(audio_path)
```

For a longer paragraph, pass the complete string. VoiceTTS automatically splits it around sentence and word boundaries, generates each part, inserts a short pause, and returns one combined WAV file. The default maximum is 10,000 characters.

## Mock audio and tests

Run all mocked tests without loading or downloading a model:

```powershell
.\backend\VoiceTTS\.venv\Scripts\python.exe -m backend.VoiceTTS.check
```

Create a persistent mock WAV:

```powershell
.\backend\VoiceTTS\.venv\Scripts\python.exe -m backend.VoiceTTS.check --mock-output
```

This creates `backend\VoiceTTS\generated_audio\mock_audio.wav`. It is a short test tone, not spoken words.

Run manual real Kokoro inference:

```powershell
.\backend\VoiceTTS\.venv\Scripts\python.exe -m backend.VoiceTTS.check --real
```

The repository also includes `generated_audio\sample_authorized_awareness.wav`.

## Lightweight languages and voices

| Language | Code | Voices |
|---|---|---|
| American English | `en` or `en-us` | `af_heart`, `af_bella`, `af_aoede`, `af_kore`, `af_nicole`, `af_sarah`, `am_fenrir`, `am_michael`, `am_puck` |
| British English | `en-gb` | `bf_alice`, `bf_emma`, `bf_isabella`, `bf_lily`, `bm_daniel`, `bm_fable`, `bm_george`, `bm_lewis` |
| Hindi/Hinglish tone | `hi` | `hf_alpha`, `hf_beta`, `hm_omega`, `hm_psi` |
| Spanish | `es` | `ef_dora`, `em_alex`, `em_santa` |
| French | `fr` or `fr-fr` | `ff_siwis` |
| Italian | `it` | `if_sara`, `im_nicola` |
| Brazilian Portuguese | `pt` or `pt-br` | `pf_dora`, `pm_alex`, `pm_santa` |
| Japanese | `ja` | `jf_alpha`, `jf_gongitsune`, `jf_nezumi`, `jf_tebukuro`, `jm_kumo` |
| Mandarin | `zh` | `zf_xiaobei`, `zf_xiaoni`, `zf_xiaoxiao`, `zf_xiaoyi`, `zm_yunjian`, `zm_yunxi`, `zm_yunxia`, `zm_yunyang` |

Hindi voices are the smallest practical Indian/Hinglish-style option. They are not a dedicated Indian-English accent model, so pronunciation of Romanized Hinglish may vary. Punctuation and correctly written words improve rhythm and pronunciation.

Japanese and Mandarin require their corresponding Misaki extras; see `requirements.txt`.

## Configuration

Set environment variables before starting Python:

| Variable | Default | Purpose |
|---|---:|---|
| `AEGIS_TTS_MODEL` | `hexgrad/Kokoro-82M` | Kokoro model repository |
| `AEGIS_TTS_DEVICE` | `auto` | `auto`, `cpu`, or `cuda` |
| `AEGIS_TTS_LANGUAGE` | `en-us` | API default language |
| `AEGIS_TTS_VOICE` | `af_heart` | API default voice |
| `AEGIS_TTS_OUTPUT_DIR` | `generated_audio` | Output directory |
| `AEGIS_TTS_MAX_CHARS` | `10000` | Maximum request length |
| `AEGIS_TTS_CHUNK_CHARS` | `350` | Sentence-aware chunk size |
| `AEGIS_TTS_SAMPLE_RATE` | `24000` | WAV sample rate |
| `AEGIS_TTS_PAUSE_MS` | `140` | Pause between chunks |
| `AEGIS_TTS_SPEED` | `1.0` | Speaking speed, from 0.5 to 2.0 |

Example CPU configuration:

```powershell
$env:AEGIS_TTS_DEVICE = "cpu"
$env:AEGIS_TTS_SPEED = "0.95"
.\backend\VoiceTTS\.venv\Scripts\python.exe -m backend.VoiceTTS.generate_audio
```

With `auto`, CUDA is used when available; otherwise the engine uses CPU.

## Current folder structure

```text
backend/VoiceTTS/
├── __init__.py                 Public imports
├── engine.py                   Kokoro engine and generate_speech()
├── config.py                   Kokoro environment configuration
├── schemas.py                  Languages and predefined voices
├── exceptions.py               VoiceTTS exception hierarchy
├── audio_utils.py              Chunking, normalization, and WAV saving
├── generate_audio.py           Ready-to-edit sentence/paragraph script
├── check.py                    Mocked tests and manual inference checks
├── indian_engine.py            Optional heavy Parler backend
├── requirements.txt            Recommended lightweight dependencies
├── requirements-indian.txt     Optional heavy Parler dependencies
├── README.md
└── generated_audio/
    ├── .gitignore
    └── sample_authorized_awareness.wav
```

Generated simulation audio is ignored by Git, except for the included harmless sample.

## Optional heavy Parler backend

This backend is **not recommended for the normal project setup**. It remains only as an optional experiment for more expressive prompt-controlled speech.

- The public Parler-TTS Mini weights are approximately **3.51 GB**.
- Its Python environment also requires many large ML dependencies.
- CPU generation is slow; CUDA is strongly recommended.
- The public model's Indian accent is prompt-guided and may be inconsistent.
- The AI4Bharat variant is more specifically Indian but requires Hugging Face authentication and accepted model conditions.

Do not install `requirements-indian.txt` unless you deliberately want this large optional model. The recommended Kokoro workflow does not use `.venv-indian`, `requirements-indian.txt`, or `language="en-in"`.

An interrupted Parler download may leave a partial cache at:

```text
C:\Users\asus\.cache\huggingface\hub\models--parler-tts--parler-tts-mini-v1
```

## Errors and troubleshooting

### `No module named pip`

Use `uv pip`:

```powershell
uv pip install --python backend\VoiceTTS\.venv\Scripts\python.exe -r backend\VoiceTTS\requirements.txt
```

### PowerShell says the executable is not recognized

Include `.\` at the beginning:

```powershell
.\backend\VoiceTTS\.venv\Scripts\python.exe -m backend.VoiceTTS.generate_audio
```

### Network or Hugging Face download error

Kokoro does not require authentication, but the first request requires internet access to download public model assets. Retry when the connection is available.

### Flash Attention warning

Flash Attention is optional. Its absence is not an error. CPU inference does not require it.

## Safety and limitations

- Only predefined synthetic voices are accepted; no voice cloning interface is exposed.
- Use VoiceTTS only for authorized awareness simulations.
- Do not imitate employees, executives, public figures, or other identifiable people.
- WAV is the only supported format, avoiding lossy conversion and FFmpeg requirements.
- Prosody can change slightly across long-text chunk boundaries.
- The first generation is slower because model files are loaded; the in-process engine is reused afterward.
- Kokoro code and model assets use the Apache-2.0 license. Review upstream and dependency licenses before deployment.

## Files to commit

```powershell
git add backend\VoiceTTS
git status --short
```

Do not commit `.venv`, `.venv-indian`, Hugging Face caches, or newly generated simulation audio.
