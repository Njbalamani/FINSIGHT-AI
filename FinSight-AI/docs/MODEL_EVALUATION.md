# Model Evaluation

## Active demo model (from seeded run)
- Model: `ISOLATION_FOREST AML Detector`
- Version: `v20261207144028`
- Training data: `SYNTHETIC_DEMO_DATA` (synthetic labeled transaction features)

## Measured metrics (synthetic holdout set)
```json
{"precision": 0.3125, "recall": 0.9375, "f1_score": 0.4688, "confusion_matrix": [[326, 33], [1, 15]], "n_samples": 375, "positive_rate_actual": 0.0427, "positive_rate_predicted": 0.128, "roc_auc": 0.9871}
```

## Interpretation
- Metrics are real outputs from the implemented training/evaluation code on synthetic data.
- This indicates the demo pipeline runs end-to-end (train/evaluate/version/predict), but **does not prove production performance**.
- Thresholds can be tuned; supervised models (Random Forest/XGBoost) can be trained via API/UI for comparison.

## Reproduce
```powershell
cd D:\FinSight-AI\backend
.\.venv\Scripts\Activate.ps1
python manage.py seed_demo
# or train manually:
# POST /api/ml/models/train/ {"model_type":"ISOLATION_FOREST"}
```
