"""Inferential tests built on SciPy: group comparisons, cross-tabulations, and multiple-testing adjustment."""

from itertools import combinations
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

from .analysis import mean_interval

MAX_GROUPS = 20
LARGE_GROUP = 30  # every group this large: the t/F tests are robust to non-normality
SHAPIRO_MAX = 5000

METHOD_LABELS = {
    "welch_t": "Welch's t-test",
    "mann_whitney": "Mann–Whitney U test",
    "welch_anova": "Welch's ANOVA",
    "kruskal": "Kruskal–Wallis test",
}


def adjust_pvalues(p_values: list[float], method: str) -> list[float]:
    """Holm or Benjamini–Hochberg adjusted p-values, in the input order."""
    m = len(p_values)
    if m <= 1 or method == "none":
        return list(p_values)
    order = np.argsort(p_values)
    ranked = np.asarray(p_values, dtype=float)[order]
    if method == "holm":
        adjusted = np.maximum.accumulate((m - np.arange(m)) * ranked)
    else:  # Benjamini–Hochberg
        adjusted = np.minimum.accumulate((m / np.arange(m, 0, -1)) * ranked[::-1])[::-1]
    adjusted = np.minimum(adjusted, 1.0)
    result = np.empty(m)
    result[order] = adjusted
    return [float(value) for value in result]


def _error(spec: dict, message: str) -> dict[str, Any]:
    return {**spec, "status": "error", "message": message}


def _hedges_g(a: np.ndarray, b: np.ndarray, level: float) -> tuple[float, float, float]:
    na, nb = len(a), len(b)
    pooled = np.sqrt(((na - 1) * a.var(ddof=1) + (nb - 1) * b.var(ddof=1)) / (na + nb - 2))
    if pooled == 0:
        return 0.0, 0.0, 0.0
    d = (a.mean() - b.mean()) / pooled
    g = d * (1 - 3 / (4 * (na + nb) - 9))
    se = np.sqrt((na + nb) / (na * nb) + g * g / (2 * (na + nb)))
    z = stats.norm.ppf(1 - (1 - level) / 2)
    return float(g), float(g - z * se), float(g + z * se)


def _magnitude(value: float, small: float, medium: float, large: float) -> str:
    size = abs(value)
    return "large" if size >= large else "medium" if size >= medium else "small" if size >= small else "negligible"


def _two_groups(a: np.ndarray, b: np.ndarray, labels: tuple[str, str], parametric: bool, level: float) -> dict[str, Any]:
    if parametric:
        test = stats.ttest_ind(a, b, equal_var=False)
        interval = test.confidence_interval(level)
        g, g_low, g_high = _hedges_g(a, b, level)
        return {
            "method": "welch_t", "statistic": float(test.statistic), "statisticLabel": "t", "df": [float(test.df)],
            "pValue": float(test.pvalue),
            "effect": {"name": "Hedges' g", "value": g, "lower": g_low, "upper": g_high, "magnitude": _magnitude(g, 0.2, 0.5, 0.8)},
            "difference": {"label": f"Mean difference ({labels[0]} − {labels[1]})", "estimate": float(a.mean() - b.mean()), "lower": float(interval.low), "upper": float(interval.high)},
        }
    test = stats.mannwhitneyu(a, b, alternative="two-sided")
    r = 2 * float(test.statistic) / (len(a) * len(b)) - 1
    difference = None
    if len(a) * len(b) <= 2_000_000:
        difference = {"label": f"Hodges–Lehmann shift ({labels[0]} − {labels[1]})", "estimate": float(np.median(np.subtract.outer(a, b))), "lower": None, "upper": None}
    return {
        "method": "mann_whitney", "statistic": float(test.statistic), "statisticLabel": "U", "df": None,
        "pValue": float(test.pvalue),
        "effect": {"name": "Rank-biserial r", "value": r, "lower": None, "upper": None, "magnitude": _magnitude(r, 0.1, 0.3, 0.5)},
        "difference": difference,
    }


def _welch_df(groups: list[np.ndarray]) -> list[float]:
    k = len(groups)
    weights = np.array([len(g) / g.var(ddof=1) if g.var(ddof=1) > 0 else np.inf for g in groups])
    if not np.all(np.isfinite(weights)):
        return [float(k - 1)]
    total = weights.sum()
    tail = sum((1 - w / total) ** 2 / (len(g) - 1) for w, g in zip(weights, groups))
    return [float(k - 1), float((k * k - 1) / (3 * tail))] if tail > 0 else [float(k - 1)]


