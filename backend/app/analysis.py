from datetime import UTC, datetime
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

from .config import settings
from .schemas import AnalysisConfig


def _eligible_numeric(frame: pd.DataFrame, type_map: dict[str, str], selected: list[str], excluded: list[str]) -> list[str]:
    candidates = selected or list(frame.columns)
    return [
        name for name in candidates
        if name in frame.columns and name not in excluded
        and type_map.get(name, "").startswith("Numeric")
        and pd.to_numeric(frame[name], errors="coerce").nunique(dropna=True) > 1
    ]


def _numeric_values(frame: pd.DataFrame, name: str) -> pd.Series:
    return pd.to_numeric(frame[name], errors="coerce").replace([np.inf, -np.inf], np.nan).dropna().astype(float)


def mean_interval(values: pd.Series, level: float) -> tuple[float | None, float | None]:
    """Two-sided t interval for the mean."""
    n = len(values)
    if n < 2:
        return None, None
    standard_error = float(values.std(ddof=1)) / np.sqrt(n)
    if standard_error == 0:
        mean = float(values.mean())
        return mean, mean
    low, high = stats.t.interval(level, n - 1, loc=float(values.mean()), scale=standard_error)
    return float(low), float(high)


def median_interval(values: pd.Series, level: float) -> tuple[float | None, float | None, float | None]:
    """Distribution-free interval from order statistics; returns (low, high, actual coverage)."""
    n = len(values)
    tail = (1 - level) / 2
    # Largest r with P(B <= r) <= tail for B ~ Binomial(n, 0.5); the interval is [X(r+1), X(n-r)].
    r = int(stats.binom.ppf(tail, n, 0.5)) if n else -1
    while r >= 0 and stats.binom.cdf(r, n, 0.5) > tail:
        r -= 1
    if r < 0:
        return None, None, None
    ordered = np.sort(values.to_numpy())
    coverage = 1 - 2 * float(stats.binom.cdf(r, n, 0.5))
    return float(ordered[r]), float(ordered[n - r - 1]), coverage


def proportion_interval(count: int, n: int, level: float) -> tuple[float | None, float | None]:
    """Wilson score interval for a proportion, as percentages."""
    if n == 0:
        return None, None
    interval = stats.binomtest(count, n).proportion_ci(confidence_level=level, method="wilson")
    return float(interval.low) * 100, float(interval.high) * 100


def descriptive_intervals(
    frame: pd.DataFrame, type_map: dict[str, str], selected: list[str], excluded: list[str], alpha: float,
) -> list[dict[str, Any]]:
    """Mean and median intervals per numeric column, available-case like the descriptive table."""
    level = 1 - alpha
    results = []
    for name, semantic_type in type_map.items():
        if not semantic_type.startswith("Numeric") or name in excluded or (selected and name not in selected) or name not in frame.columns:
            continue
        values = _numeric_values(frame, name)
        if values.empty:
            continue
        mean_low, mean_high = mean_interval(values, level)
        median_low, median_high, coverage = median_interval(values, level)
        results.append({
            "column": name, "n": len(values), "level": level,
            "mean": float(values.mean()), "meanLower": mean_low, "meanUpper": mean_high,
            "median": float(values.median()), "medianLower": median_low, "medianUpper": median_high,
            "medianCoverage": coverage,
        })
    return results


def normality(
    frame: pd.DataFrame, columns: list[str], alpha: float, max_sample: int, seed: int,
    type_map: dict[str, str] | None = None, excluded: list[str] | None = None,
) -> list[dict[str, Any]]:
    type_map = type_map or {name: "Numeric continuous" for name in frame.select_dtypes(include=np.number).columns}
    candidates = _eligible_numeric(frame, type_map, columns, excluded or [])
    results: list[dict[str, Any]] = []
    for name in candidates:
        values = pd.to_numeric(frame[name], errors="coerce").replace([np.inf, -np.inf], np.nan).dropna().astype(float)
        if len(values) < 3 or values.nunique() < 3:
            results.append({"column": name, "eligible": False, "valid_n": len(values), "excluded_n": len(frame) - len(values), "warning": "At least 3 non-constant observations are required."})
            continue
        sampled = len(values) > max_sample
        sample = values.sample(max_sample, random_state=seed) if sampled else values
        statistic, p_value = stats.shapiro(sample)
        ordered = np.sort(sample.to_numpy())
        probabilities = (np.arange(1, len(ordered) + 1) - 0.5) / len(ordered)
        theoretical = stats.norm.ppf(probabilities)
        if len(ordered) > 200:
            indices = np.linspace(0, len(ordered) - 1, 200, dtype=int)
            ordered, theoretical = ordered[indices], theoretical[indices]
        results.append({
            "column": name, "eligible": True, "test": "Shapiro–Wilk", "valid_n": len(values),
            "excluded_n": len(frame) - len(values), "tested_n": len(sample), "sampled": sampled,
            "random_seed": seed, "statistic": float(statistic), "p_value": float(p_value), "alpha": alpha,
            "decision": "reject" if p_value < alpha else "insufficient_evidence",
            "interpretation": ("Evidence suggests a deviation from normality" if p_value < alpha else "Insufficient evidence to reject normality") + f" at α = {alpha}.",
            "warning": "Large samples can detect statistically significant but practically small deviations." if len(values) >= 1000 else None,
            "qq": [{"theoretical": float(x), "observed": float(y)} for x, y in zip(theoretical, ordered)],
        })
    return results


