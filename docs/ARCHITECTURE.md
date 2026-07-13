# Architecture guide

The frontend owns interaction and visualization. The API owns ingestion, validation, statistics, sessions, and reports. Dashboard and report exports consume the same profile object, preventing values from silently diverging.

- `profiling.py` infers semantic types and creates deterministic summaries.
- `analysis.py` contains normality and correlation functions.
- `storage.py` manages temporary anonymous sessions.
- `reports.py` renders canonical results to PDF and DOCX.
- `main.py` validates transport concerns and exposes the API.

To add a module, create a pure function returning JSON-safe values, add typed request/response schemas, expose a thin session route, then render the same result contract in the frontend and report layer. Include sample size, exclusions, assumptions, parameters, warnings, and missing-data handling.

