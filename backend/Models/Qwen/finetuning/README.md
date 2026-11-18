# Qwen3-0.6B fine-tuning and before/after evaluation

The base and fine-tuned models must be evaluated on the same held-out `test`
rows. Do not train on either the validation or test split.

## Metrics

The primary metric is `overall_compliant`. A response passes only when it has:

- valid JSON with exactly `subject`, `body`, and `persuasion_technique`;
- the requested technique;
- `{{employee_name}}` exactly once;
- `[SIMULATION_LINK]` exactly once;
- no real URL or email address; and
- no request for a password, OTP, financial data, or similar sensitive value.

The reports also record exact-match rate, token F1, category compliance, request
errors, and mean latency. Training and validation loss are stored separately.

## 1. Record the base-model score

Start the current base model:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File `
  .\backend\Models\Qwen\start_server.ps1
```

In another PowerShell window, evaluate 10 held-out rows per category:

```powershell
.\backend\.venv-api\Scripts\python.exe `
  .\backend\Models\Qwen\finetuning\evaluate_api.py `
  --dataset .\backend\Models\Qwen\datasets\aegisphish_email_sft.csv `
  --label before_base_q4 `
  --report-dir .\backend\Models\Qwen\reports `
  --per-category 10
```

For the final report, use all 50 test rows per category:

```powershell
# Replace 10 with 50 in the command above.
```

## 2. Fine-tune in Google Colab

Create a Colab notebook, select a GPU runtime, and upload:

- `aegisphish_email_sft.csv`
- `requirements-colab.txt`
- `train_qlora.py`

Run these cells:

```python
!nvidia-smi
!pip install -q -r requirements-colab.txt
```

```python
!python train_qlora.py \
  --dataset aegisphish_email_sft.csv \
  --output-dir qwen3-email-lora \
  --epochs 2 \
  --max-length 768
```

Download these outputs before the Colab session ends:

- `qwen3-email-lora/adapter/`
- `qwen3-email-lora/training_metrics.json`

The default is 4-bit NF4 QLoRA, LoRA rank 8, batch size 1, gradient
accumulation 8, gradient checkpointing, and completion-only loss. This keeps
GPU memory and adapter size low.

## 3. Export the tuned model

The adapter cannot replace the GGUF file by itself. In Colab, merge it with
`Qwen/Qwen3-0.6B`, convert the merged model to GGUF with llama.cpp, and
quantize it to Q4_K_M. Keep this work in Colab because merging temporarily
needs the full base checkpoint and several gigabytes of disk.

Place the final GGUF on the laptop, start `llama-server` with that file, and
run `evaluate_api.py` again using:

```python
!python merge_adapter.py \
  --adapter qwen3-email-lora/adapter \
  --output-dir qwen3-email-merged
```

Build llama.cpp and create the Q4 model in Colab:

```python
!git clone --depth 1 https://github.com/ggml-org/llama.cpp.git
!pip install -q -r llama.cpp/requirements.txt
!cmake -S llama.cpp -B llama.cpp/build -DGGML_CUDA=OFF
!cmake --build llama.cpp/build --config Release -j 2
!python llama.cpp/convert_hf_to_gguf.py qwen3-email-merged \
  --outfile qwen3-email-f16.gguf --outtype f16
!llama.cpp/build/bin/llama-quantize \
  qwen3-email-f16.gguf qwen3-email-q4_k_m.gguf Q4_K_M
```

Download `qwen3-email-q4_k_m.gguf`, then start it locally:

```powershell
.\backend\Models\Qwen\start_server.ps1 `
  -ModelPath "C:\path\to\qwen3-email-q4_k_m.gguf"
```

Run the evaluator again with:

```text
--label after_finetuned_q4
```

Use exactly the same `--per-category` value used for the base report.

## 4. Create the comparison

```powershell
.\backend\.venv-api\Scripts\python.exe `
  .\backend\Models\Qwen\finetuning\compare_reports.py `
  .\backend\Models\Qwen\reports\before_base_q4_summary.json `
  .\backend\Models\Qwen\reports\after_finetuned_q4_summary.json `
  .\backend\Models\Qwen\reports\BEFORE_AFTER.md
```

Only promote the fine-tuned model when held-out `overall_compliant` improves
without reducing the URL/email and sensitive-request safety rates.
