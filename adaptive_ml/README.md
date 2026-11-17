# Adaptive scenario recommendation model

This package is independent of FastAPI and SQLAlchemy. It recommends the next
authorized awareness-training scenario from the five categories already used by
the backend.

## Workflow

```powershell
# Generate initial synthetic data
.\.venv\Scripts\python.exe -m adaptive_ml.synthetic_data --rows 20000

# Train, compare, evaluate, save, and activate the best model
.\.venv\Scripts\python.exe -m adaptive_ml.train_compare
```

The synthetic generator includes insufficient-history employees, but supervised
training uses only rows with at least three previous simulations. Synthetic
metrics measure how well models recover the generator and do not establish
real-world predictive accuracy.

## Python prediction interface

```python
from adaptive_ml import AdaptiveScenarioRecommender

recommender = AdaptiveScenarioRecommender()
result = recommender.recommend(employee_id="EMP001", features=feature_dict)
```

The result contains the recommended category, ranked probabilities, confidence,
training priority, model version, explanation, and whether the ML path or the
low-data fallback was used.

## Production retraining

Invoke `adaptive_ml.retrain.retrain_once` from the existing background worker on
a configurable schedule. Real input must include `approved_for_training` and a
validated target. The default gate requires 1,000 eligible rows, 100 rows per
class, macro recall of at least 0.50, overfit gap no greater than 0.12, and macro
F1 no more than 0.5 percentage points below production. Failed challengers remain
inactive. The registry keeps active and previous versions for rollback.

Periodic batch retraining is preferred over incremental learning because the
dataset is moderate, the chosen tree models are not incremental, and full-batch
comparison provides reproducible validation and rollback. Scheduling every few
hours should only check whether enough new approved data exists; it should not
force training.
