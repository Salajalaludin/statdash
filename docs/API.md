# API guide

Every JSON response includes `success`, `requestId`, typed `data`, and `warnings` or a structured `error`. Send `X-Request-ID` to correlate client logs.

Core endpoints:

- `POST /api/v1/uploads/preview` — validate, parse, preview, and create a temporary session.
- `POST /api/v1/sessions` — equivalent direct session creation path.
- `GET/DELETE /api/v1/sessions/{uuid}` — inspect or delete a session.
- `PUT /api/v1/sessions/{uuid}/schema` — apply semantic overrides and exclusions.
- `POST /api/v1/sessions/{uuid}/analysis` — create the canonical analysis result.
- `POST /api/v1/sessions/{uuid}/normality` and `/correlation` — focused modules.
- `POST /api/v1/sessions/{uuid}/reports/pdf|docx` — configured report exports.

Use `/docs` for the generated OpenAPI contract.

