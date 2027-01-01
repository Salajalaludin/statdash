#!/usr/bin/env Rscript
# Reproduce a StatDash analysis from the original data file, using base R only.
#
# Generated __GENERATED__ by StatDash __VERSION__ for "__DATA_FILE__".
#
# The parsing options, column types, exclusions, filters, and settings below are the ones
# used in StatDash. Known differences from the StatDash (Python) results:
#   * Shapiro-Wilk samples above the normality sample limit are drawn with R's RNG, so
#     those p-values differ when a column is larger than the limit.
#   * Excel files need the readxl package.
#
# You may use, change, and share this exported script under any terms.
#
# Usage:
#   Rscript statdash_analysis.R [path/to/data] [--results results.tsv]

args <- commandArgs(trailingOnly = TRUE)
results_path <- NULL
if ("--results" %in% args) {
  at <- match("--results", args)
  results_path <- args[at + 1]
  args <- args[-c(at, at + 1)]
}

CONFIG <- __CONFIG_R__

data_path <- if (length(args) >= 1) args[1] else CONFIG$source
settings <- CONFIG$settings
alpha <- settings$significanceLevel
level <- 1 - alpha
results <- character()
record <- function(section, name, key, value) {
  results <<- c(results, paste(section, name, key, format(value, digits = 15), sep = "\t"))
}

# ---------------------------------------------------------------- data
pandas_na <- c("", "#N/A", "#N/A N/A", "#NA", "-1.#IND", "-1.#QNAN", "-NaN", "-nan", "1.#IND",
               "1.#QNAN", "<NA>", "N/A", "NA", "NULL", "NaN", "None", "n/a", "nan", "null")
p <- CONFIG$parsing
na_strings <- unique(c(pandas_na, unlist(p$missing_tokens)))
r_encoding <- switch(tolower(p$encoding), "utf-8-sig" = "UTF-8-BOM", "utf-8" = "UTF-8",
                     "cp1252" = "CP1252", "latin-1" = "latin1", p$encoding)

unique_columns <- function(columns) {
  columns <- trimws(columns)
  columns[columns == ""] <- "Unnamed"
  seen <- list()
  for (i in seq_along(columns)) {
    name <- columns[i]
    count <- if (is.null(seen[[name]])) 0 else seen[[name]]
    if (count > 0) columns[i] <- paste0(name, "_", count + 1)
    seen[[name]] <- count + 1
  }
  columns
}

if (grepl("\\.csv$", tolower(data_path))) {
  frame <- read.csv(data_path, sep = p$delimiter, dec = p$decimal, fileEncoding = r_encoding,
                    skip = p$header_row, header = TRUE, na.strings = na_strings,
                    check.names = FALSE, stringsAsFactors = FALSE, colClasses = "character")
} else {
  if (!requireNamespace("readxl", quietly = TRUE)) stop("Excel files need the readxl package.")
  sheet <- if (is.null(p$sheet)) 1 else p$sheet
  frame <- as.data.frame(readxl::read_excel(data_path, sheet = sheet, skip = p$header_row,
                                            na = na_strings, col_types = "text"))
}
names(frame) <- unique_columns(names(frame))
rows_read <- nrow(frame)

types <- CONFIG$types
as_number <- function(x) {
  if (!is.null(p$thousands) && nzchar(p$thousands)) x <- gsub(p$thousands, "", x, fixed = TRUE)
  suppressWarnings(as.numeric(x))
}
is_numeric_type <- function(name) startsWith(types[[name]], "Numeric")
for (name in names(frame)) {
  if (!is.null(types[[name]]) && is_numeric_type(name)) frame[[name]] <- as_number(frame[[name]])
}
# Booleans read as text; label them like pandas does ("True"/"False").
for (name in names(frame)) {
  if (identical(types[[name]], "Boolean")) {
    lower <- tolower(frame[[name]])
    frame[[name]] <- ifelse(lower %in% c("true", "1", "yes"), "True",
                            ifelse(lower %in% c("false", "0", "no"), "False", frame[[name]]))
  }
}

