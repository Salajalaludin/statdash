# StatDash

[![CI](https://github.com/Salajalaludin/statdash/actions/workflows/ci.yml/badge.svg)](https://github.com/Salajalaludin/statdash/actions/workflows/ci.yml)
[![License: AGPL-3.0](https://img.shields.io/badge/license-AGPL--3.0-blue)](LICENSE)

StatDash turns a CSV or Excel file into a statistical analysis you can check. You confirm how the file was parsed and what type each column is before anything is computed. Every result shows its sample size and method, and you can export a PDF or DOCX report, or a Python or R script that recomputes the numbers.

It is a self-hosted React and FastAPI app that you can run as it is or extend.

**[Open the live demo](https://salajalaludin.github.io/statdash/)**. It is read-only and uses synthetic data, so there is nothing to install or upload.

![Overview screen with the synthetic retail demo dataset](docs/images/overview.png)

| Group comparison | Regression, dark theme |
|---|---|
| ![Group comparison with confidence intervals, effect size, and the reason the test was chosen](docs/images/comparison.png) | ![Linear regression with coefficients and fit statistics in the dark theme](docs/images/regression-dark.png) |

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

## Features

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
- `docs/` - guides and architecture notes
- `demo-data/` - three synthetic datasets

## Contributing

Bug reports and pull requests are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) first. Report security problems privately, as described in [SECURITY.md](SECURITY.md).

## Release archive

Build a source archive with `./scripts/package.ps1` on Windows or `./scripts/package.sh` on macOS/Linux. The command checks the license, dependency inventory, required files, and version alignment, leaves out dependencies, caches, sessions, secrets, and build output, then writes `release/statdash-v1.2.0-source.zip`.

## Documentation

See [Configuration](docs/CONFIGURATION.md), [User Guide](docs/USER_GUIDE.md), [API Guide](docs/API.md), [Architecture](docs/ARCHITECTURE.md), [Customization](docs/CUSTOMIZATION.md), [Extending StatDash](docs/EXTENDING.md), [Deployment](docs/DEPLOYMENT.md), [Dependency Policy](docs/DEPENDENCIES.md), [Security](SECURITY.md), [Licensing](docs/LICENSING.md), [Troubleshooting](docs/TROUBLESHOOTING.md), and [FAQ](docs/FAQ.md).

## License

Copyright (c) 2026 Sala Jalaludin and contributors. StatDash is licensed under the [GNU Affero General Public License v3.0](LICENSE).

You can use it commercially. If you distribute it, or let others use a modified version over a network, you must offer them the complete source under the same license. Your data, reports, and exported scripts stay yours. The [licensing guide](docs/LICENSING.md) explains the details, and the [third-party notice](THIRD_PARTY_NOTICES.md) covers dependencies.
