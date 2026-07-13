# Architecture guide

The frontend owns interaction and visualization. `App.tsx` is a small flow coordinator, reusable shell and primitives live under `components/`, and each statistical screen lives under `pages/`. The API owns ingestion, validation, statistics, sessions, and reports. Dashboard and report exports consume the same profile object, preventing values from silently diverging.

- `profiling.py` infers semantic types and creates deterministic summaries.
- `analysis.py` contains normality and correlation functions.
- `storage.py` manages temporary anonymous sessions using atomic JSON metadata and compressed JSON Table dataset frames. It intentionally avoids executable pickle deserialization.
- `reports.py` renders canonical results to PDF and DOCX.
- `main.py` validates transport concerns and exposes the API.

To add a module, create a pure function returning JSON-safe values, add typed request/response schemas, expose a thin session route, then render the same result contract in the frontend and report layer. Include sample size, exclusions, assumptions, parameters, warnings, and missing-data handling.