# ---------------------------------------------------------------- filters
# Conditions combine with AND; a missing value never matches a value condition.
mask <- rep(TRUE, nrow(frame))
for (spec in settings$filters) {
  x <- frame[[spec$column]]
  present <- !is.na(x)
  type <- types[[spec$column]]
  as_date <- function(v) as.POSIXct(v, tz = "UTC", tryFormats = c("%Y-%m-%d %H:%M:%OS", "%Y-%m-%d %H:%M", "%Y-%m-%d"))
  ordered <- if (startsWith(type, "Numeric")) x else if (type == "Datetime") as_date(x) else x
  convert <- if (startsWith(type, "Numeric")) as.numeric else if (type == "Datetime") as_date else as.character
  keep <- switch(spec$operator,
    is_missing = !present,
    not_missing = present,
    between = present & ordered >= convert(spec$values[[1]]) & ordered <= convert(spec$values[[2]]),
    gt = present & ordered > convert(spec$value),
    gte = present & ordered >= convert(spec$value),
    lt = present & ordered < convert(spec$value),
    lte = present & ordered <= convert(spec$value),
    eq = present & as.character(x) == as.character(convert(spec$value)),
    neq = present & as.character(x) != as.character(convert(spec$value)),
    `in` = present & as.character(x) %in% as.character(unlist(spec$values)),
    not_in = present & !(as.character(x) %in% as.character(unlist(spec$values)))
  )
  keep[is.na(keep)] <- FALSE
  mask <- mask & keep
}
frame <- frame[mask, , drop = FALSE]
record("rows", "data", "read", rows_read)
record("rows", "data", "analysed", nrow(frame))

included <- function(name) {
  !(name %in% unlist(settings$excludedColumns)) &&
    (length(settings$selectedColumns) == 0 || name %in% unlist(settings$selectedColumns))
}
analysis_frame <- frame
if (settings$missingStrategy == "listwise") {
  keep_cols <- Filter(function(n) included(n) && !(types[[n]] %in% c("Identifier", "Free text", "Unsupported or mixed")), names(types))
  if (length(keep_cols)) analysis_frame <- frame[complete.cases(frame[keep_cols]), , drop = FALSE]
}

# ---------------------------------------------------------------- descriptive intervals
cat("Confidence intervals (", level * 100, "%)\n", sep = "")
for (name in names(types)) {
  if (!is_numeric_type(name) || !included(name) || !(name %in% names(frame))) next
  x <- frame[[name]][!is.na(frame[[name]])]
  if (!length(x)) next
  ci <- if (length(x) >= 2 && sd(x) > 0) t.test(x, conf.level = level)$conf.int else c(NA, NA)
  record("interval", name, "mean", mean(x)); record("interval", name, "meanLower", ci[1]); record("interval", name, "meanUpper", ci[2])
  cat(sprintf("  %s: n = %d, mean = %.4g [%.4g, %.4g]\n", name, length(x), mean(x), ci[1], ci[2]))
}

# ---------------------------------------------------------------- normality
eligible <- Filter(function(n) n %in% names(analysis_frame) && included(n) && is_numeric_type(n) &&
                     length(unique(na.omit(analysis_frame[[n]]))) > 1,
                   if (length(settings$selectedColumns)) unlist(settings$selectedColumns) else names(analysis_frame))
set.seed(settings$randomSeed)
for (name in eligible) {
  x <- na.omit(analysis_frame[[name]])
  if (length(x) < 3 || length(unique(x)) < 3) next
  if (length(x) > settings$normalitySampleLimit) x <- sample(x, settings$normalitySampleLimit)
  test <- shapiro.test(x)
  record("normality", name, "W", test$statistic); record("normality", name, "p", test$p.value)
  cat(sprintf("Shapiro-Wilk %s: W = %.4f, p = %.4g\n", name, test$statistic, test$p.value))
}

# ---------------------------------------------------------------- correlation
labels <- head(eligible, 30)
corr_frame <- analysis_frame[labels]
if (settings$missingStrategy == "listwise") corr_frame <- corr_frame[complete.cases(corr_frame), , drop = FALSE]
for (pair in if (length(labels) >= 2) combn(labels, 2, simplify = FALSE) else list()) {
  ok <- complete.cases(corr_frame[pair])
  if (sum(ok) < 3) next
  test <- suppressWarnings(cor.test(corr_frame[[pair[1]]][ok], corr_frame[[pair[2]]][ok], method = settings$correlationMethod))
  record("correlation", paste(pair, collapse = " / "), "r", test$estimate)
  cat(sprintf("Correlation %s ~ %s: %.4f (p = %.4g, n = %d)\n", pair[1], pair[2], test$estimate, test$p.value, sum(ok)))
}