def _many_groups(groups: list[np.ndarray], parametric: bool) -> dict[str, Any]:
    n = sum(len(g) for g in groups)
    k = len(groups)
    if parametric:
        test = stats.f_oneway(*groups, equal_var=False)
        everything = np.concatenate(groups)
        ss_between = sum(len(g) * (g.mean() - everything.mean()) ** 2 for g in groups)
        ss_within = sum(((g - g.mean()) ** 2).sum() for g in groups)
        ms_within = ss_within / (n - k)
        omega = max(0.0, float((ss_between - (k - 1) * ms_within) / (ss_between + ss_within + ms_within)))
        return {
            "method": "welch_anova", "statistic": float(test.statistic), "statisticLabel": "F", "df": _welch_df(groups),
            "pValue": float(test.pvalue),
            "effect": {"name": "ω²", "value": omega, "lower": None, "upper": None, "magnitude": _magnitude(omega, 0.01, 0.06, 0.14)},
            "difference": None,
        }
    test = stats.kruskal(*groups)
    epsilon = float(test.statistic) / (n - 1)
    return {
        "method": "kruskal", "statistic": float(test.statistic), "statisticLabel": "H", "df": [float(k - 1)],
        "pValue": float(test.pvalue),
        "effect": {"name": "ε²", "value": epsilon, "lower": None, "upper": None, "magnitude": _magnitude(epsilon, 0.01, 0.08, 0.26)},
        "difference": None,
    }


def compare_groups(frame: pd.DataFrame, spec: dict, type_map: dict[str, str], excluded: list[str], alpha: float) -> dict[str, Any]:
    outcome, group, requested = spec["outcome"], spec["group"], spec.get("method", "auto")
    level = 1 - alpha
    for name in (outcome, group):
        if name not in frame.columns:
            return _error(spec, f"{name} is not a column in this dataset.")
        if name in excluded:
            return _error(spec, f"{name} is excluded from analysis.")
    if not type_map.get(outcome, "").startswith("Numeric"):
        return _error(spec, f"The outcome {outcome} must be numeric; it is {type_map.get(outcome)}.")
    if type_map.get(group) not in {"Categorical", "Boolean"}:
        return _error(spec, f"The grouping variable {group} must be categorical or boolean; it is {type_map.get(group)}.")
    data = pd.DataFrame({
        "y": pd.to_numeric(frame[outcome], errors="coerce").replace([np.inf, -np.inf], np.nan),
        "g": frame[group],
    }).dropna()
    data["g"] = data["g"].astype(str)
    counts = data["g"].value_counts()
    if len(counts) > MAX_GROUPS:
        return _error(spec, f"{group} has {len(counts)} groups; group comparisons support up to {MAX_GROUPS}.")
    kept = [label for label in counts.index if counts[label] >= 2]
    dropped = [{"label": label, "n": int(counts[label])} for label in counts.index if counts[label] < 2]
    if len(kept) < 2:
        return _error(spec, f"At least two groups of {group} need two or more valid {outcome} values.")
    kept.sort()
    arrays = [data.loc[data["g"] == label, "y"].to_numpy(dtype=float) for label in kept]

    groups_out = []
    for label, values in zip(kept, arrays):
        low, high = mean_interval(pd.Series(values), level)
        shapiro_p = None
        if 3 <= len(values) <= SHAPIRO_MAX and np.ptp(values) > 0:
            shapiro_p = float(stats.shapiro(values).pvalue)
        groups_out.append({
            "label": label, "n": len(values), "mean": float(values.mean()), "meanLower": low, "meanUpper": high,
            "sd": float(values.std(ddof=1)), "median": float(np.median(values)),
            "q1": float(np.percentile(values, 25)), "q3": float(np.percentile(values, 75)), "shapiroP": shapiro_p,
        })

    if requested == "auto":
        normal_enough = all(g["n"] >= LARGE_GROUP or (g["shapiroP"] is not None and g["shapiroP"] >= alpha) for g in groups_out)
        parametric = normal_enough
        reason = (
            f"Parametric: every group has n ≥ {LARGE_GROUP} or Shapiro–Wilk does not reject normality at α = {alpha}."
            if parametric else
            f"Nonparametric: at least one group has n < {LARGE_GROUP} and Shapiro–Wilk rejects normality at α = {alpha}, or is too small to test."
        )
    else:
        parametric = requested == "parametric"
        reason = f"{'Parametric' if parametric else 'Nonparametric'} test chosen in the configuration."

    warnings = []
    variance = None
    if all(len(values) >= 2 for values in arrays) and any(np.ptp(values) > 0 for values in arrays):
        levene = stats.levene(*arrays, center="median")
        variance = {"test": "Brown–Forsythe", "statistic": float(levene.statistic), "pValue": float(levene.pvalue)}
        if parametric and levene.pvalue < alpha:
            warnings.append("Group variances differ; Welch's test does not assume equal variances.")
    if dropped:
        warnings.append(f"Groups with fewer than two values were left out: {', '.join(item['label'] for item in dropped)}.")

    test = _two_groups(arrays[0], arrays[1], (kept[0], kept[1]), parametric, level) if len(arrays) == 2 else _many_groups(arrays, parametric)

    posthoc = []
    if len(arrays) > 2:
        for (i, a), (j, b) in combinations(enumerate(arrays), 2):
            pair = _two_groups(a, b, (kept[i], kept[j]), parametric, level)
            posthoc.append({
                "a": kept[i], "b": kept[j], "statistic": pair["statistic"], "statisticLabel": pair["statisticLabel"],
                "pValue": pair["pValue"], "estimate": pair["difference"]["estimate"] if pair["difference"] else None,
            })
        for item, adjusted in zip(posthoc, adjust_pvalues([item["pValue"] for item in posthoc], "holm")):
            item["pAdjusted"] = adjusted

    return {
        **spec, "status": "ok", "methodLabel": METHOD_LABELS[test["method"]], "selection": requested, "selectionReason": reason,
        "n": int(sum(len(values) for values in arrays)), "level": level, "alpha": alpha,
        "groups": groups_out, "droppedGroups": dropped, "variance": variance,
        **test, "posthoc": posthoc, "warnings": warnings,
    }


