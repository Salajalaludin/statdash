# Configuration reference

Backend variables use the `STATDASH_` prefix. The complete tested list is in `backend/.env.example`.

- `MAX_UPLOAD_MB`, `MAX_ROWS`, and `MAX_COLUMNS` enforce resource limits.
- `PREVIEW_ROWS` controls preview size.
- `SESSION_MINUTES` controls access expiry.
- `CLEANUP_INTERVAL_SECONDS` controls expired-session cleanup frequency.
- `MAX_UNCOMPRESSED_MB` protects XLSX expansion.
- `DATETIME_CONFIDENCE` controls string datetime inference.
- `MAX_CORRELATION_COLUMNS` caps pairwise analysis cost.
- `CORS_ORIGINS` is a comma-separated origin allowlist.

Frontend `VITE_API_URL` is empty for same-origin deployments and points to the API origin for split hosting.

