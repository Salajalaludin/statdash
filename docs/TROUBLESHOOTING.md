# Troubleshooting

- API unavailable: check `/api/v1/health` and confirm the frontend API URL.
- Backend crashes with `No module named 'numpy._core._multiarray_umath'`: `backend/.venv` was created or reused with a Python other than 3.12. Run `scripts/setup.ps1` or `scripts/setup.sh` again; they select Python 3.12 and rebuild a venv that uses another version. `scripts/start-dev.*` now checks that the backend imports before starting it.
- Upload rejected: verify extension, MIME, signature, size, row/column limits, encoding, and workbook protection.
- Session expired: upload again; expired data is intentionally deleted.
- No normality result: the column must be numeric, nonconstant, included, and contain at least three valid values.
- No correlation matrix: at least two eligible numeric variables are required.
- Docker build includes host artifacts: confirm `.dockerignore` exists and use a clean package.

