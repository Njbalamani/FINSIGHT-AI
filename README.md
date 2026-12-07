# FinSight AI

**AI-Powered Enterprise Financial Risk, AML & Compliance Intelligence Platform**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.x-092E20?logo=django&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5.6-3178C6?logo=typescript&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Demo%20Build-orange)

FinSight AI is a full-stack compliance intelligence platform for transaction monitoring, AML rule evaluation, machine-learning anomaly detection, KYC review, case investigation, and regulatory-style reporting. It combines a Django REST backend with a React + TypeScript analyst console and ships with clearly labelled synthetic demo data.

> **Responsible use:** This is a demonstration build. All data is synthetic, ML metrics are measured on synthetic holdout data, and anomaly/risk scores are investigation aids, not proof of criminal activity.

---

## Repository Layout

The complete project is deployed inside the **[FinSight-AI](FinSight-AI/)** folder.

```text
FINSIGHT-AI/
├── README.md          # Repository landing page
└── FinSight-AI/       # Project folder
    ├── README.md      # Full platform documentation
    ├── LICENSE
    ├── backend/       # Django REST API
    ├── frontend/      # React + TypeScript console
    └── docs/          # Architecture, API, AML, ML, security guides
```

| Resource | Location |
| --- | --- |
| Full documentation | [FinSight-AI/README.md](FinSight-AI/README.md) |
| Backend setup | [FinSight-AI/README.md#installation](FinSight-AI/README.md#installation) |
| Frontend documentation | [FinSight-AI/frontend/README.md](FinSight-AI/frontend/README.md) |
| API reference | [FinSight-AI/docs/API_DOCUMENTATION.md](FinSight-AI/docs/API_DOCUMENTATION.md) |
| License | [FinSight-AI/LICENSE](FinSight-AI/LICENSE) |

---

## Quick Start

```powershell
git clone https://github.com/Njbalamani/FINSIGHT-AI.git
cd FINSIGHT-AI/FinSight-AI/backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py seed_demo
python manage.py runserver 127.0.0.1:8000
```

```powershell
cd FINSIGHT-AI/FinSight-AI/frontend
npm install
npm run dev
```

Open http://localhost:5173 and log in with `admin` / `Password123!`.

---

## Documentation Map

| Document | Purpose |
| --- | --- |
| [Platform README](FinSight-AI/README.md) | Features, architecture, installation, API overview |
| [Frontend README](FinSight-AI/frontend/README.md) | React console setup and page reference |
| [System Architecture](FinSight-AI/docs/SYSTEM_ARCHITECTURE.md) | Component and data-flow design |
| [API Documentation](FinSight-AI/docs/API_DOCUMENTATION.md) | REST endpoint reference |
| [AML Rule Engine](FinSight-AI/docs/AML_RULE_ENGINE.md) | Rules R001–R011 and watchlist matching |
| [AI/ML Architecture](FinSight-AI/docs/AI_ML_ARCHITECTURE.md) | Training, scoring, and explainability |
| [Security Documentation](FinSight-AI/docs/SECURITY_DOCUMENTATION.md) | Auth, RBAC, and responsible use |
| [Testing Guide](FinSight-AI/docs/TESTING_GUIDE.md) | Automated and manual verification |

---

## License

Released under the **MIT License**. Copyright (c) 2026 **N J Bala Manikantan**.

See [FinSight-AI/LICENSE](FinSight-AI/LICENSE) for the full text.

---

## Author

**N J Bala Manikantan**

- GitHub: [@Njbalamani](https://github.com/Njbalamani)
- Repository: [FINSIGHT-AI](https://github.com/Njbalamani/FINSIGHT-AI)
