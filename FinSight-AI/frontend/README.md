# FinSight AI — Analyst Console

**React + TypeScript frontend for the FinSight AI compliance intelligence platform**

![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5.6-3178C6?logo=typescript&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-6-646CFF?logo=vite&logoColor=white)
![Tailwind](https://img.shields.io/badge/Tailwind-CSS-06B6D4?logo=tailwindcss&logoColor=white)
![Recharts](https://img.shields.io/badge/Recharts-Charts-22B5BF)
![License](https://img.shields.io/badge/License-MIT-green)

This package is the analyst-facing web console for FinSight AI. It delivers the executive dashboard, transaction monitoring, AML alerts, watchlist, case investigations, KYC review, reports, notifications, and audit views through a responsive React single-page application.

> **Responsible use:** This is a demonstration build with synthetic data. Risk and anomaly scores are investigation aids, not proof of criminal activity. See the root [README](../README.md) for full platform notes.

---

## Table of Contents

| # | Section | Description |
| :--: | --- | --- |
| 01 | [Overview](#overview) | Frontend purpose and scope |
| 02 | [Features](#features) | Screens and capabilities |
| 03 | [Architecture](#architecture) | Component and data flow |
| 04 | [Authentication Flow](#authentication-flow) | Token handling and protected routes |
| 05 | [Tech Stack](#tech-stack) | Libraries and tooling |
| 06 | [Project Structure](#project-structure) | Source layout |
| 07 | [Prerequisites](#prerequisites) | Required tools |
| 08 | [Installation](#installation) | Local setup |
| 09 | [Available Scripts](#available-scripts) | npm commands |
| 10 | [API Configuration](#api-configuration) | Dev proxy and base URL |
| 11 | [Analyst Console Pages](#analyst-console-pages) | Page reference |
| 12 | [Testing and Verification](#testing-and-verification) | Type-check and build |
| 13 | [License](#license) | MIT license terms |
| 14 | [Author](#author) | Maintainer |

---

## Overview

The FinSight AI Analyst Console is a Vite-powered React application that talks to the Django REST API through JWT authentication. It is designed for compliance analysts, investigators, and risk officers who need a fast, consistent workflow across monitoring, investigation, and reporting.

Key goals:

- Clear, real-time visibility into portfolio risk and alert volume.
- Explainable AML alerts with one-click escalation to cases.
- Consistent navigation and reusable UI primitives.
- Safe token handling with automatic refresh and route protection.

---

## Features

- Executive dashboard with KPI cards, 30-day trends, KYC mix, and model status.
- Customer directory, profiles, KYC records, documents, and risk recalculation.
- Transaction explorer with monitoring actions, CSV import, and status indicators.
- Interactive transaction network graph.
- AML monitoring with severity/status filters, alert summary cards, CSV export, and case creation.
- Machine-learning anomaly review with explainability payloads.
- Configurable AML rules and internal watchlist management.
- Case workspace with assignment, notes, evidence, linked transactions, and status history.
- Report generation and download (PDF/CSV).
- In-app notifications with unread badge and mark-as-read.
- Audit log and security event views.
- Responsive layout with collapsible navigation and role-aware UI.

---

## Architecture

```mermaid
flowchart LR
  B["Browser"] --> R["React Router"]
  R --> P["Pages"]
  P --> C["Reusable UI Components"]
  P --> A["Axios API Client"]
  P --> X["Auth Context"]
  X --> A
  A -->|"/api proxy"| API["Django REST API"]
  A -->|"/media proxy"| MEDIA["Uploaded Media"]
  P --> CH["Recharts Visualizations"]
```

---

## Authentication Flow

```mermaid
sequenceDiagram
  participant U as User
  participant UI as Login Page
  participant API as Django API
  participant LS as localStorage
  U->>UI: Enter credentials
  UI->>API: POST /api/auth/login/
  API-->>UI: access + refresh + user
  UI->>LS: Persist tokens and user
  UI->>UI: Redirect to Dashboard
  U->>UI: Navigate to protected page
  UI->>API: GET /api/... with Bearer token
  API-->>UI: Response or 401
  UI->>API: POST /api/auth/refresh/ on 401
  API-->>UI: New access token
```

---

## Tech Stack

| Layer | Technology |
| --- | --- |
| Framework | React 18 |
| Language | TypeScript 5.6 |
| Build Tool | Vite 6 |
| Routing | React Router 7 |
| HTTP Client | Axios |
| Charts | Recharts |
| Icons | lucide-react |
| Styling | Tailwind CSS |
| Linting | ESLint + typescript-eslint |

---

## Project Structure

```text
frontend/
├── src/
│   ├── api/
│   │   └── client.ts          # Axios instance, JWT header, refresh interceptor
│   ├── components/
│   │   ├── Protected.tsx      # Route guard
│   │   └── ui.tsx             # Shared UI primitives
│   ├── context/
│   │   ├── AuthContext.tsx    # Login/logout and session state
│   │   └── auth.ts
│   ├── layouts/
│   │   └── AppLayout.tsx      # Sidebar, header, notification bell
│   ├── pages/                 # Dashboard, monitoring, cases, KYC, etc.
│   ├── App.tsx                # Route table
│   ├── main.tsx               # App bootstrap
│   └── index.css              # Tailwind entry
├── index.html
├── package.json
├── tailwind.config.js
├── tsconfig*.json
└── vite.config.ts
```

---

## Prerequisites

| Requirement | Minimum Version |
| --- | --- |
| Node.js | 18+ |
| npm | 9+ |
| FinSight AI backend | Running on `http://127.0.0.1:8000` |

---

## Installation

```powershell
cd frontend
npm install
npm run dev
```

If PowerShell blocks npm scripts, use:

```powershell
cmd /c "npm install"
cmd /c "npm run dev"
```

The development server runs at http://localhost:5173.

---

## Available Scripts

| Command | Purpose |
| --- | --- |
| `npm run dev` | Start the Vite development server with HMR |
| `npm run build` | Type-check and build for production |
| `npm run preview` | Preview the production build locally |
| `npm run lint` | Run ESLint |

---

## API Configuration

During development, Vite proxies API and media requests to the Django backend:

```ts
server: {
  port: 5173,
  proxy: {
    '/api':   { target: 'http://127.0.0.1:8000', changeOrigin: true },
    '/media': { target: 'http://127.0.0.1:8000', changeOrigin: true },
  }
}
```

The Axios client uses a relative `baseURL` of `/api`, so no hard-coded host is required in frontend code.

---

## Analyst Console Pages

| Page | Purpose |
| --- | --- |
| Login | JWT authentication |
| Dashboard | Executive KPI and trend overview |
| Customers | Customer directory and search |
| Customer Profile | KYC, risk reasons, recalculation |
| KYC | KYC record review and status updates |
| Transactions | Transaction explorer, import, monitoring |
| Network Graph | Transaction relationship visualization |
| AML Monitoring | Alerts, summary cards, case creation, CSV export |
| AI Anomalies | ML predictions and explanations |
| Rules | AML rule configuration and seeding |
| Watchlist | Internal demo watchlist entries |
| Cases | Investigation queue |
| Case Detail | Notes, evidence, linked transactions, history |
| Reports | Generate and download PDF/CSV reports |
| Notifications | In-app alert notifications |
| Audit Logs | Compliance audit trail |
| Model Monitoring | Active model and metrics |
| Risk Assessment | Aggregate risk view |
| Settings | Platform configuration |
| Users and Roles | User and role administration |

---

## Testing and Verification

```powershell
cd frontend
cmd /c "npm run build"
```

This runs TypeScript project checks and a production Vite build. A successful build is the primary frontend verification gate for this demo.

---

## License

This project is released under the **MIT License**.

Copyright (c) 2026 **N J Bala Manikantan**

See the root [LICENSE](../LICENSE) for the full text.

---

## Author

**N J Bala Manikantan**

- GitHub: [@Njbalamani](https://github.com/Njbalamani)
- Repository: [FINSIGHT-AI](https://github.com/Njbalamani/FINSIGHT-AI)

---

Part of the FinSight AI platform. See the root [README](../README.md) for backend setup, architecture, and full documentation.
