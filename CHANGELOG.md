# Changelog

## Unreleased

- Added a read-only [live demo](https://salajalaludin.github.io/statdash/) on GitHub Pages, built with `npm run build:demo` and `scripts/build_demo.py`.

## 1.2.0 - 2027-01-01

- StatDash is now open source under AGPL-3.0, replacing the proprietary commercial license. Exported Python and R scripts may be used under any terms.
- Added a "Source code" link to the Key panel. Set `VITE_SOURCE_URL` to your own repository when you deploy a modified version.
- Added a contribution guide, issue and pull request templates, and README screenshots.
- Release packaging now builds one archive, `statdash-v<version>-source.zip`. The `--channel` option and the commercial sales documents were removed.
- Renamed `THIRD_PARTY_LICENSES.md` to `THIRD_PARTY_NOTICES.md` so GitHub detects the project license.
- Correlation and normality p-values below 0.001 now read `< 0.001` on screen and in PDF/DOCX reports instead of `0`. Report sentences read `p < 0.001` instead of `p = < 0.001`.
- Updated Vite to 8.4.6, Vitest to 4.1.12, and their dependencies to resolve security advisories in development tooling. Runtime dependencies are unchanged.

## 1.1.0 - 2026-11-21

Analysis:

- Added reproducible script export: Report builder downloads a commented Python (pandas/SciPy) or base-R script that reads the original file with the same parsing, types, exclusions, filters, and settings, and recomputes the analysis. Automated tests run both scripts and check that their numbers match the API.
- Added linear regression (OLS) with numeric, categorical, and boolean predictors. Results include coefficients with intervals, standardized β, VIF, R², adjusted R², the F test, residual diagnostics (Shapiro–Wilk and a residual-vs-fitted plot), and warnings for small samples, multicollinearity, and dropped rows. Shown on a new Regression screen and in PDF/DOCX reports.
- Added cross-tabulations of two categorical variables, using the chi-square test of independence or Fisher's exact test for sparse 2 × 2 tables. Results include Cramér's V, an odds ratio with interval for 2 × 2 tables, and cells shaded by adjusted residuals, with counts, row, and column percentage views. They share the multiple-testing family with group comparisons and appear on a new Cross-tabulation screen and in PDF/DOCX reports.
- Added group comparisons: Welch's t-test or Mann–Whitney U for two groups, and Welch's ANOVA or Kruskal–Wallis with Holm-adjusted pairwise tests for more. Results include effect sizes with intervals, group means with intervals, a variance check, and the stated reason for the chosen test. p-values are adjusted across all tests (Holm by default, or Benjamini–Hochberg). Shown on a new Group comparison screen and in PDF/DOCX reports.
- Added row filters (equals, one of, numeric and date ranges, missing) that restrict every statistic, chart, and report to one segment. When filters are active the profile is recomputed from the remaining rows, and the screen and reports state the filter and the remaining row count.
- Added confidence intervals at the configured level (1 − α): t intervals for means, distribution-free intervals for medians, and Wilson intervals for category shares. They appear on the Descriptive and Distributions screens and in PDF/DOCX reports.

Fixes:

- Setup scripts now select Python 3.12 explicitly, rebuild a virtual environment created with another Python, and the start scripts check that the backend imports before launching it.
- When the API cannot be reached, the app explains that the backend is not running instead of showing "Request failed (502)"; report downloads no longer show a JSON parse error in that case.

## 1.0.1 - 2026-11-21

Frontend:

- Redesigned the frontend as an analyst workspace: a sheet-title band with the dataset and session countdown, a persistent Key panel stating column types and analysis assumptions, one colour per semantic type across every screen, grid-referenced data tables, and excluded columns kept visible but struck through.
- Replaced the marketing-style entry screen with a direct file, parsing, and demo screen.
- Added a fixed correlation colour ramp with a legend, row and column focus in the correlation matrix, and previous/next stepping between distributions.
- Self-hosted the Barlow and Barlow Semi Condensed fonts; the theme now follows the system preference and remembers the user's choice.

Runtime, reports, and packaging:

- Hardened analysis, session storage, exports, and production containers.
- Wrapped long values in PDF tables so cells no longer overlap.
- Report footers read the product version from the API settings instead of a fixed string.
- Removed unused, undocumented duplicate fields from the API profile, response envelope, and report request; reports are generated from the session's canonical analysis. External callers must use the canonical analysis and profile fields.
- Reused one histogram renderer for PDF and DOCX reports.
- Consolidated the backend dependency locks into one constraints file.
- Added CI (backend tests, release validation, frontend tests, formatting, build, Compose config) and aligned the deployment configuration.
- Kept local agent, editor, and design tooling, and internal product/design records, out of release archives.

## 1.0.0 - 2026-07-13

- Replaced static analytical UI values with canonical API results.
- Added preview and schema-review workflow, parsing controls, and visible API errors.
- Hardened session paths, UUID validation, expiry enforcement, and scheduled cleanup.
- Added MIME/signature validation, encoding fallback, XLS support, and XLSX expansion limits.
- Expanded type inference, descriptive statistics, normality, correlation, and configured reports.
- Added backend/frontend regression tests, reproducible dependencies, non-root containers, three demo datasets, and buyer documentation.
- Added typed OpenAPI result contracts, type-aware charts with accessible tables, analysis configuration JSON, configurable report logos, DOCX chart parity, and validated release packaging.
- Added per-service Docker context exclusions and completed Docker Compose build and runtime smoke validation.
- Refactored the frontend monolith into readable flow, shell, page, API, and chart modules; added locked Prettier scripts and documented chart-library replacement boundaries.
- Replaced the initial Apache-2.0 project license with the StatDash proprietary commercial agreement, buyer tier guidance, and aligned third-party notices.
- Hardened the direct commercial agreement with explicit project boundaries, client transfer, checkout acceptance, contractor cleanup, payment reversal, indemnity, Indonesian governing law, and non-retroactivity terms.
- Separated direct/Gumroad rights from marketplace-provided licenses, removed the implicit Agency allowance, and added a required Purchase Record template.
- Locked the complete backend dependency graph and added a generated transitive third-party inventory.
- Refreshed the Python stack to current stable releases, including pandas 3, NumPy 2.5, SciPy 1.18, FastAPI 0.139, Uvicorn 0.51, and ReportLab 5, with migration regression coverage.
- Replaced local pickle session frames with atomic compressed JSON Table storage, added XML parser hardening, and documented the concrete StatDash deployment threat model.
