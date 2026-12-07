# FinSight AI

**AI-Powered Enterprise Financial Risk, AML & Compliance Intelligence Platform**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.x-092E20?logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/DRF-REST%20API-A30000)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5.6-3178C6?logo=typescript&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-6-646CFF?logo=vite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Demo%20Build-orange)

FinSight AI is a full-stack compliance intelligence platform for transaction monitoring, AML rule evaluation, machine-learning anomaly detection, KYC review, case investigation, and regulatory-style reporting. It combines a Django REST backend with a React + TypeScript analyst console and ships with clearly labelled synthetic demo data.

> **Responsible use:** This is a demonstration build. All data is synthetic, ML metrics are measured on synthetic holdout data, and anomaly/risk scores are investigation aids, not proof of criminal activity. No licensed sanctions or KYC provider is integrated.

---

## Table of Contents

### Platform

| # | Section | Description |
| :--: | --- | --- |
| 01 | [Overview](#overview) | Platform purpose, workflow, and scope |
| 02 | [Key Features](#key-features) | Compliance, AI/ML, operations, and security capabilities |

### Architecture and Design

| # | Section | Description |
| :--: | --- | --- |
| 03 | [Architecture](#architecture) | System layers and component interaction |
| 04 | [AML Detection Pipeline](#aml-detection-pipeline) | Transaction monitoring and alert escalation flow |
| 05 | [Machine Learning Lifecycle](#machine-learning-lifecycle) | Training, versioning, scoring, and explainability |
| 06 | [Data Model](#data-model) | Core entity relationships |
| 07 | [Tech Stack](#tech-stack) | Backend, frontend, ML, and infrastructure choices |

### Getting Started

| # | Section | Description |
| :--: | --- | --- |
| 08 | [Project Structure](#project-structure) | Repository layout and module responsibilities |
| 09 | [Prerequisites](#prerequisites) | Required tools and minimum versions |
| 10 | [Installation](#installation) | Step-by-step local setup |
| 11 | [Environment Variables](#environment-variables) | Configuration reference |
| 12 | [Default Demo Accounts](#default-demo-accounts) | Seeded synthetic credentials |
| 13 | [Running the Application](#running-the-application) | Common development and service commands |

### Usage and Reference

| # | Section | Description |
| :--: | --- | --- |
| 14 | [Testing and Verification](#testing-and-verification) | Automated tests, checks, and build validation |
| 15 | [API Overview](#api-overview) | REST endpoint map by domain |
| 16 | [Analyst Console Pages](#analyst-console-pages) | Frontend page reference |

### Governance

| # | Section | Description |
| :--: | --- | --- |
| 17 | [Security and Responsible Use](#security-and-responsible-use) | Safety, compliance, and deployment notes |
| 18 | [Roadmap](#roadmap) | Planned improvements and integrations |
| 19 | [Contributing](#contributing) | Contribution and review workflow |
| 20 | [License](#license) | MIT license terms |
| 21 | [Author](#author) | Maintainer and contact details |

---

## Overview

Financial institutions need to detect suspicious activity quickly, explain why an alert fired, and preserve a defensible investigation trail. FinSight AI models that workflow end to end:

1. Ingest customers, accounts, KYC records, and transactions.
2. Extract behavioural features and evaluate configurable AML rules.
3. Score transactions with machine-learning anomaly models.
4. Raise explainable alerts and update customer risk profiles.
5. Escalate alerts into cases with notes, evidence, and linked transactions.
6. Produce internal compliance reports and audit history.

The platform is designed for local demonstration and extension, with PostgreSQL-ready models and a clean separation between the API and the analyst console.

---

## Key Features

### Compliance and Monitoring

- Configurable AML rule engine with **11 default rules** (`R001`–`R011`), manageable through API and UI.
- Rule coverage for large amounts, rapid repeats, structuring, high frequency, circular flows, dormant accounts, cross-border activity, behaviour change, high-risk counterparties, unusual account transfers, and watchlist matches.
- Internal demo **watchlist matching** by name, account, country, customer ID, and keyword.
- Alert lifecycle management: assign, investigate, escalate, close, or mark false positive.
- Alert summary metrics and one-click **alert-to-case** creation.
- Customer risk scoring with human-readable reasons and manual recalculation.
- KYC records, document metadata, beneficial owners, and PEP/sanctions review status.
- Transaction network graph powered by NetworkX.

### AI and Machine Learning

- Anomaly detection using **Isolation Forest**, with support for LOF, Random Forest, and XGBoost.
- Synthetic feature engineering and training pipeline.
- Model versioning and activation.
- Evaluation metrics: precision, recall, F1 score, and ROC-AUC.
- Explainability via **SHAP** where supported, with a deterministic heuristic fallback.
- Per-transaction prediction API with model name and version traceability.

### Operations and Reporting

- Executive dashboard with customer, transaction, alert, KYC, and model metrics.
- In-app notifications with unread counts and mark-as-read actions.
- Case management with assignment, notes, evidence upload, linked transactions, and status history.
- Compliance reports exportable as **PDF** and **CSV**, labelled as internal investigation outputs.
- Audit log and security event tracking.

### Security

- JWT authentication with access and refresh tokens.
- Role-based access control (Super Admin, Compliance Officer, AML Investigator, Risk Analyst, KYC Officer, Auditor).
- Password hashing, throttling, CORS configuration, and permission-guarded endpoints.
- Swagger/OpenAPI documentation via `drf-spectacular`.

---

## Architecture

```mermaid
flowchart LR
  U["Analyst / Compliance User"] --> FE["React + TypeScript SPA"]
  FE -->|"REST + JWT"| API["Django REST Framework API"]

  API --> AUTH["Auth & RBAC"]
  API --> CUST["Customer & KYC"]
  API --> TXN["Transactions & Graph"]
  API --> AML["AML Rule Engine"]
  API --> MLE["ML Engine"]
  API --> CASE["Case Management"]
  API --> REP["Reports"]
  API --> CORE["Dashboard / Notifications / Audit"]

  AUTH --> DB[("PostgreSQL / SQLite")]
  CUST --> DB
  TXN --> DB
  AML --> DB
  CASE --> DB
  REP --> DB
  CORE --> DB
  MLE --> DB
  MLE --> ART[("Model Artifacts")]
```

---

## AML Detection Pipeline

```mermaid
flowchart TD
  A["Transaction Ingested"] --> B["Feature Extraction"]
  B --> C{"Enabled Rules + ML"}
  C -->|"Rules R001-R011"| D["Evaluate Conditions"]
  C -->|"Anomaly Model"| E["ML Risk Score"]
  D -->|"Hit"| F["Create AML Alert"]
  D -->|"No Hit"| G["Store MonitoringResult"]
  E --> F
  F --> H{"Severity HIGH / CRITICAL"}
  H -->|"Yes"| I["Create In-App Notification"]
  H --> J["Update Customer Risk Profile"]
  F --> K["Analyst Review"]
  K --> L["Create or Link Case"]
  L --> M["Add Notes and Evidence"]
  M --> N["Close / Escalate / File Report"]
```

---

## Machine Learning Lifecycle

```mermaid
flowchart LR
  D["Synthetic / Uploaded Transactions"] --> F["Feature Engineering"]
  F --> T["Train Model"]
  T --> V["Evaluate Metrics"]
  V --> R["Register Model Version"]
  R --> A["Activate Version"]
  A --> S["Score New Transactions"]
  S --> X["Explainability: SHAP / Heuristic"]
  S --> P["Persist Prediction + Alert"]
```

---

## Data Model

```mermaid
erDiagram
  USER ||--o{ CASE : creates
  USER ||--o{ AUDIT_LOG : generates
  CUSTOMER ||--|| KYC_RECORD : has
  CUSTOMER ||--o{ ACCOUNT : owns
  CUSTOMER ||--o{ RISK_PROFILE : assessed_by
  CUSTOMER ||--o{ TRANSACTION : sends
  TRANSACTION ||--o{ MONITORING_RESULT : evaluated_by
  MONITORING_RULE ||--o{ MONITORING_RESULT : produces
  CUSTOMER ||--o{ AML_ALERT : flagged
  AML_ALERT ||--o{ CASE : escalates_to
  CASE ||--o{ CASE_NOTE : contains
  CASE ||--o{ EVIDENCE : contains
  ML_MODEL ||--o{ ML_MODEL_VERSION : versions
  ML_MODEL_VERSION ||--o{ ML_PREDICTION : scores
  TRANSACTION ||--o{ ML_PREDICTION : predicted_on
```

---

## Tech Stack

| Layer | Technology |
| --- | --- |
| Backend | Python, Django 5, Django REST Framework |
| Authentication | SimpleJWT, custom RBAC roles |
| API Docs | drf-spectacular (OpenAPI / Swagger) |
| Database | SQLite (default), PostgreSQL (env switch) |
| ML / Data | scikit-learn, XGBoost, SHAP, pandas, NumPy, joblib |
| Graph | NetworkX |
| Reporting | ReportLab (PDF), CSV export |
| Async / Infra | Celery, Redis (optional) |
| Frontend | React 18, TypeScript, Vite 6 |
| UI / Charts | Tailwind CSS, Recharts, lucide-react |
| Testing | pytest, pytest-django, factory-boy |

---

## Project Structure

```text
FINSIGHT-AI/                   # Repository root
└── FinSight-AI/               # Project folder
    ├── backend/
    │   ├── apps/
    │   │   ├── accounts/        # Users, roles, permissions, auth history
    │   │   ├── customers/       # Customers, KYC, documents, risk profiles
    │   │   ├── transactions/    # Accounts, transactions, features, graph
    │   │   ├── monitoring/      # AML rules, watchlist, alerts, assessments
    │   │   ├── ml_engine/       # Models, versions, predictions, explainability
    │   │   ├── cases/           # Investigations, notes, evidence, history
    │   │   ├── reports/         # PDF / CSV compliance reports
    │   │   ├── audit/           # Audit logs and security events
    │   │   └── core/            # Dashboard, notifications, settings, health
    │   ├── config/              # Django settings and root URLs
    │   ├── tests/               # Automated backend tests
    │   ├── manage.py
    │   └── requirements.txt
    ├── frontend/
    │   ├── src/
    │   │   ├── api/             # Axios client + interceptors
    │   │   ├── components/      # Shared UI components
    │   │   ├── layouts/         # App shell, navigation, notification bell
    │   │   ├── pages/           # Dashboard, monitoring, cases, KYC, etc.
    │   │   └── main.tsx
    │   ├── package.json
    │   └── vite.config.ts
    ├── docs/                    # Architecture, API, AML, ML, security guides
    ├── LICENSE
    └── README.md
```

---

## Prerequisites

Install the following before starting:

| Requirement | Minimum Version |
| --- | --- |
| Python | 3.10+ |
| pip | Latest |
| Node.js | 18+ |
| npm | 9+ |
| Git | 2.30+ |
| PostgreSQL | 14+ (optional; SQLite works out of the box) |
| Redis | 7+ (optional; required only for Celery workers) |

Verify your tools:

```powershell
python --version
pip --version
node --version
npm --version
git --version
```

---

## Installation

### 1. Clone the repository

```powershell
git clone https://github.com/Njbalamani/FINSIGHT-AI.git
cd FINSIGHT-AI/FinSight-AI
```

### 2. Backend setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py seed_demo
python manage.py runserver 127.0.0.1:8000
```

On macOS or Linux, activate the virtual environment with:

```bash
source .venv/bin/activate
```

### 3. Frontend setup

Open a new terminal:

```powershell
cd frontend
npm install
npm run dev
```

If PowerShell blocks npm scripts, run:

```powershell
cmd /c "npm install"
cmd /c "npm run dev"
```

### 4. Open the application

| Service | URL |
| --- | --- |
| Analyst Console | http://localhost:5173 |
| REST API | http://127.0.0.1:8000/api/ |
| Swagger UI | http://127.0.0.1:8000/api/docs/ |
| OpenAPI Schema | http://127.0.0.1:8000/api/schema/ |
| Health Check | http://127.0.0.1:8000/api/core/health/ |

### 5. Production-style frontend build

```powershell
cd frontend
cmd /c "npm run build"
```

The static bundle is written to `frontend/dist/`.

---

## Environment Variables

Backend configuration lives in `backend/.env` (copied from `backend/.env.example`).

```env
DJANGO_SECRET_KEY=replace-with-a-long-random-secret
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
CORS_ALLOWED_ORIGINS=http://localhost:5173
DB_ENGINE=sqlite
# PostgreSQL example:
# DB_ENGINE=postgres
# DB_NAME=finsight
# DB_USER=finsight
# DB_PASSWORD=change-me
# DB_HOST=127.0.0.1
# DB_PORT=5432
```

> Never commit a real `.env` file or production secrets. Use a strong, unique `DJANGO_SECRET_KEY` outside local development.

---

## Default Demo Accounts

After running `python manage.py seed_demo`, the following synthetic accounts are available:

| Username | Role | Password |
| --- | --- | --- |
| `admin` | Super Admin | `Password123!` |
| `compliance` | Compliance Officer | `Password123!` |
| `investigator` | AML Investigator | `Password123!` |
| `analyst` | Risk Analyst | `Password123!` |
| `kyc` | KYC Officer | `Password123!` |
| `auditor` | Auditor | `Password123!` |

These credentials are for local demonstration only. Change or remove them before any shared deployment.

---

## Running the Application

| Command | Purpose |
| --- | --- |
| `python manage.py runserver 127.0.0.1:8000` | Start the backend API |
| `python manage.py migrate` | Apply database migrations |
| `python manage.py seed_demo` | Seed synthetic users, customers, transactions, alerts, watchlist, notifications |
| `python manage.py createsuperuser` | Create a Django admin user |
| `npm run dev` | Start the Vite development server |
| `npm run build` | Type-check and build the production frontend |
| `npm run preview` | Preview the production build locally |

Optional background processing:

```powershell
redis-server
celery -A config worker -l info
```

---

## Testing and Verification

Run the backend test suite:

```powershell
cd backend
python -m pytest -q
```

Run Django's system checks:

```powershell
python manage.py check
```

Build and type-check the frontend:

```powershell
cd frontend
cmd /c "npm run build"
```

Current verification status for this build:

- Django system checks: **no issues**
- Backend tests: **7 passed**
- Frontend production build: **successful**

---

## API Overview

Base URL: `http://127.0.0.1:8000/api/`

| Area | Selected Endpoints |
| --- | --- |
| Auth | `POST /auth/login/`, `POST /auth/refresh/`, `GET /auth/me/` |
| Core | `GET /core/health/`, `GET /core/dashboard/`, `GET /core/notifications/` |
| Customers | `/customers/customers/`, `/customers/kyc/`, `/customers/documents/` |
| Transactions | `/transactions/transactions/`, `POST /transactions/transactions/import_csv/`, `GET /transactions/graph/` |
| Monitoring | `/monitoring/rules/`, `/monitoring/alerts/`, `/monitoring/watchlist/` |
| ML Engine | `/ml/models/`, `POST /ml/models/train/`, `POST /ml/predictions/score_transaction/` |
| Cases | `/cases/cases/`, `POST /cases/cases/{id}/update_status/` |
| Reports | `POST /reports/reports/generate/`, `GET /reports/reports/{id}/download/` |
| Audit | `/audit/logs/`, `/audit/security-events/` |

Full endpoint documentation: [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md).

---

## Analyst Console Pages

| Page | Purpose |
| --- | --- |
| Dashboard | Executive metrics, trends, KYC mix, model status |
| Customers / Customer Profile | KYC overview, risk reasons, recalculation |
| Transactions | Ingestion, monitoring, CSV import, status |
| Network Graph | Transaction relationship visualization |
| AML Monitoring | Alerts, summary cards, case creation, CSV export |
| AI Anomalies | ML predictions and anomaly review |
| Rules | Configure and seed AML rules |
| Watchlist | Internal demo watchlist management |
| Cases / Case Detail | Assignment, notes, evidence, linked transactions |
| Reports | Generate and download PDF/CSV reports |
| Notifications | In-app alert notifications |
| Audit Logs | Compliance audit trail |
| Settings | Platform configuration |

---

## Security and Responsible Use

- All seeded customers, accounts, transactions, watchlist entries, and notifications are **synthetic**.
- No real sanctions, PEP, or KYC data provider is connected.
- Watchlist matching is an internal demonstration aid; it does not replace a licensed screening service.
- Machine-learning metrics are computed on synthetic data and are not production performance guarantees.
- Risk and anomaly scores support analysts; they are **not proof of criminal activity**.
- Reports are **internal investigation outputs**, not official regulatory filings.
- Rotate secrets, disable demo accounts, enforce HTTPS, and review permissions before any shared or production deployment.

---

## Roadmap

- [ ] Integrate a licensed sanctions and PEP screening provider.
- [ ] Add background job scheduling for continuous re-screening.
- [ ] Add role-scoped audit exports and report templates.
- [ ] Add Docker and CI/CD pipelines.
- [ ] Add richer entity-resolution and false-positive suppression.
- [ ] Add model drift monitoring and retraining schedules.

---

## Contributing

Contributions are welcome.

1. Fork the repository.
2. Create a feature branch: `git checkout -b feature/my-feature`.
3. Make your changes and add tests where appropriate.
4. Run `python -m pytest -q` and `npm run build`.
5. Open a pull request with a clear description.

Please keep changes aligned with the responsible-use notes above.

---

## License

This project is released under the **MIT License**.

```text
MIT License

Copyright (c) 2026 N J Bala Manikantan

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

See [LICENSE](LICENSE) for the full text.

---

## Author

**N J Bala Manikantan**

- GitHub: [@Njbalamani](https://github.com/Njbalamani)
- Repository: [FINSIGHT-AI](https://github.com/Njbalamani/FINSIGHT-AI)

---

Built with Django, React, and a focus on explainable compliance workflows.
