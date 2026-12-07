# Security Documentation

## Implemented controls
- JWT authentication (access/refresh), refresh rotation + blacklist on logout.
- Role-based access control (Super Admin, Compliance Officer, AML Investigator, Risk Analyst, KYC Officer, Auditor).
- Password hashing via Django auth.
- Input validation via DRF serializers/model constraints.
- DRF throttling (anon/user/login scopes).
- Audit logging middleware for mutating API requests; audit log model for investigation/admin actions.
- Evidence upload restrictions (extension allowlist, max size 10MB).
- CORS/CSRF trusted origins configured via environment.
- Sensitive fields masked where applicable (national IDs stored as masked demo values).

## Data handling
- Development/demo uses synthetic data only.
- No real credentials/secrets committed; `.env.example` provided.
- Reports/evidence are internal and access-controlled by authenticated roles.

## Recommended production hardening
- Set strong `DJANGO_SECRET_KEY`, `DEBUG=False`, strict hosts.
- Use PostgreSQL with TLS and managed secrets.
- Use HTTPS, secure cookies, HSTS, and reverse-proxy limits.
- Add object-level permissions per case/team and field-level encryption for PII.
- Integrate real KYC/sanctions providers through vetted connectors.
- Add SIEM forwarding, immutable audit storage, malware scanning for uploads.
- Perform security testing (SAST/DAST/pentest) before production use.
