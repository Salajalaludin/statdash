# API guide

Every JSON response includes `success`, `requestId`, and typed `data` or a structured `error`. Dataset profiles carry their data-quality warnings. Send `X-Request-ID` to correlate client logs.

Core endpoints:

- `POST /api/v1/uploads/preview` — validate, parse, preview, and create a temporary session.
- `GET/DELETE /api/v1/sessions/{uuid}` — inspect or delete a session.
- `PUT /api/v1/sessions/{uuid}/schema` — apply semantic overrides and exclusions.
- `POST /api/v1/sessions/{uuid}/analysis` — create the canonical analysis result.
- `POST /api/v1/sessions/{uuid}/reports/pdf|docx` — export the latest canonical analysis result.

Use `/docs` for the generated OpenAPI contract.
