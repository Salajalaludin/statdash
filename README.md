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
- Shapiro-Wilk workflow with reproducible sampling
- Pearson and Spearman correlation with pairwise sample sizes
- confidence intervals for means, medians, and category shares
- row filters that restrict every statistic and report to one segment
- group comparisons (Welch's t / Mann–Whitney, Welch's ANOVA / Kruskal–Wallis) with effect sizes, post-hoc tests, and multiple-testing adjustment
- cross-tabulations (chi-square / Fisher) with Cramér's V and residual shading
- linear regression with categorical predictors, VIF, and residual diagnostics
- reproducible Python and R scripts that recompute the analysis from the original file
- configured PDF and DOCX reports from the canonical analysis result
- responsive light and dark analytical workspace
- three synthetic demo datasets, backend/frontend regression tests, and reproducible Docker setup

The scope intentionally excludes authentication, permanent storage, forecasting, clustering, and AI-generated conclusions.

## Configuration and privacy

Copy `backend/.env.example` to `backend/.env`. Every limit uses the `STATDASH_` prefix. Set `VITE_API_URL` only when the frontend and API use different origins.

Uploads live in a temporary local session directory and expire after 30 minutes by default. Expiry is checked on every access and the API runs scheduled cleanup. Do not use this starter as-is for regulated decision support.

## Structure

- `frontend/` - React + TypeScript + Vite
- `backend/` - FastAPI, pandas, SciPy, PDF/DOCX reports
- `scripts/` - Windows and Unix setup helpers
- `docs/` - architecture notes
- `demo-data/` - synthetic fixture

StatDash first-party materials are proprietary. Direct and qualifying Gumroad sales use the root [Direct Commercial License](LICENSE); marketplace-provided licenses such as Envato/CodeCanyon apply exclusively when identified by the marketplace Purchase Record. Redistribution as a standalone starter kit or public source repository is prohibited under the direct license. See the [licensing guide](docs/LICENSING.md), [third-party notice](THIRD_PARTY_LICENSES.md), and [complete dependency inventory](THIRD_PARTY_INVENTORY.md).

## Release package

Create the default direct-sale archive with `./scripts/package.ps1` on Windows or `./scripts/package.sh` on macOS/Linux. The command checks license terms, dependency inventory, required product files, and version alignment; excludes dependencies, internal product briefs, caches, temporary sessions, secrets, and build output; then writes `release/statdash-v1.1.0-direct-source.zip`.

For CodeCanyon, run `python scripts/package_release.py --channel codecanyon`. That archive replaces the direct agreement with the channel-specific purchase notice and omits the direct license-certificate template.

## Documentation

See [Configuration](docs/CONFIGURATION.md), [User Guide](docs/USER_GUIDE.md), [API Guide](docs/API.md), [Architecture](docs/ARCHITECTURE.md), [Customization](docs/CUSTOMIZATION.md), [Extending StatDash](docs/EXTENDING.md), [Deployment](docs/DEPLOYMENT.md), [Dependency Policy](docs/DEPENDENCIES.md), [Security](SECURITY.md), [Licensing](docs/LICENSING.md), [Troubleshooting](docs/TROUBLESHOOTING.md), and [FAQ](docs/FAQ.md).