def correlation(
    frame: pd.DataFrame, columns: list[str], method: str,
    type_map: dict[str, str] | None = None, excluded: list[str] | None = None,
    missing_strategy: str = "available_case",
) -> dict[str, Any]:
    type_map = type_map or {name: "Numeric continuous" for name in frame.select_dtypes(include=np.number).columns}
    labels = _eligible_numeric(frame, type_map, columns, excluded or [])
    if len(labels) > settings.max_correlation_columns:
        labels = labels[: settings.max_correlation_columns]
        truncated = True
    else:
        truncated = False
    numeric = pd.DataFrame({name: pd.to_numeric(frame[name], errors="coerce").replace([np.inf, -np.inf], np.nan) for name in labels})
    if missing_strategy == "listwise":
        numeric = numeric.dropna()
    coefficients: list[list[float | None]] = []
    p_values: list[list[float | None]] = []
    sample_sizes: list[list[int]] = []
    relationships: list[dict[str, Any]] = []
    for left_index, left in enumerate(labels):
        coefficient_row: list[float | None] = []; p_row: list[float | None] = []; n_row: list[int] = []
        for right_index, right in enumerate(labels):
            if left == right:
                valid = numeric[left].dropna()
                n_row.append(len(valid))
                if len(valid) < 3 or valid.nunique() < 2:
                    coefficient_row.append(None); p_row.append(None)
                else:
                    coefficient_row.append(1.0); p_row.append(0.0)
                continue
            pair = numeric[[left, right]].dropna()
            n = len(pair); n_row.append(n)
            if n < 3 or pair[left].nunique() < 2 or pair[right].nunique() < 2:
                coefficient_row.append(None); p_row.append(None); continue
            test = stats.pearsonr if method == "pearson" else stats.spearmanr
            value, p_value = test(pair[left], pair[right])
            value_float, p_float = float(value), float(p_value)
            coefficient_row.append(value_float); p_row.append(p_float)
            if left_index < right_index:
                relationships.append({"left": left, "right": right, "coefficient": value_float, "p_value": p_float, "n": n})
        coefficients.append(coefficient_row); p_values.append(p_row); sample_sizes.append(n_row)
    relationships.sort(key=lambda item: abs(item["coefficient"]), reverse=True)
    return {
        "method": method, "columns": labels, "coefficients": coefficients, "p_values": p_values,
        "sample_sizes": sample_sizes, "relationships": relationships[:10], "missing_strategy": missing_strategy,
        "truncated": truncated, "warning": "Correlation is exploratory and does not imply causation.",
    }


def distributions(frame: pd.DataFrame, columns: list[str]) -> list[dict[str, Any]]:
    results = []
    for name in columns:
        values = pd.to_numeric(frame[name], errors="coerce").replace([np.inf, -np.inf], np.nan).dropna().astype(float)
        if values.empty:
            continue
        counts, edges = np.histogram(values, bins="auto")
        if len(counts) > 30:
            counts, edges = np.histogram(values, bins=30)
        results.append({
            "column": name, "valid_n": len(values),
            "histogram": [{"start": float(edges[i]), "end": float(edges[i + 1]), "count": int(counts[i])} for i in range(len(counts))],
        })
    return results


def categorical_distributions(
    frame: pd.DataFrame, type_map: dict[str, str], selected: list[str], excluded: list[str], limit: int,
    alpha: float = 0.05,
) -> list[dict[str, Any]]:
    results = []
    for name, semantic_type in type_map.items():
        if semantic_type not in {"Categorical", "Boolean"} or name in excluded or (selected and name not in selected):
            continue
        values = frame[name].dropna().astype(str)
        counts = values.value_counts().head(limit)
        valid_n = len(values)
        values_out = []
        for label, count in counts.items():
            low, high = proportion_interval(int(count), valid_n, 1 - alpha)
            values_out.append({
                "label": str(label), "value": int(count), "percentage": round(int(count) / valid_n * 100, 2),
                "ciLower": low, "ciUpper": high,
            })
        results.append({"column": name, "n": valid_n, "level": 1 - alpha, "values": values_out})
    return results


