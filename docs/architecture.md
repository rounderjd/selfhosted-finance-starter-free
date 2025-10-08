# Architecture Overview

The project is split into two layers:

1. **Foundation (Firefly III Stack)**
   - Docker Compose orchestrates Firefly III, Postgres, and Adminer.
   - All stateful data lives in Postgres (`firefly` database) and persistent volumes.
   - Firefly exposes a REST API for custom integrations.

2. **Automation Tooling (Scripts + Future Workers)**
   - `scripts/normalize_csv.py` standardises bank exports into Firefly-ready payloads.
   - `scripts/fetch_fx_rates.py` records hourly exchange rates from [exchangerate.host](https://exchangerate.host/) with no API key.
   - Cron/Task queues can call these scripts until you adopt a more robust worker (e.g., Celery, BullMQ, Temporal).

## Data Flow
1. **Acquisition** – Grab transactions from banks using CSV/OFX downloads or light-weight scrapers.
2. **Normalization** – Run `normalize_csv.py` to map institution-specific columns into a canonical format.
3. **FX Enrichment** – Lookup conversion rates for USD↔CAD using the cached table produced by `fetch_fx_rates.py`.
4. **Ingestion** – Push transactions to Firefly’s API (`/api/v1/transactions`) or a direct Postgres load job.
5. **Budgeting** – Firefly handles category budgets, rollovers, and reporting.
6. **Dashboards** – Use Firefly UI immediately; add read-only access via Superset/Metabase/Next.js later.

## Environments
- **Local/Homelab** – Docker Compose with `.env` files stored locally.
- **Production** – Same Compose file or Kubernetes manifests; secrets sourced from Vault/Kubernetes Secrets.

## Secrets Management
- Store `.env` files outside of version control.
- For GitHub Actions, add secrets (`FIREFLY_APP_KEY`, `POSTGRES_PASSWORD`, etc.) via `gh secret set`.
- Sensitive credentials from `/srv/countrycat/gemini/credentials` should be copied into an `.env` file and then uploaded as secrets.

## Generating the Firefly APP_KEY
1. Bring containers up with a temporary key placeholder.
2. Exec into the container and run Laravel’s key generator:
   ```bash
   docker compose exec firefly php artisan key:generate --show
   ```
3. Copy the output into `env/firefly.env` and redeploy.

## Future Enhancements
- Swap CSV scrapers for aggregator APIs (Plaid, Flinks) when you are ready to pay.
- Add a worker service to automate imports, deduplicate transactions, and push notifications.
- Build a dedicated analytics service for FX-adjusted net worth snapshots.
