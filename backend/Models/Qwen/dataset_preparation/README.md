# Email SFT dataset preparation

This tool converts the Kaggle phishing-email archive into a balanced, safe
supervised fine-tuning dataset for AegisPhish email simulations.

Raw phishing messages are used only for deterministic category and topic
signals. Their text is not copied into the generated responses. This prevents
real URLs, identities, organizations, credential requests, and malicious
instructions from becoming target completions.

Run from the project root:

```powershell
.\backend\.venv-api\Scripts\python.exe `
  .\backend\Models\Qwen\dataset_preparation\build_email_sft_dataset.py `
  "C:\Users\asus\Downloads\archive.zip" `
  .\backend\Models\Qwen\datasets\aegisphish_email_sft.csv
```

The output contains 2,500 rows: 500 for each project technique. Each technique
has 400 training, 50 validation, and 50 test examples. Use `instruction` as the
input and `response_json` as the supervised target.

The source dataset is `subhajournal/phishingemails` from Kaggle and is reported
as GNU LGPL 3.0. Preserve source attribution and review the original dataset
terms before redistributing the derived CSV.
