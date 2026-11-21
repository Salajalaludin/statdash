"""Inferential tests built on SciPy: group comparisons and multiple-testing adjustment."""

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


def apply_family_adjustment(results: list[dict[str, Any]], method: str, alpha: float) -> dict[str, Any]:
    """Adjust the p-values of every successful test in the family and set each decision."""
    tested = [item for item in results if item.get("status") == "ok" and item.get("pValue") is not None]
    adjusted = adjust_pvalues([item["pValue"] for item in tested], method)
    for item, value in zip(tested, adjusted):
        item["pAdjusted"] = value if len(tested) > 1 and method != "none" else None
        deciding = item["pAdjusted"] if item["pAdjusted"] is not None else item["pValue"]
        item["decision"] = "reject" if deciding < alpha else "insufficient_evidence"
    return {"method": method, "tests": len(tested)}
