# User guide

1. Select a dataset and confirm delimiter, encoding, decimal/thousands separators, header row, missing tokens, and optional Excel sheet.
2. Inspect the preview. StatDash never modifies uploaded values.
3. Review semantic types and exclude identifiers or irrelevant columns.
4. Set selected/excluded columns, significance level, correlation method, missing-data strategy, reproducible sampling, and category limits. Download the configuration JSON when needed.
5. Inspect quality warnings and descriptive results.
6. Use numeric, categorical, and datetime distributions, normality, correlation, and scatter diagnostics with displayed sample sizes and accessible data tables. Numeric histograms can be downloaded as SVG.
6a. In Analysis settings, add row filters to analyse one segment (for example one region or an age range). Every statistic, chart, and report then uses only the matching rows; the band, Overview, Key panel, and reports state the filter and how many rows remain.
6b. Use Group comparison to test whether a numeric outcome differs across groups. StatDash picks Welch's test or a rank-based test (or uses the one you choose), and reports the test, p-value (adjusted when you run several), effect size with interval, group means with intervals, and pairwise comparisons.
6c. Use Cross-tabulation to test whether two categorical variables are associated. Switch between counts, row percentages, and column percentages; shaded cells show where counts are higher or lower than independence would predict.
6d. Use Regression to see which variables predict a numeric outcome while holding the others constant. Read the coefficient table with its intervals and the residual plot; warnings flag small samples, multicollinearity, and dropped rows.
7. Configure the report title, organization, optional PNG/JPEG logo, and sections, then export PDF or DOCX. Both formats include selected charts.
7a. In Report builder, download a Python or R script to rerun the same analysis outside StatDash. Keep it next to the original file and run `python statdash_analysis.py` or `Rscript statdash_analysis.R`.
8. Use New analysis to delete the current session immediately. Cancelling import review also deletes its temporary session. Otherwise access expires automatically.
