# System Architecture

## Overview
FinSight AI is a Django/DRF + React compliance intelligence platform. The backend provides authenticated APIs for customer/KYC management, transaction monitoring, rule evaluation, ML scoring, case workflows, reporting, and audit logging. The frontend consumes these APIs and renders operational dashboards.

```mermaid
flowchart LR
  U[Compliance Users] --> FE[React + TS Frontend]
  FE -->|JWT REST| API[Django REST Framework]
  API --> AUTH[Auth/RBAC]
  API --> CUST[Customers/KYC]
  API --> TXN[Transactions]
  API --> RULES[AML Rule Engine]
  API --> ML[ML Engine]
  API --> CASES[Case Management]
  API --> REP[Reports]
  API --> AUD[Audit Logs]
  TXN --> DB[(PostgreSQL/SQLite)]
  CUST --> DB
  RULES --> DB
  ML --> DB
  CASES --> DB
  REP --> DB
  AUD --> DB
  ML --> ART[Model Artifacts / joblib]
  API --> CELERY[Celery-ready config]
  CELERY --> REDIS[(Redis)]
```

## Backend layers
- **config/**: settings, URLs, WSGI/ASGI, Celery app.
- **apps/accounts**: custom user, roles, permissions, JWT login/logout, login history.
- **apps/customers**: customers, documents, KYC, beneficial owners, risk profiles.
- **apps/transactions**: accounts, transactions, features, CSV import, graph API.
- **apps/monitoring**: rules, monitoring results, alerts, risk assessments.
- **apps/ml_engine**: model registry, versions, predictions, training/scoring services.
- **apps/cases**: investigations, assignments, notes, evidence, status history.
- **apps/reports**: PDF/CSV report generation and downloads.
- **apps/audit**: audit log + security events + middleware.
- **apps/core**: dashboard/settings/health endpoints.

## Frontend
- Vite React TS app with protected routes and JWT refresh handling.
- Pages map to required modules and call real backend endpoints.
- Recharts used for dashboard visualizations; SVG graph for network view.

## Data flow summary
1. Transaction ingested (API/CSV) -> stored + validated + duplicate checked.
2. Feature extraction computes behavioral/context features.
3. Rule engine evaluates configurable rules -> monitoring results + alerts/cases.
4. ML engine scores transaction -> prediction + explanation + optional ML alert/case.
5. Customer risk profile recalculated from KYC/alerts/rules/activity.
6. Analysts manage cases/reports; audit middleware logs mutating API actions.

## AML Investigation Lifecycle
```mermaid
stateDiagram-v2
  [*] --> NEW
  NEW --> ASSIGNED: Analyst/Officer assigns
  ASSIGNED --> UNDER_INVESTIGATION: Investigation starts
  UNDER_INVESTIGATION --> ESCALATED: High risk / needs senior review
  UNDER_INVESTIGATION --> AWAITING_REVIEW: Evidence gathered
  ESCALATED --> AWAITING_REVIEW: Escalation review complete
  AWAITING_REVIEW --> CLOSED: Decision recorded
  AWAITING_REVIEW --> FALSE_POSITIVE: Benign activity confirmed
  UNDER_INVESTIGATION --> FALSE_POSITIVE: Benign activity confirmed
  CLOSED --> [*]
  FALSE_POSITIVE --> [*]
```
