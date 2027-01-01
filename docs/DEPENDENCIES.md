# Dependency policy

StatDash pins exact direct and transitive dependency versions so anyone can reproduce the tested release. “Latest” is not treated as a substitute for compatibility testing: upgrades are accepted only after API regression tests, statistical regression tests, report generation, frontend build, clean Docker build, and end-to-end smoke validation pass.

## Backend refresh baseline

The backend baseline was refreshed and verified on 13 July 2026 against current stable PyPI releases:

| Runtime package | Pinned version |
|---|---:|
| FastAPI | 0.139.0 |
| Uvicorn | 0.51.0 |
| python-multipart | 0.0.32 |
| pandas | 3.0.3 |
| NumPy | 2.5.1 |
| SciPy | 1.18.0 |
| ReportLab | 5.0.0 |
| Pillow | 12.3.0 |
| pydantic-settings | 2.14.2 |

openpyxl 3.1.5, defusedxml 0.7.1, HTTPX2 2.5.0, python-docx 1.2.0, and xlrd 2.0.2 are also pinned to their current stable releases at that review date. pytest 9.1.1 and HTTPX2 are declared in `requirements-dev.txt`. Production and development installs use `requirements-lock.txt` as constraints, so production installs only `requirements.txt` while both environments share one reviewed set of pins.

## pandas 3 migration

pandas 3 enables its dedicated string dtype and Copy-on-Write semantics by default and removes APIs deprecated in earlier releases. StatDash does not depend on object dtype checks, chained assignment, or mutation through derived views. Regression coverage explicitly exercises pandas 3 string inference, numeric profiling, correlation, normality, CSV/XLSX ingestion, JSON session round-trips, and report generation.

## Updating dependencies

1. Review upstream release and migration notes, including yanked releases.
2. Update direct pins in `backend/requirements.txt` or `frontend/package.json`.
3. Resolve and review the complete lockfile on each supported platform.
4. Regenerate `THIRD_PARTY_INVENTORY.md` with `python scripts/generate_third_party_inventory.py`.
5. Review new or changed licenses; confirm they are compatible with AGPL-3.0, and never infer compatibility solely from a package name.
6. Run backend and frontend tests, build both Docker images, and run `scripts/smoke_docker.py`.
7. Rebuild the release archive and inspect it.

Do not silently float major versions in a release. Publish dependency refreshes as reviewed updates with a changelog entry.
