# API guide

Every JSON response includes `success`, `requestId`, and typed `data` or a structured `error`. Dataset profiles carry their data-quality warnings. Send `X-Request-ID` to correlate client logs.

Core endpoints:

- `POST /api/v1/uploads/preview` — validate, parse, preview, and create a temporary session.
- `GET/DELETE /api/v1/sessions/{uuid}` — inspect or delete a session.
- `PUT /api/v1/sessions/{uuid}/schema` — apply semantic overrides and exclusions.
- `POST /api/v1/sessions/{uuid}/analysis` — create the canonical analysis result.
- `POST /api/v1/sessions/{uuid}/reports/pdf|docx` — export the latest canonical analysis result.
- `GET /api/v1/sessions/{uuid}/script?language=python|r` — download a script that reproduces the latest analysis from the original file.

## Analysis result

`POST /api/v1/sessions/{uuid}/analysis` takes an `AnalysisConfig` and returns the canonical `AnalysisResult` that the dashboard, PDF, and DOCX all render. Besides the profile, normality, correlation, and distributions, it contains:

- `intervals` — per numeric column: `n`, `mean` with a t interval (`meanLower`/`meanUpper`), and `median` with a distribution-free order-statistic interval (`medianLower`/`medianUpper`, with its actual `medianCoverage`). `level` is `1 − significanceLevel`. Intervals use each column's valid values (available case), like the descriptive table.
- `categoricalDistributions[].values[].ciLower/ciUpper` — Wilson score interval for each category share, in percent, at the same level.

### Row filters

`AnalysisConfig.filters` holds up to 10 conditions `{column, operator, value?, values?}` combined with AND and applied before every statistic. Operators: `eq`, `neq`, `in`, `not_in` (compared like the category labels shown on screen; numbers compare numerically), `gt`, `gte`, `lt`, `lte`, `between` (numeric or datetime columns; `between` takes two `values`), and `is_missing`, `not_missing`. A missing value never matches a value condition.

When filters are active, the result's `profile` describes the filtered rows, and `filter` records `{conditions, rowsBefore, rowsAfter}`. `filterOptions` always describes the unfiltered columns: category values (up to 50), numeric min/max, and datetime range. An unusable filter returns 422 `invalid_filter`; a filter that leaves no rows returns 422 `empty_filter`.

### Group comparisons

`AnalysisConfig.comparisons` holds up to 10 `{outcome, group, method}` items: a numeric outcome compared across the levels of a categorical or boolean column (at most 20 groups; groups with fewer than two values are left out and listed in `droppedGroups`). `method` is `auto`, `parametric`, or `nonparametric`.

| Groups | Parametric | Nonparametric | Effect size |
|---|---|---|---|
| 2 | Welch's t-test, with the mean difference and its CI | Mann–Whitney U, with the Hodges–Lehmann shift | Hedges' g with CI / rank-biserial r |
| > 2 | Welch's ANOVA, with Welch degrees of freedom | Kruskal–Wallis | ω² / ε² |

With `auto`, the parametric test is used when every group has n ≥ 30 or Shapiro–Wilk does not reject normality at α; the result states the reason in `selectionReason`. Each result also reports per-group n, mean with CI, SD, median, quartiles, and Shapiro–Wilk p (not run above n = 5,000), plus a Brown–Forsythe variance check. With more than two groups it adds pairwise tests with Holm-adjusted p-values.

`AnalysisConfig.pAdjust` (`holm` by default, `bh`, or `none`) adjusts p-values across the whole family of tests. `pAdjusted` is set when the family holds more than one test, and `decision` uses the adjusted value. `multipleTesting` reports the method and family size. A comparison that cannot run returns `status: "error"` with a `message`; the rest of the analysis still runs.

### Cross-tabulations

`AnalysisConfig.crosstabs` holds up to 10 `{row, column}` pairs of categorical or boolean columns, with at most 20 levels each. Each result contains `counts`, `expected`, adjusted standardized `residuals`, and row/column totals, plus:

- the chi-square test of independence (Yates-corrected on 2 × 2 tables), or Fisher's exact test for a 2 × 2 table with any expected count below 5;
- Cramér's V with a magnitude label scaled to the table size;
- for 2 × 2 tables, the conditional-MLE odds ratio with a CI;
- a warning when more than 20% of expected counts are below 5.

Cross-tabulations share the `pAdjust` family with group comparisons.

### Linear regression

`AnalysisConfig.regressions` holds up to 5 `{outcome, predictors}` models: a numeric outcome and up to 10 predictors, each numeric, categorical, or boolean. Categorical and boolean predictors are treatment-coded against their most frequent level (ties broken alphabetically), and the result records that level in `references`. Rows with a missing outcome or predictor are left out (listwise); a warning states how many.

Models are fitted by ordinary least squares with NumPy and SciPy. Each term reports its estimate, SE, t, p, CI at the configured level, standardized β (numeric predictors), and VIF (models with two or more terms). The model reports R², adjusted R², the F test, the residual SE, Shapiro–Wilk on the residuals, and up to 500 residual-vs-fitted points. Perfectly collinear predictors or too few rows return `status: "error"`. Coefficient p-values are not part of the `pAdjust` family.

### Reproducible scripts

`GET /api/v1/sessions/{uuid}/script?language=python` (or `r`) returns a commented, self-contained script. It reads the original file with the stored parsing options (resolved delimiter and encoding, decimal and thousands separators, header row, sheet, missing tokens), applies the final column types, exclusions, and filters, and recomputes the descriptive intervals, normality, correlation, group comparisons, cross-tabulations with the shared p-value adjustment, and regressions with the same methods and settings. Only analyses that ran are included. The Python script uses pandas, NumPy, and SciPy; run it with `--json results.json` to save the numbers. The R script uses base R (Excel files need `readxl`); run it with `--results results.tsv`. Shapiro–Wilk samples above the normality limit use R's own RNG, so those p-values can differ in R. Demo sessions have no source file and return 422 `no_source_file`.

The test suite runs both generated scripts on a fixture and checks that their numbers match the API. The R test runs only where `Rscript` is installed.

Use `/docs` for the generated OpenAPI contract.
