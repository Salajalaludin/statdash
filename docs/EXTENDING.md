# Adding modules, charts, and report sections

Add a pure statistical function under `backend/app`, including valid/excluded sample sizes, assumptions, parameters, warnings, and missing-data handling. Compose it into `build_analysis`, then add TypeScript types and a UI consumer. Reports must use the same canonical result rather than recalculate values.

Charts should accept result payloads, expose an accessible label or data table, handle empty/error states, and avoid rendering for unsuitable semantic types. New report sections must be selectable through `ReportConfig` and implemented in both PDF and DOCX renderers.

