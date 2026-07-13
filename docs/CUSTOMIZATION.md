# Customization and rebranding

Brand colors and visual tokens are defined at the start of `frontend/src/styles.css`. Product name and mark are isolated in the `Brand` component. Report branding is supplied in each report request and rendered by both exporters.

Keep semantic types and result contracts stable when replacing visual components. Do not calculate statistics in React; extend the canonical backend analysis result and consume it in every presentation layer.

## Frontend module map

- `frontend/src/App.tsx` only coordinates the welcome, import-review, and dashboard states.
- `frontend/src/components/` contains the application shell and reusable UI/chart primitives.
- `frontend/src/pages/` contains one module for each analysis screen.
- `frontend/src/lib/api.ts` owns API request handling and default analysis configuration.
- `frontend/src/types.ts` is the shared frontend result contract.

Run `npm run format` after modifying frontend code and `npm run format:check` in CI or before packaging.

## Replacing the chart layer

StatDash intentionally ships without a chart-library runtime. `frontend/src/components/charts.tsx` contains lightweight histogram and bar primitives built with semantic HTML/CSS; it also creates the downloadable histogram SVG. The Q–Q plot, heatmap, and scatterplot remain page-specific because they closely follow their statistical result contracts.

To adopt Recharts, ECharts, Vega-Lite, or another chart library:

1. Keep the existing `DistributionResult`, `ScatterResult`, and correlation contracts in `frontend/src/types.ts`.
2. Replace the visual implementation while preserving component props and accessible table fallbacks.
3. Keep calculations in `backend/app/analysis.py`; chart components should only map canonical results to pixels.
4. Preserve deterministic sampling and the displayed `n`, p-value, missing-data strategy, and warning text.
5. Replace `downloadHistogram` separately if the selected library provides its own export pipeline.

This boundary allows buyers to swap the presentation library without rewriting ingestion or statistical analysis.