MAX_LEVELS = 20


def _cramers_v_magnitude(value: float, smaller_dimension: int) -> str:
    # Cohen's thresholds scaled by the degrees of freedom of the smaller dimension.
    scale = np.sqrt(max(1, smaller_dimension - 1))
    return _magnitude(value, 0.1 / scale, 0.3 / scale, 0.5 / scale)


def crosstab(frame: pd.DataFrame, spec: dict, type_map: dict[str, str], excluded: list[str], alpha: float) -> dict[str, Any]:
    row, column = spec["row"], spec["column"]
    level = 1 - alpha
    if row == column:
        return _error(spec, "Choose two different columns.")
    for name in (row, column):
        if name not in frame.columns:
            return _error(spec, f"{name} is not a column in this dataset.")
        if name in excluded:
            return _error(spec, f"{name} is excluded from analysis.")
        if type_map.get(name) not in {"Categorical", "Boolean"}:
            return _error(spec, f"{name} must be categorical or boolean; it is {type_map.get(name)}.")
    data = frame[[row, column]].dropna().astype(str)
    table = pd.crosstab(data[row], data[column])
    if table.shape[0] > MAX_LEVELS or table.shape[1] > MAX_LEVELS:
        return _error(spec, f"Cross-tabulation supports up to {MAX_LEVELS} levels per variable; this table is {table.shape[0]} × {table.shape[1]}.")
    if table.shape[0] < 2 or table.shape[1] < 2:
        return _error(spec, "Each variable needs at least two observed levels.")
    table = table.sort_index().sort_index(axis=1)
    counts = table.to_numpy(dtype=float)
    n = counts.sum()
    expected = stats.contingency.expected_freq(counts)
    row_totals, column_totals = counts.sum(axis=1), counts.sum(axis=0)
    residuals = (counts - expected) / np.sqrt(expected * np.outer(1 - row_totals / n, 1 - column_totals / n))
    low_share = float((expected < 5).mean())
    is_2x2 = counts.shape == (2, 2)
    plain = stats.chi2_contingency(counts, correction=False)
    smaller = min(counts.shape)
    v = float(np.sqrt(plain.statistic / (n * (smaller - 1))))
    warnings = []
    odds = None
    if is_2x2:
        ratio = stats.contingency.odds_ratio(counts.astype(int))
        interval = ratio.confidence_interval(level)
        odds = {"estimate": float(ratio.statistic), "lower": float(interval.low), "upper": float(interval.high), "kind": "conditional MLE"}
    if is_2x2 and (expected < 5).any():
        exact = stats.fisher_exact(counts.astype(int))
        test = {"method": "fisher", "methodLabel": "Fisher's exact test", "statistic": None, "statisticLabel": None, "df": None, "pValue": float(exact.pvalue)}
        reason = "Fisher's exact test: a 2 × 2 table with an expected count below 5."
    else:
        chi = stats.chi2_contingency(counts)  # Yates continuity correction on 2 × 2 tables
        test = {"method": "chi_square", "methodLabel": "Chi-square test of independence", "statistic": float(chi.statistic), "statisticLabel": "χ²", "df": [float(chi.dof)], "pValue": float(chi.pvalue)}
        reason = "Chi-square test of independence" + (" with Yates' continuity correction (2 × 2 table)." if is_2x2 else ".")
        if low_share > 0.2:
            warnings.append(f"{low_share:.0%} of expected counts are below 5; the chi-square approximation may be unreliable. Consider merging sparse levels.")
    return {
        **spec, "status": "ok", **test, "selectionReason": reason, "n": int(n), "level": level, "alpha": alpha,
        "rowLevels": [str(x) for x in table.index], "columnLevels": [str(x) for x in table.columns],
        "counts": counts.astype(int).tolist(), "expected": expected.tolist(), "residuals": residuals.tolist(),
        "rowTotals": row_totals.astype(int).tolist(), "columnTotals": column_totals.astype(int).tolist(),
        "lowExpectedShare": low_share,
        "effect": {"name": "Cramér's V", "value": v, "lower": None, "upper": None, "magnitude": _cramers_v_magnitude(v, smaller)},
        "oddsRatio": odds, "warnings": warnings,
    }


