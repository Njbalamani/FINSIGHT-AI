# Testing Guide

## Automated backend tests
```powershell
cd D:\FinSight-AI\backend
.\.venv\Scripts\Activate.ps1
python -m pytest
```

## What is covered
- Auth login + `/me`
- RBAC restriction (auditor cannot create users)
- Transaction ingestion and duplicate detection
- AML rule trigger (large amount) and monitoring result creation
- Dashboard stats endpoint
- ML training and scoring with explanation payload
- Risk profile update path

## Manual smoke test
1. Start backend and frontend.
2. Login as `admin` / `Password123!`.
3. Open Dashboard (stats + new KYC/model/alert metrics should load).
4. Open Transactions, run monitoring on a row.
5. Open AML Monitoring / AI Anomalies / Cases to confirm generated records.
6. Click `Create Case` on an alert and confirm the linked case.
7. Open Watchlist (seeded demo entries) and Notifications (bell / page).
8. Recalculate a customer's risk from the customer profile.
9. Generate a PDF report from Reports page and download it.

## Frontend build check
```powershell
cd D:\FinSight-AI\frontend
cmd /c "npm run build"
```
