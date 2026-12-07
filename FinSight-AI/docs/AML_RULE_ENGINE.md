# AML Rule Engine

## Purpose
Configurable rule-based monitoring for suspicious transaction patterns. Rules produce monitoring results and AML alerts for analyst review.

## Workflow
```mermaid
flowchart TD
  T[Transaction Ingested] --> F[Feature Extraction]
  F --> R[Load Enabled Rules]
  R --> E[Evaluate Rule Conditions]
  E -->|No hit| N[Store MonitoringResult triggered=false]
  E -->|Hit| Y[Store MonitoringResult triggered=true]
  Y --> A[Create/Reuse AML Alert]
  A --> C[Auto-create Case for HIGH/CRITICAL]
  A --> P[Update Customer Risk Profile]
```

## Default rules
- R001 Large Amount (LARGE_AMOUNT)
- R002 Rapid Repeated Transactions (RAPID_REPEAT)
- R003 Structuring / Smurfing (STRUCTURING)
- R004 Unusual Frequency (HIGH_FREQUENCY)
- R005 Circular Transaction Pattern (CIRCULAR)
- R006 Dormant Account Activity (DORMANT_ACTIVITY)
- R007 Unusual Cross-Border Activity (CROSS_BORDER)
- R008 Sudden Behavior Change (BEHAVIOR_CHANGE)
- R009 High-Risk Counterparty (HIGH_RISK_COUNTERPARTY)
- R010 Unusual Account-to-Account Transfer (UNUSUAL_ACCOUNT_TRANSFER)
- R011 Watchlist Match (WATCHLIST_MATCH)

## Watchlist matching
`R011` compares active `WatchlistEntry` records against transaction parties, accounts, countries, and description/reference text. Supported entry types: `NAME`, `ACCOUNT`, `COUNTRY`, `CUSTOMER_ID`, `KEYWORD`. Entries are internal demo data (`source=INTERNAL_DEMO`), not a real sanctions feed. High/critical hits create in-app notifications for reviewers.

## Rule fields
- rule_id, name, description, rule_type, severity, threshold(JSON), is_enabled
- Each hit stores explanation + details + transaction reference.

## Configurability
Rules are manageable through `/api/monitoring/rules/` and the Rules UI page. Thresholds are JSON (example: `{"amount":10000}` or `{"count":5,"window_hours":24}`).

## Notes
- Rules are deterministic and explainable.
- Circular detection is a simple lookback pattern (A->B and B->A in window), suitable for demo/extension.
- High-risk country list is a small demo placeholder and should be configured for real use.
- Watchlist matching is a demo aid only and does not replace a licensed sanctions/PEP screening provider.
