# AI / ML Architecture

## Goal
Provide anomaly/risk scoring for transactions as an investigation aid (not proof of criminal activity).

## Pipeline
```mermaid
flowchart TD
  A[Transaction + History] --> B[Feature Engineering]
  B --> C[Dataset Builder / Synthetic Demo Data]
  C --> D[Train Model]
  D --> E[Evaluate Metrics]
  E --> F[Persist ModelVersion + Artifact]
  F --> G[Prediction API / Auto Score on Ingest]
  G --> H[Anomaly Score + Category + Explanation]
  H --> I[AML Alert / Case (if threshold)]
  H --> J[ModelPrediction record]
```

## Features used
- amount
- sender_txn_count_24h
- sender_total_24h
- sender_avg_amount_30d
- amount_to_avg_ratio
- is_cross_border
- is_high_risk_country
- receiver_txn_count_24h
- hour_of_day
- day_of_week
- is_round_amount
- velocity_score

## Models
- Isolation Forest (default, unsupervised anomaly detector)
- Local Outlier Factor (supported in code)
- Random Forest (supervised on synthetic labels)
- XGBoost (supported when installed)

## Training & evaluation
- Training uses a clearly labeled **synthetic dataset** when no real labeled dataset is configured.
- Metrics measured on holdout split: precision, recall, F1, ROC-AUC (when applicable), confusion matrix.
- Metrics are stored in `ModelVersion.metrics`.
- The seeded demo trains an Isolation Forest automatically.

## Explainability
- SHAP TreeExplainer for tree models when available.
- Heuristic feature-contribution fallback when SHAP/model type unsupported.
- Each prediction stores score, category, explanation, model version, timestamp, confidence.

## Limitations
- Synthetic-data metrics are not representative of production.
- No autonomous legal/enforcement decisions; outputs require human review.
- Real deployment should use validated historical data, drift monitoring, and governance approvals.
