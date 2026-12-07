# Installation Guide

## Prerequisites
- Python 3.12+
- Node.js 20+ (npm)
- Optional: PostgreSQL 14+, Redis (for non-eager Celery)

## Backend setup (PowerShell)
```powershell
cd D:\FinSight-AI\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py seed_demo
python manage.py runserver 127.0.0.1:8000
```

## Frontend setup
```powershell
cd D:\FinSight-AI\frontend
cmd /c "npm install"
cmd /c "npm run dev"
```

## PostgreSQL setup
1. Create DB/user in PostgreSQL.
2. Update `backend/.env` (`DB_ENGINE=postgres`, DB_* values).
3. Run `python manage.py migrate` and `python manage.py seed_demo`.

## Redis/Celery (optional)
Default is `CELERY_TASK_ALWAYS_EAGER=True` for local demo.
For async mode:
```powershell
# .env
CELERY_TASK_ALWAYS_EAGER=False
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```
Run worker:
```powershell
cd D:\FinSight-AI\backend
.\.venv\Scripts\Activate.ps1
celery -A config worker -l info -P solo
```
