# Deployment guide

The supported reference deployment is Docker Compose. The frontend Nginx container proxies `/api` to the FastAPI container. For split hosting, set build-time `VITE_API_URL`, the API `STATDASH_CORS_ORIGINS` allowlist, and runtime `STATDASH_CONNECT_SRC` to include the API origin.

If you changed StatDash and other people will use your deployment, also set build-time `VITE_SOURCE_URL` to the address of your source code. See the [licensing guide](LICENSING.md#running-a-modified-version-for-other-people).

After `docker compose up --build -d` reports both services running, execute `backend/.venv/Scripts/python.exe scripts/smoke_docker.py` on Windows or `backend/.venv/bin/python scripts/smoke_docker.py` on macOS/Linux. The smoke test verifies the frontend, proxied API, upload, configured analysis, PDF/DOCX generation, and session deletion.

Use TLS, run behind a reverse proxy with request/body limits, keep the backend non-root, and do not persist the temporary session directory to public storage. Ephemeral hosting can delete sessions sooner than their expiry; this limitation must be disclosed.

## Static demo

The [live demo](https://statdash.teerap.me/) is a separate build with no API and no uploads. It opens on precomputed results for the synthetic retail dataset and locks the controls that need the API. `.github/workflows/demo.yml` publishes it to GitHub Pages on every push to `main`.

To build it locally, run these commands from the repository root after the normal setup:

```bash
npm run build:demo --prefix frontend
backend/.venv/bin/python scripts/build_demo.py frontend/dist-demo   # Windows: backend/.venv/Scripts/python.exe
cd frontend && npx vite preview --outDir dist-demo
```

`scripts/build_demo.py` runs the real API in process to create the results, reports, and scripts. It also writes `licenses.txt` with the license texts of the bundled packages and fonts. To publish the demo from a fork, set the Pages source to "GitHub Actions", change the repository name in the workflow condition, and update the demo address in the README. The custom domain is a repository Pages setting, not a file in this repository.
