# Roadmap

## Phase 0 – Validation
- Confirm each bank provides reliable CSV/OFX exports.
- Document column mappings per institution for `normalize_csv.py`.
- Test Firefly III locally with sample data.

## Phase 1 – Automation Basics
- Schedule nightly CSV pulls (cron + headless browser where needed).
- Store raw exports in `/data/raw/<institution>/<date>.csv`.
- Extend `normalize_csv.py` with institution-specific parsers.
- Push normalized transactions via Firefly API (token = personal access token).

## Phase 2 – FX & Reporting
- Run `fetch_fx_rates.py` hourly and persist to Postgres or a local Parquet store.
- Enrich transactions with CAD/USD equivalents before ingestion.
- Build Grafana/Metabase dashboards using the same Postgres database.

## Phase 3 – Alerts & UX
- Configure email/Matrix alerts when budgets exceed thresholds.
- Roll out a family-friendly read-only dashboard (Next.js or Home Assistant panel).
- Harden authentication (SSO with Authentik/Keycloak, 2FA, VPN access).

## Phase 4 – Expansion
- Integrate aggregator APIs for banks that block automation.
- Add receipt OCR pipeline (Paperless-ngx) and link documents to transactions.
- Implement forecasting (Prophet or simple moving averages) for cashflow projections.
