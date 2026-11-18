# Qwen3-0.6B local runtime

This folder contains the reproducible launcher for the primary local Qwen
provider. The backend automatically falls back to Groq if the local server is
unavailable or its generated email fails validation.

## Installed runtime

- Runtime: `llama.cpp` (Windows Vulkan build)
- Model: `unsloth/Qwen3-0.6B-GGUF:Q4_K_M`
- Model cache: managed outside Git by `llama.cpp`
- Context used by this project: 2,048 tokens
- Local API address: `http://127.0.0.1:8081`

The Q4 model and runtime use roughly 550 MB of disk space together on the
current machine. No PyTorch, CUDA toolkit, or Python ML environment is needed
for inference.

## Start the local model API

From the project root in PowerShell:

```powershell
.\backend\Models\Qwen\start_server.ps1
```

When `models/qwen3-email-q4_k_m.gguf` exists, the launcher selects that
fine-tuned model automatically. Keep this server running while generating
simulation emails.

Use a different port if needed:

```powershell
.\backend\Models\Qwen\start_server.ps1 -Port 8082
```

The server exposes an OpenAI-compatible endpoint at:

```text
POST http://127.0.0.1:8081/v1/chat/completions
```

## Reinstall on another Windows machine

```powershell
winget install --id ggml.llamacpp --exact
.\backend\Models\Qwen\start_server.ps1
```

The first server start downloads the public Q4 model automatically. A
Hugging Face login is not required.

## Fine-tuning note

GGUF Q4 is the inference copy; it is not the checkpoint used for training.
To keep this laptop and repository small, LoRA fine-tuning should use the
original Qwen3-0.6B checkpoint in a temporary GPU environment such as Google
Colab. Export and quantize the merged result afterward, then point this
launcher at the resulting GGUF file.
