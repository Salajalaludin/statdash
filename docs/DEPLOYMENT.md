# Deployment guide

The supported reference deployment is Docker Compose. The frontend Nginx container proxies `/api` to the FastAPI container. For split hosting, set build-time `VITE_API_URL`, the API `STATDASH_CORS_ORIGINS` allowlist, and runtime `STATDASH_CONNECT_SRC` to include the API origin.

If you changed StatDash and other people will use your deployment, also set build-time `VITE_SOURCE_URL` to the address of your source code. See the [licensing guide](LICENSING.md#running-a-modified-version-for-other-people).

After `docker compose up --build -d` reports both services running, execute `backend/.venv/Scripts/python.exe scripts/smoke_docker.py` on Windows or `backend/.venv/bin/python scripts/smoke_docker.py` on macOS/Linux. The smoke test verifies the frontend, proxied API, upload, configured analysis, PDF/DOCX generation, and session deletion.

Use TLS, run behind a reverse proxy with request/body limits, keep the backend non-root, and do not persist the temporary session directory to public storage. Ephemeral hosting can delete sessions sooner than their expiry; this limitation must be disclosed.
