# Troubleshooting

- API unavailable: check `/api/v1/health` and confirm the frontend API URL.
- Upload rejected: verify extension, MIME, signature, size, row/column limits, encoding, and workbook protection.
- Session expired: upload again; expired data is intentionally deleted.
- No normality result: the column must be numeric, nonconstant, included, and contain at least three valid values.
- No correlation matrix: at least two eligible numeric variables are required.
- Docker build includes host artifacts: confirm `.dockerignore` exists and use a clean package.

