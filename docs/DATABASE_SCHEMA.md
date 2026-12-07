# Database Schema

## Main entities
- **accounts_role / accounts_permission / accounts_user**: RBAC and users.
- **accounts_loginhistory / accounts_usersession**: auth tracking.
- **customers_customer**: customer profile + PEP/sanctions status fields.
- **customers_customerdocument**: identity/supporting docs metadata.
- **customers_kycrecord / customers_kycverificationhistory**: KYC workflow.
- **customers_beneficialowner**: ownership info.
- **customers_riskprofile**: current risk score/level/reasons.
- **transactions_bankaccount**: customer accounts.
- **transactions_transaction**: financial transaction records.
- **transactions_transactionfeature**: engineered features per transaction.
- **monitoring_monitoringrule / monitoring_monitoringresult**: rule config and hits.
- **monitoring_amlalert**: alerts from rules/ML.
- **monitoring_riskassessment**: risk assessment history.
- **ml_engine_aimodel / ml_engine_modelversion / ml_engine_modelprediction**: ML registry/scoring.
- **cases_investigationcase / cases_casetransaction / cases_caseassignment / cases_investigationnote / cases_evidencedocument / cases_casestatushistory**: case workflow.
- **reports_compliancereport**: generated report metadata/files.
- **audit_auditlog / audit_securityevent**: audit/security records.

```mermaid
erDiagram
  accounts_role ||--o{ accounts_user : has
  accounts_user ||--o{ accounts_loginhistory : logs
  accounts_user ||--o{ accounts_usersession : sessions

  customers_customer ||--|| customers_kycrecord : has
  customers_customer ||--|| customers_riskprofile : has
  customers_customer ||--o{ customers_customerdocument : owns
  customers_customer ||--o{ customers_beneficialowner : has
  customers_customer ||--o{ transactions_bankaccount : owns
  customers_customer ||--o{ transactions_transaction : sends
  customers_customer ||--o{ transactions_transaction : receives

  transactions_bankaccount ||--o{ transactions_transaction : source
  transactions_bankaccount ||--o{ transactions_transaction : destination
  transactions_transaction ||--|| transactions_transactionfeature : features
  transactions_transaction ||--o{ monitoring_monitoringresult : evaluated
  monitoring_monitoringrule ||--o{ monitoring_monitoringresult : triggers
  monitoring_monitoringrule ||--o{ monitoring_amlalert : creates
  transactions_transaction ||--o{ monitoring_amlalert : flags
  customers_customer ||--o{ monitoring_amlalert : related

  ml_engine_aimodel ||--o{ ml_engine_modelversion : versions
  ml_engine_modelversion ||--o{ ml_engine_modelprediction : predicts
  transactions_transaction ||--o{ ml_engine_modelprediction : scored

  monitoring_amlalert ||--o{ cases_investigationcase : escalates
  customers_customer ||--o{ cases_investigationcase : subject
  cases_investigationcase ||--o{ cases_investigationnote : notes
  cases_investigationcase ||--o{ cases_evidencedocument : evidence
  cases_investigationcase ||--o{ cases_casestatushistory : history
  cases_investigationcase ||--o{ cases_caseassignment : assignments
  cases_investigationcase ||--o{ cases_casetransaction : links
  transactions_transaction ||--o{ cases_casetransaction : linked

  accounts_user ||--o{ reports_compliancereport : generates
  accounts_user ||--o{ audit_auditlog : acts
```

## Notes
- Uses Django ORM migrations for schema creation.
- Indexes added for transaction IDs/timestamps/amount/suspicious and audit lookups.
- JSON fields used for configurable rule thresholds, ML explanations, metrics, and report summaries.
