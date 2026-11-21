# Customization and rebranding

Brand colors and visual tokens are defined at the start of `frontend/src/styles.css`, with light values on `:root` and dark values under both `prefers-color-scheme: dark` and `[data-theme="dark"]`. Change a token in all three places so the system preference and the theme toggle agree. Product name and mark are isolated in the `Brand` component. Report branding is supplied in each report request and rendered by both exporters.

Key tokens:

- `--band` is the product colour used for the sheet-title band at the top of every screen; `--accent` is the primary-action and selection colour.
- `--t-numeric`, `--t-categorical`, `--t-datetime`, `--t-text`, `--t-mixed`, and `--t-excluded` mark semantic column types everywhere they appear (tables, schema review, the Key panel, and charts). Keep them distinct from each other and from `--warn` and `--crit`.
- `--pos-1` … `--pos-5` and `--neg-1` … `--neg-5` are the fixed correlation ramp, one step per 0.2 of |coefficient|.

Fonts are self-hosted from the `@fontsource/barlow` and `@fontsource/barlow-semi-condensed` packages and imported in `frontend/src/main.tsx`; no font is fetched from a remote service at runtime. To change typefaces, replace those imports and the `--font-ui` and `--font-label` tokens.

The theme choice is stored per browser under the `statdash-theme` localStorage key and falls back to the operating-system preference.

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