def apply_family_adjustment(results: list[dict[str, Any]], method: str, alpha: float) -> dict[str, Any]:
    """Adjust the p-values of every successful test in the family and set each decision."""
    tested = [item for item in results if item.get("status") == "ok" and item.get("pValue") is not None]
    adjusted = adjust_pvalues([item["pValue"] for item in tested], method)
    for item, value in zip(tested, adjusted):
        item["pAdjusted"] = value if len(tested) > 1 and method != "none" else None
        deciding = item["pAdjusted"] if item["pAdjusted"] is not None else item["pValue"]
        item["decision"] = "reject" if deciding < alpha else "insufficient_evidence"
    return {"method": method, "tests": len(tested)}


# ---------- linear regression ----------

MAX_PREDICTORS = 10
RESIDUAL_POINTS = 500


def _design(data: pd.DataFrame, predictors: list[str], type_map: dict[str, str]) -> tuple[np.ndarray, list[dict[str, Any]], dict[str, str]]:
    """Intercept, numeric columns, and treatment-coded categories against the most frequent level."""
    columns = [np.ones(len(data))]
    terms: list[dict[str, Any]] = [{"term": "(Intercept)", "predictor": None, "level": None}]
    references: dict[str, str] = {}
    for name in predictors:
        if type_map[name].startswith("Numeric"):
            columns.append(data[name].to_numpy(dtype=float))
            terms.append({"term": name, "predictor": name, "level": None})
            continue
        labels = data[name].astype(str)
        counts = labels.value_counts()
        reference = sorted(counts.index[counts == counts.max()])[0]
        references[name] = reference
        for level in sorted(counts.index):
            if level == reference:
                continue
            columns.append((labels == level).to_numpy(dtype=float))
            terms.append({"term": f"{name} = {level}", "predictor": name, "level": level})
    return np.column_stack(columns), terms, references


def _r_squared(y: np.ndarray, x: np.ndarray) -> float:
    beta, *_ = np.linalg.lstsq(x, y, rcond=None)
    residual = y - x @ beta
    total = ((y - y.mean()) ** 2).sum()
    return float(1 - (residual @ residual) / total) if total > 0 else 1.0


