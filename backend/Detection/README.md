# Email spam detection

This module provides an authenticated `POST /detection/email` endpoint. The
trained label is spam/suspicious versus legitimate; it is not a dedicated
phishing label.

## Prepare and train

Run these commands from the repository root after installing `requirements.txt`:

```powershell
python -m backend.Detection.training.clean_dataset `
  --input "D:\ML PROJECT\meajor_cleaned_preprocessed.csv" `
  --output "data\processed\email_spam_clean.csv"

python -m backend.Detection.training.train_model `
  --dataset "data\processed\email_spam_clean.csv" `
  --model-output "backend\Detection\artifacts\email_spam_model.joblib"
```

The trainer evaluates on TREC 2007 while training on the other sources, then
refits the deployable model on the complete cleaned dataset. Metrics are saved
beside the model artifact.
