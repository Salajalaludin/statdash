# Changelog

## Unreleased

- Redesigned the frontend as an analyst workspace: a sheet-title band with the dataset and session countdown, a persistent Key panel stating column types and analysis assumptions, one colour per semantic type across every screen, grid-referenced data tables, and excluded columns kept visible but struck through.
- Replaced the marketing-style entry screen with a direct file, parsing, and demo screen.
- Added a fixed correlation colour ramp with a legend, row and column focus in the correlation matrix, and previous/next stepping between distributions.
- Self-hosted the Barlow and Barlow Semi Condensed fonts; the theme now follows the system preference and remembers the user's choice.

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