def regression(frame: pd.DataFrame, spec: dict, type_map: dict[str, str], excluded: list[str], alpha: float, seed: int) -> dict[str, Any]:
    outcome, predictors = spec["outcome"], list(dict.fromkeys(spec["predictors"]))
    level = 1 - alpha
    if not predictors:
        return _error(spec, "Choose at least one predictor.")
    if len(predictors) > MAX_PREDICTORS:
        return _error(spec, f"A model supports up to {MAX_PREDICTORS} predictors.")
    for name in [outcome, *predictors]:
        if name not in frame.columns:
            return _error(spec, f"{name} is not a column in this dataset.")
        if name in excluded:
            return _error(spec, f"{name} is excluded from analysis.")
    if outcome in predictors:
        return _error(spec, f"{outcome} cannot predict itself.")
    if not type_map.get(outcome, "").startswith("Numeric"):
        return _error(spec, f"The outcome {outcome} must be numeric; it is {type_map.get(outcome)}.")
    for name in predictors:
        kind = type_map.get(name, "")
        if not (kind.startswith("Numeric") or kind in {"Categorical", "Boolean"}):
            return _error(spec, f"The predictor {name} must be numeric, categorical, or boolean; it is {kind}.")
    data = frame[[outcome, *predictors]].copy()
    for name in [outcome, *predictors]:
        if type_map[name].startswith("Numeric"):
            data[name] = pd.to_numeric(data[name], errors="coerce").replace([np.inf, -np.inf], np.nan)
    data = data.dropna()
    for name in predictors:
        if not type_map[name].startswith("Numeric") and data[name].astype(str).nunique() > MAX_LEVELS:
            return _error(spec, f"{name} has more than {MAX_LEVELS} levels; merge levels before using it as a predictor.")
    x, terms, references = _design(data, predictors, type_map)
    y = data[outcome].to_numpy(dtype=float)
    n, k = x.shape
    if n <= k:
        return _error(spec, f"The model needs more complete rows than parameters ({n} rows for {k} parameters).")
    if np.linalg.matrix_rank(x) < k:
        constant = [t["term"] for t, column in zip(terms[1:], x[:, 1:].T) if np.ptp(column) == 0]
        detail = f" Constant terms: {', '.join(constant)}." if constant else ""
        return _error(spec, "The predictors are perfectly collinear, so the coefficients are not identifiable." + detail)

    xtx_inv = np.linalg.inv(x.T @ x)
    beta = xtx_inv @ x.T @ y
    fitted = x @ beta
    residuals = y - fitted
    df_resid = n - k
    ssr = float(residuals @ residuals)
    sst = float(((y - y.mean()) ** 2).sum())
    sigma2 = ssr / df_resid
    se = np.sqrt(np.diag(xtx_inv) * sigma2)
    t_values = np.divide(beta, se, out=np.full(k, np.nan), where=se > 0)
    p_values = 2 * stats.t.sf(np.abs(t_values), df_resid)
    critical = stats.t.ppf(1 - alpha / 2, df_resid)
    r2 = 1 - ssr / sst if sst > 0 else float("nan")
    adj = 1 - (1 - r2) * (n - 1) / df_resid if sst > 0 else float("nan")
    f_stat = ((sst - ssr) / (k - 1)) / sigma2 if k > 1 and sigma2 > 0 else float("nan")
    f_p = float(stats.f.sf(f_stat, k - 1, df_resid)) if np.isfinite(f_stat) else None

    sd_y = y.std(ddof=1)
    for index, term in enumerate(terms):
        term.update(
            estimate=float(beta[index]), se=float(se[index]),
            t=float(t_values[index]) if np.isfinite(t_values[index]) else None,
            pValue=float(p_values[index]) if np.isfinite(p_values[index]) else None,
            lower=float(beta[index] - critical * se[index]), upper=float(beta[index] + critical * se[index]),
            standardized=None, vif=None,
        )
        if term["predictor"] and term["level"] is None and sd_y > 0:
            term["standardized"] = float(beta[index] * x[:, index].std(ddof=1) / sd_y)
    if k > 2:
        for index in range(1, k):
            others = np.delete(x, index, axis=1)
            r2_j = _r_squared(x[:, index], others)
            terms[index]["vif"] = float(1 / (1 - r2_j)) if r2_j < 1 else None

    warnings = []
    if n < 10 * (k - 1):
        warnings.append(f"Only {n} complete rows for {k - 1} predictor terms; estimates may be unstable (a common guide is at least 10 rows per term).")
    high_vif = [t["term"] for t in terms if t["vif"] and t["vif"] > 5]
    if high_vif:
        warnings.append(f"High multicollinearity (VIF > 5): {', '.join(high_vif)}. Coefficients for these terms are imprecise.")
    dropped = len(frame) - n
    if dropped:
        warnings.append(f"{dropped:,} rows with a missing outcome or predictor were left out (listwise).")

    rng = np.random.default_rng(seed)
    sample = rng.choice(n, size=min(n, SHAPIRO_MAX), replace=False) if n > SHAPIRO_MAX else np.arange(n)
    shapiro_p = float(stats.shapiro(residuals[sample]).pvalue) if n >= 3 and np.ptp(residuals) > 0 else None
    points = rng.choice(n, size=RESIDUAL_POINTS, replace=False) if n > RESIDUAL_POINTS else np.arange(n)
    return {
        **spec, "predictors": predictors, "status": "ok", "n": int(n), "parameters": int(k), "level": level, "alpha": alpha,
        "terms": terms, "references": references,
        "rSquared": float(r2), "adjRSquared": float(adj), "fStatistic": float(f_stat) if np.isfinite(f_stat) else None,
        "df": [float(k - 1), float(df_resid)], "pValue": f_p, "residualSE": float(np.sqrt(sigma2)),
        "residualShapiroP": shapiro_p,
        "residualPoints": [{"fitted": float(fitted[i]), "residual": float(residuals[i])} for i in sorted(points)],
        "warnings": warnings,
    }
