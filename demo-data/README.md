# Synthetic demo datasets

All files in this folder are original synthetic data created for StatDash. They contain no personal or confidential records and are covered by the project's [AGPL-3.0 license](../LICENSE).

## Retail sample

Demonstrates identifiers, dates, categories, numeric values, missing revenue/discount values, and a high revenue outlier. Expected warnings: missing values, identifier exclusion, and potential IQR outliers.

## Manufacturing quality

Demonstrates correlated process measurements, pass/fail state, two missing cells, and an extreme process excursion in batch B-008. Expected warnings: identifier exclusion, missing values, and IQR outliers in temperature, pressure, cycle time, and defect rate.

## Survey responses

Demonstrates an identifier, datetime, age, discrete ordinal satisfaction, boolean recommendation, department categories, free text, and missing responses. Expected warnings: identifier exclusion and missing values.

Expected numeric results should be regenerated with the locked dependency versions before every release and compared in automated fixtures.

