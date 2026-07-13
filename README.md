# StatDash

StatDash is a React and FastAPI starter kit for responsible statistical dashboards. It accepts CSV and Excel files, previews and validates ingestion, supports semantic type review, calculates descriptive and diagnostic statistics, and exports PDF or DOCX reports from one canonical result.

## Quick start

### Docker

```bash
docker compose up --build
```

Open `http://localhost:5173`. API documentation is at `http://localhost:8000/docs`.

### Manual setup

Requirements: Python 3.12, Node.js 22, and npm 10 or newer.

Windows PowerShell:

```powershell
./scripts/setup.ps1
./scripts/start-dev.ps1
```

macOS or Linux:

```bash
chmod +x scripts/*.sh
./scripts/setup.sh
./scripts/start-dev.sh
```

## Included foundation

- CSV and Excel upload with MIME/signature, encoding, expansion, and configurable resource checks
- temporary UUID sessions with enforced expiry, scheduled cleanup, and safe deletion
- preview-before-analysis, semantic type override, exclusions, missingness, duplicates, and type-aware profiles
- exploratory IQR outlier diagnostics
- Shapiro–Wilk workflow with reproducible sampling
- Pearson and Spearman correlation with pairwise sample sizes
- configured PDF and DOCX reports from the canonical analysis result
- responsive light and dark analytical workspace
- three synthetic demo datasets, backend/frontend regression tests, and reproducible Docker setup

The v1.0 scope intentionally excludes authentication, permanent storage, regression, ANOVA, forecasting, clustering, and AI-generated conclusions.

## Configuration and privacy

Copy `backend/.env.example` to `backend/.env`. Every limit uses the `STATDASH_` prefix. Set `VITE_API_URL` only when the frontend and API use different origins.

Uploads live in a temporary local session directory and expire after 30 minutes by default. Expiry is checked on every access and the API runs scheduled cleanup. Do not use this starter as-is for regulated decision support.

## Structure

- `frontend/` — React + TypeScript + Vite
- `backend/` — FastAPI, pandas, SciPy, PDF/DOCX reports
- `scripts/` — Windows and Unix setup helpers
- `docs/` — architecture notes
- `demo-data/` — synthetic fixture

StatDash first-party materials are proprietary and licensed commercially. Redistribution as a standalone starter kit or public source repository is prohibited. See the root [commercial license](LICENSE), [licensing guide](docs/LICENSING.md), and [third-party inventory](THIRD_PARTY_LICENSES.md).

## Release package

Create a validated source archive with `./scripts/package.ps1` on Windows or `./scripts/package.sh` on macOS/Linux. The command checks required product files and version alignment, excludes dependencies, caches, temporary sessions, secrets, and build output, then writes `release/statdash-v1.0.0-source.zip`.

## Documentation

Start with [Quick Start](docs/QUICK_START.md), then see [Configuration](docs/CONFIGURATION.md), [User Guide](docs/USER_GUIDE.md), [API Guide](docs/API.md), [Architecture](docs/ARCHITECTURE.md), [Customization](docs/CUSTOMIZATION.md), [Extending StatDash](docs/EXTENDING.md), [Deployment](docs/DEPLOYMENT.md), [Licensing](docs/LICENSING.md), [Troubleshooting](docs/TROUBLESHOOTING.md), and [FAQ](docs/FAQ.md).
