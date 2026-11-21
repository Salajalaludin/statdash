# API guide

Every JSON response includes `success`, `requestId`, and typed `data` or a structured `error`. Dataset profiles carry their data-quality warnings. Send `X-Request-ID` to correlate client logs.

Core endpoints:

- `POST /api/v1/uploads/preview` — validate, parse, preview, and create a temporary session.
- `GET/DELETE /api/v1/sessions/{uuid}` — inspect or delete a session.
- `PUT /api/v1/sessions/{uuid}/schema` — apply semantic overrides and exclusions.
- `POST /api/v1/sessions/{uuid}/analysis` — create the canonical analysis result.
- `POST /api/v1/sessions/{uuid}/reports/pdf|docx` — export the latest canonical analysis result.

## Analysis result

`POST /api/v1/sessions/{uuid}/analysis` takes an `AnalysisConfig` and returns the canonical `AnalysisResult` that the dashboard, PDF, and DOCX all render. Besides the profile, normality, correlation, and distributions, it contains:

- `intervals` — per numeric column: `n`, `mean` with a t interval (`meanLower`/`meanUpper`), and `median` with a distribution-free order-statistic interval (`medianLower`/`medianUpper`, with its actual `medianCoverage`). `level` is `1 − significanceLevel`. Intervals use each column's valid values (available case), like the descriptive table.
- `categoricalDistributions[].values[].ciLower/ciUpper` — Wilson score interval for each category share, in percent, at the same level.

Use `/docs` for the generated OpenAPI contract.
