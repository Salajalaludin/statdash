# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

The primary user is an analyst who has a CSV or Excel export and needs to know whether it can be trusted and what it says before writing anything about it. They upload one dataset, check how it was parsed, correct column types, read quality warnings, and work through descriptive statistics, distributions, normality, and correlation. Then they export a PDF or DOCX report for someone else.

The kit is sold to developers (direct, Gumroad, and CodeCanyon) who rebrand it and ship it inside their own products. Developers judge the kit by how well it serves that analyst, so the analyst's experience comes first.

## Product Purpose

StatDash turns one tabular file into a statistical analysis the analyst can defend. Parsing, typing, and quality are visible before any statistic is computed, and every chart, table, and export comes from one canonical backend result. Success means the analyst can see what was assumed, what was excluded, and how large each sample was, and that the exported report matches the screen.

## Positioning

"Responsible" analysis, made concrete: preview before analysis, user-overridable semantic types, sample size beside every result, reproducible sampling, explicit missing-data strategy, and one result source for the screen, PDF, and DOCX. StatDash does not produce AI-generated conclusions, and the v1.0 scope excludes regression, ANOVA, forecasting, and clustering.

## Operating Context

- Upload flow: choose a file → parsing options (delimiter, encoding, decimal/thousands separators, header row, Excel sheet, missing tokens) → import review → dashboard.
- Dashboard screens: Overview, Schema review, Analysis settings, Data quality, Descriptive, Distributions, Normality, Correlation, Report builder.
- Sessions are temporary (30 minutes by default) and deleted on "New analysis" or when import review is cancelled.
- Three synthetic demo datasets ship in `demo-data/`; the UI exposes the retail demo.

## Capabilities and Constraints

- Frontend: React 19 + TypeScript + Vite and lucide-react, with no chart library. Charts are hand-built HTML/CSS/SVG primitives in `frontend/src/components/charts.tsx` and on individual pages.
- No statistics are calculated in React; the frontend only renders the canonical backend result.
- Rebranding happens through tokens at the top of `frontend/src/styles.css` and the `Brand` component (see `docs/CUSTOMIZATION.md`). This must stay true.
- Light and dark themes are both required.
- Fonts must be self-hosted. No runtime CDN or Google Fonts requests.
- Accessible table fallbacks for charts must be kept.

## Brand Commitments

- Product name: StatDash. Positioned as a developer starter kit; the name and mark are expected to be replaced by buyers.
- Voice: plain, exact, and non-promotional. Results are described, not sold.

## Evidence on Hand

- Synthetic demo datasets: `demo-data/retail_sample.csv`, `demo-data/manufacturing_quality.csv`, `demo-data/survey_responses.csv`.
- No customers, testimonials, benchmarks, or usage figures exist. None may be invented.

## Product Principles

1. Show the assumption next to the result: n, method, alpha, and missing-data strategy are never hidden.
2. Inspection comes before analysis; the analyst confirms what the data is before seeing what it says.
3. One result, every surface: the screen, PDF, and DOCX never disagree.
4. Nothing persists that the analyst did not ask for; temporariness is visible.
5. The kit is a foundation buyers rebrand, so structure and tokens must be easy to replace.

## Accessibility & Inclusion

Charts keep accessible data-table fallbacks. Text meets WCAG AA contrast in both themes. All controls are keyboard-reachable with visible focus.