def datetime_distributions(frame: pd.DataFrame, type_map: dict[str, str], selected: list[str], excluded: list[str]) -> list[dict[str, Any]]:
    results = []
    for name, semantic_type in type_map.items():
        if semantic_type != "Datetime" or name in excluded or (selected and name not in selected):
            continue
        values = pd.to_datetime(frame[name], errors="coerce", format="mixed").dropna()
        if values.empty:
            continue
        counts = values.dt.to_period("M").astype(str).value_counts().sort_index()
        if len(counts) > 30:
            counts = values.dt.to_period("Y").astype(str).value_counts().sort_index()
        results.append({"column": name, "buckets": [{"label": str(label), "count": int(count)} for label, count in counts.items()]})
    return results


def scatter_sample(frame: pd.DataFrame, correlation_result: dict[str, Any], seed: int, missing_strategy: str) -> dict[str, Any] | None:
    if not correlation_result["relationships"]:
        return None
    strongest = correlation_result["relationships"][0]
    left, right = strongest["left"], strongest["right"]
    numeric = pd.DataFrame({name: pd.to_numeric(frame[name], errors="coerce") for name in correlation_result["columns"]}).replace([np.inf, -np.inf], np.nan)
    if missing_strategy == "listwise":
        numeric = numeric.dropna()
    pair = numeric[[left, right]].dropna()
    if len(pair) > 500:
        pair = pair.sample(500, random_state=seed)
    return {"left": left, "right": right, "points": [{"x": float(row[left]), "y": float(row[right])} for _, row in pair.iterrows()]}


def build_analysis(frame: pd.DataFrame, profile: dict[str, Any], config: AnalysisConfig) -> dict[str, Any]:
    type_map = {item["name"]: item["type"] for item in profile["columnsProfile"]}
    selected = config.selectedColumns
    analysis_frame = frame
    if config.missingStrategy == "listwise":
        included = [
            name for name, semantic_type in type_map.items()
            if name not in config.excludedColumns
            and (not selected or name in selected)
            and semantic_type not in {"Identifier", "Free text", "Unsupported or mixed"}
        ]
        if included:
            analysis_frame = frame.dropna(subset=included)
    eligible = _eligible_numeric(analysis_frame, type_map, selected, config.excludedColumns)
    correlation_result = correlation(analysis_frame, eligible, config.correlationMethod, type_map, config.excludedColumns, config.missingStrategy)
    result = {
        "generatedAt": datetime.now(UTC).isoformat(), "config": config.model_dump(), "profile": profile,
        "normality": normality(analysis_frame, eligible, config.significanceLevel, config.normalitySampleLimit, config.randomSeed, type_map, config.excludedColumns),
        "correlation": correlation_result,
        "distributions": distributions(analysis_frame, eligible),
        "categoricalDistributions": categorical_distributions(analysis_frame, type_map, selected, config.excludedColumns, config.topCategories, config.significanceLevel),
        "intervals": descriptive_intervals(frame, type_map, selected, config.excludedColumns, config.significanceLevel),
        "datetimeDistributions": datetime_distributions(analysis_frame, type_map, selected, config.excludedColumns),
        "scatter": scatter_sample(analysis_frame, correlation_result, config.randomSeed, config.missingStrategy),
    }
    from .inference import apply_family_adjustment, compare_groups, crosstab, regression  # inference builds on this module

    result["comparisons"] = [
        compare_groups(analysis_frame, spec.model_dump(), type_map, config.excludedColumns, config.significanceLevel)
        for spec in config.comparisons
    ]
    result["crosstabs"] = [
        crosstab(analysis_frame, spec.model_dump(), type_map, config.excludedColumns, config.significanceLevel)
        for spec in config.crosstabs
    ]
    # Comparisons and cross-tabulations form one family of tests for p-value adjustment.
    result["multipleTesting"] = apply_family_adjustment(result["comparisons"] + result["crosstabs"], config.pAdjust, config.significanceLevel)
    # Regression coefficients answer a different question and are reported unadjusted.
    result["regressions"] = [
        regression(analysis_frame, spec.model_dump(), type_map, config.excludedColumns, config.significanceLevel, config.randomSeed)
        for spec in config.regressions
    ]
    return result
