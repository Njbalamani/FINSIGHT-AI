# API Documentation

Base URL: `http://127.0.0.1:8000/api/`
Auth: JWT Bearer token (`Authorization: Bearer <access>`), except login/health.

## Auth
- `POST /auth/login/` - obtain access/refresh + user payload
- `POST /auth/refresh/` - refresh token
- `POST /auth/logout/` - blacklist refresh
- `GET /auth/me/`
- CRUD: `/auth/users/`, `/auth/roles/`, `/auth/permissions/` (Super Admin)
- Read: `/auth/login-history/` (Super Admin/Auditor)

## Core
- `GET /core/health/`
- `GET /core/dashboard/` (auth) - includes totals, KYC status, 30-day trends, rule distribution, model performance, `high_risk_open_alerts`, `avg_case_resolution_hours`
- `GET /core/settings/` (admin/compliance)
- CRUD/list: `/core/notifications/` (own notifications)
- `GET /core/notifications/unread_count/`
- `POST /core/notifications/{id}/mark_read/`
- `POST /core/notifications/mark_all_read/`

## Customers / KYC
- CRUD: `/customers/customers/`
- `GET /customers/customers/{id}/summary/`
- `POST /customers/customers/{id}/recalculate_risk/`
- CRUD: `/customers/documents/`
- CRUD: `/customers/kyc/`
- `POST /customers/kyc/{id}/update_status/` `{status, notes}`
- CRUD: `/customers/beneficial-owners/`
- CRUD/read: `/customers/risk-profiles/`

## Transactions
- CRUD: `/transactions/accounts/`
- CRUD/list: `/transactions/transactions/`
- `POST /transactions/transactions/import_csv/` multipart `file`
- `POST /transactions/transactions/{id}/monitor/`
- `GET /transactions/transactions/stats/`
- `GET /transactions/graph/?customer_id=&depth=`

## Monitoring / AML
- CRUD: `/monitoring/rules/`
- `POST /monitoring/rules/seed_defaults/`
- Read: `/monitoring/results/`
- CRUD: `/monitoring/alerts/`
- `GET /monitoring/alerts/summary/`
- `POST /monitoring/alerts/{id}/update_status/`
- `POST /monitoring/alerts/{id}/create_case/`
- CRUD: `/monitoring/watchlist/` (internal demo watchlist entries)
- Read: `/monitoring/risk-assessments/`

## ML Engine
- CRUD: `/ml/models/`
- `POST /ml/models/train/` `{model_type, name?}`
- Read: `/ml/versions/`
- `POST /ml/versions/{id}/activate/`
- Read: `/ml/predictions/`
- `POST /ml/predictions/score_transaction/` `{transaction_id}`
- `GET /ml/predictions/active_model/`

## Cases
- CRUD: `/cases/cases/`
- `POST /cases/cases/{id}/assign/` `{assigned_to, note}`
- `POST /cases/cases/{id}/update_status/` `{status, note, final_decision?, risk_assessment_summary?}`
- `POST /cases/cases/{id}/add_note/` `{content, is_internal}`
- `POST /cases/cases/{id}/add_evidence/` multipart `file`, `description`
- `POST /cases/cases/{id}/add_transaction/` `{transaction_id, note}`
- Read: `/cases/evidence/`

## Reports
- CRUD/list: `/reports/reports/`
- `POST /reports/reports/generate/` `{report_type, format}`
- `GET /reports/reports/{id}/download/`

## Audit
- Read: `/audit/logs/`
- Read: `/audit/security-events/`

## Swagger
- `GET /api/schema/`
- `GET /api/docs/`
