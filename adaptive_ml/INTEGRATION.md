# Adaptive scenario ML integration

## Architecture and workflow

The module is independent of FastAPI, SQLAlchemy, Redis, and the employee database.
The backend owns feature aggregation and calls `AdaptiveScenarioRecommender.recommend`.
The ML package owns preprocessing, probability ranking, coverage adjustment, low-data
fallback, artifact loading, model versions, challenger validation, and rollback.

```text
approved simulation events -> backend feature aggregation -> feature dictionary
    -> AdaptiveScenarioRecommender -> ranked scenarios and explanation
    -> backend maps category to its existing scenario template
```

## Required feature schema

Categorical values:

- `department`
- `job_role`
- `employee_category`
- `last_scenario`: one of the five categories or `none`

General numeric history:

- `years_experience`
- `previous_simulations`
- `email_open_rate`
- `link_click_rate`
- `data_submission_rate`
- `phishing_reporting_rate`
- `median_response_minutes`
- `failed_simulations`
- `performance_improvement`

For each of `urgency`, `authority`, `suspicious_link`, `data_request`, and
`reporting_awareness`, provide `<scenario>_failure_rate` and
`<scenario>_times_tested`. A missing failure rate may be `None` or `NaN` when
the tested count is zero.

Rates must be calculated only from simulations completed before the recommendation
timestamp. Do not include the outcome or selected scenario of the simulation being
recommended. This prevents temporal and target leakage.

## Python interface

```python
from adaptive_ml import AdaptiveScenarioRecommender

recommender = AdaptiveScenarioRecommender()
recommendation = recommender.recommend(
    employee_id="EMP001",
    features=employee_feature_dictionary,
)
```

Output:

```json
{
  "employee_id": "EMP001",
  "recommended_scenario": "suspicious_link",
  "probabilities": {
    "urgency": 0.15,
    "authority": 0.10,
    "suspicious_link": 0.50,
    "data_request": 0.15,
    "reporting_awareness": 0.10
  },
  "confidence": "HIGH",
  "training_priority": "MEDIUM",
  "model_version": "adaptive-YYYYMMDDTHHMMSSZ",
  "reason": "...",
  "adaptive": true
}
```

When fewer than three previous simulations exist, `adaptive` is `false`, confidence
is `LOW`, and the response uses a coverage-balanced baseline assessment. The backend
can use the result directly or preserve its existing administrator-default fallback.

## Existing backend mapping

The ML categories match the existing persuasion techniques. The current catalog uses
the internal key `reporting` for its reporting scenario; map the ML output
`reporting_awareness` to that catalog entry. The other four keys match directly.

## Integrated execution modes

The existing assessment workflow remains the default. An execution launch with
`execution_mode: "ASSESSMENT"` uses the balanced five-scenario assignment so every
employee receives an initial assessment. A launch with `execution_mode: "ADAPTIVE"`
builds historical features and calls the saved recommender for each employee. Employees
with fewer than three completed simulations automatically receive the model package's
coverage-balanced fallback. `execution_mode: "LEGACY"` preserves a saved campaign
configuration for compatibility with older executions.

The execution worker continues to use the existing scenario catalog, shared email-template
generation, Redis queues, and result fields. The ML layer changes only how the scenario
category is selected for a non-assessment execution.

## Retraining

The background worker may invoke `adaptive_ml.retrain.retrain_once` every configured
number of hours. That schedule is a check, not a requirement to retrain. The function
skips training until the configured eligible-row and per-class thresholds are met.
Real training rows require an `approved_for_training` field. A challenger activates
only when macro F1, macro recall, and overfit-gap gates pass. The registry retains the
active and previous versions, and `ModelRegistry.rollback()` swaps them.

Periodic batch retraining is the appropriate initial approach. It supports Random
Forest and boosting models, makes preprocessing reproducible, allows full challenger
evaluation, and provides a clear rollback boundary. Incremental learning is useful
only later if data volume and update frequency become large enough to justify a model
family designed for partial updates.

## Privacy and limitations

Use consented organization-level attributes and authorized simulation outcomes only.
Do not add age, private interests, personal background, personality labels, protected
attributes, or non-work activity. Recommendations identify the next training topic;
they must not be presented as an inherent employee vulnerability rating.

The bundled model is trained on synthetic data. Its metrics show recovery of the
synthetic generation process and do not demonstrate real-world predictive accuracy.
Before operational use, validate on approved, time-separated organizational outcomes,
review calibration and subgroup performance, and establish human oversight.