# ---------------------------------------------------------------- comparisons and cross-tabulations
family_p <- c(); family_names <- c()
for (spec in settings$comparisons) {
  d <- data.frame(y = analysis_frame[[spec$outcome]], g = as.character(analysis_frame[[spec$group]]))
  d <- d[complete.cases(d), ]
  counts <- table(d$g)
  d <- d[d$g %in% names(counts)[counts >= 2], ]
  groups <- split(d$y, factor(d$g, levels = sort(unique(d$g))))
  parametric <- if (spec$method == "auto") {
    all(vapply(groups, function(v) length(v) >= 30 ||
                 (length(v) >= 3 && length(v) <= 5000 && diff(range(v)) > 0 && shapiro.test(v)$p.value >= alpha), logical(1)))
  } else spec$method == "parametric"
  if (length(groups) == 2) {
    test <- if (parametric) t.test(groups[[1]], groups[[2]], var.equal = FALSE)
            else suppressWarnings(wilcox.test(groups[[1]], groups[[2]], correct = TRUE))
  } else {
    test <- if (parametric) oneway.test(y ~ g, data = d, var.equal = FALSE) else kruskal.test(y ~ g, data = d)
  }
  name <- paste(spec$outcome, "by", spec$group)
  record("comparison", name, "statistic", unname(test$statistic)); record("comparison", name, "p", test$p.value)
  family_p <- c(family_p, test$p.value); family_names <- c(family_names, name)
  cat(sprintf("%s: %s, statistic = %.4f, p = %.4g\n", name, test$method, test$statistic, test$p.value))
}
for (spec in settings$crosstabs) {
  d <- analysis_frame[complete.cases(analysis_frame[c(spec$row, spec$column)]), ]
  tab <- table(as.character(d[[spec$row]]), as.character(d[[spec$column]]))
  expected <- suppressWarnings(chisq.test(tab)$expected)
  test <- if (all(dim(tab) == 2) && any(expected < 5)) fisher.test(tab) else suppressWarnings(chisq.test(tab, correct = TRUE))
  name <- paste(spec$row, "x", spec$column)
  if (!is.null(test$statistic)) record("crosstab", name, "statistic", unname(test$statistic))
  record("crosstab", name, "p", test$p.value)
  family_p <- c(family_p, test$p.value); family_names <- c(family_names, name)
  cat(sprintf("%s: %s, p = %.4g\n", name, test$method, test$p.value))
}
if (length(family_p) > 1 && settings$pAdjust != "none") {
  adjusted <- p.adjust(family_p, method = if (settings$pAdjust == "holm") "holm" else "BH")
  for (i in seq_along(adjusted)) record("adjusted", family_names[i], "p", adjusted[i])
}

# ---------------------------------------------------------------- regression
for (spec in settings$regressions) {
  vars <- c(spec$outcome, unlist(spec$predictors))
  d <- analysis_frame[complete.cases(analysis_frame[vars]), vars, drop = FALSE]
  for (name in unlist(spec$predictors)) {
    if (!is_numeric_type(name)) {
      counts <- table(as.character(d[[name]]))
      reference <- sort(names(counts)[counts == max(counts)])[1]  # most frequent level
      d[[name]] <- relevel(factor(as.character(d[[name]]), levels = sort(names(counts))), ref = reference)
    }
  }
  model <- lm(reformulate(sprintf("`%s`", unlist(spec$predictors)), response = sprintf("`%s`", spec$outcome)), data = d)
  coefs <- summary(model)$coefficients
  for (term in rownames(coefs)) {
    record("regression", paste(spec$outcome, term), "estimate", coefs[term, 1])
    record("regression", paste(spec$outcome, term), "se", coefs[term, 2])
  }
  record("regression", spec$outcome, "r2", summary(model)$r.squared)
  cat(sprintf("Regression of %s: R2 = %.4f, n = %d\n", spec$outcome, summary(model)$r.squared, nrow(d)))
  print(cbind(coefs, confint(model, level = level)))
}

if (!is.null(results_path)) writeLines(results, results_path)
