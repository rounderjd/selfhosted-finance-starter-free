# Self-Hosted Finance Starter

This repository jump-starts a fully self-hosted personal finance dashboard that unifies Canadian and U.S. bank activity while keeping operating costs at zero. It ships with a Docker Compose stack for [Firefly III](https://www.firefly-iii.org/), helper scripts for free foreign exchange data, and guidance on automating imports without paid aggregators.

## Why Firefly III
Firefly III is a mature open-source finance manager with multi-currency support, budget envelopes, and a REST API. Using it lets you defer custom UI work until ingest and FX pipelines are solid. When you are ready for bespoke dashboards, you can read the same Postgres database from a Next.js or Superset front end.

## Stack Overview
- **Firefly III** – Core budgeting and transaction dashboard.
- **Postgres** – Primary datastore for Firefly and any custom analytics.
- **Adminer** – Optional admin console for quick inspection.
- **FX Fetcher Script** – Pulls exchange rates from the free exchangerate.host API and persists them locally for reproducible reporting.
- **Scripts** – Stubs for CSV normalization and future automation queues.

```
.
├── docker-compose.yml
├── README.md
├── env
│   ├── firefly.env.example
│   └── postgres.env.example
├── scripts
│   ├── fetch_fx_rates.py
│   └── normalize_csv.py
└── docs
    ├── architecture.md
    └── roadmap.md
```

## Quick Start
1. Copy `.env` templates and fill in secrets.
   ```bash
   cp env/firefly.env.example env/firefly.env
   cp env/postgres.env.example env/postgres.env
   ```
2. Generate an `APP_KEY` for Firefly inside the container once (see docs/architecture.md).
3. Launch the stack.
   ```bash
   docker compose up -d
   ```
4. Visit `https://localhost:8200/` (Traefik optional) or `http://localhost:8080/` if you expose Firefly directly.
5. Import sample transactions via the Firefly web UI or the CSV script in `scripts/normalize_csv.py`.

## Automation Path
- Use cron/BullMQ workers to log in to banks that support free exports (CSV/OFX).
- Drop files into a “landing” folder and trigger `normalize_csv.py` to convert into Firefly API payloads.
- Schedule `fetch_fx_rates.py` hourly to update conversion tables.
- When satisfied, add a Next.js dashboard reading from the same Postgres database for custom cross-border views.

## GitHub Secrets
Sensitive values (API tokens, database passwords, Firefly APP_KEY) must **never** be committed. Use GitHub repository secrets (Settings → Secrets and variables → Actions) or configure them via the CLI:
```bash
APP_KEY=$(grep APP_KEY env/firefly.env)
gh secret set FIREFLY_APP_KEY --body "${APP_KEY#APP_KEY=}"
```
For secrets stored under `/srv/countrycat/gemini/credentials`, load them with a wrapper script that pipes each key to `gh secret set` without echoing the value.

## Next Steps
- Read `docs/architecture.md` for the ingestion roadmap.
- Prototype scheduled CSV pulls for your top U.S. and Canadian banks.
- Iterate on dashboards once historical data is flowing reliably.
