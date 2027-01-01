#!/usr/bin/env python3
"""Reproduce a StatDash analysis from the original data file.

Generated __GENERATED__ by StatDash __VERSION__ for "__DATA_FILE__".

Every number comes from pandas, NumPy, and SciPy calls you can read below, with the
parsing options, column types, exclusions, filters, and settings used in StatDash.
Requirements: Python 3.12 with pandas, numpy, and scipy (openpyxl/xlrd for Excel).
You may use, change, and share this exported script under any terms.

Usage:
    python statdash_analysis.py [path/to/data] [--json results.json]
"""

import argparse
import csv
import json
import sys
from itertools import combinations

import numpy as np
import pandas as pd
from scipy import stats

CONFIG = json.loads(__CONFIG_JSON__)

# ---------------------------------------------------------------- data


def unique_columns(columns):
    """Blank names become "Unnamed"; repeats get _2, _3, ... (as in StatDash)."""
    seen, result = {}, []
    for raw in columns:
        name = str(raw).strip() or "Unnamed"
        count = seen.get(name, 0)
        result.append(name if count == 0 else f"{name}_{count + 1}")
        seen[name] = count + 1
    return result


def read_data(path):
    p = CONFIG["parsing"]
    missing = p.get("missing_tokens") or None
    if str(path).lower().endswith(".csv"):
        frame = pd.read_csv(
            path, sep=p["delimiter"], encoding=p["encoding"], decimal=p["decimal"],
            thousands=p.get("thousands"), header=p["header_row"], na_values=missing, keep_default_na=True,
        )
        header = []
        if p["header_row"] == 0:
            with open(path, encoding=p["encoding"], newline="") as handle:
                header = next(csv.reader(handle, delimiter=p["delimiter"]), [])
    else:
        sheet = p.get("sheet")
        sheet = 0 if sheet is None else (int(sheet) if str(sheet).isdigit() else sheet)
        frame = pd.read_excel(path, sheet_name=sheet, header=p["header_row"], na_values=missing)
        header = list(pd.read_excel(path, sheet_name=sheet, header=None, nrows=p["header_row"] + 1).iloc[p["header_row"]])
    columns = unique_columns(header) if len(header) == len(frame.columns) else unique_columns(frame.columns)
    frame.columns = columns
    return frame


def numeric(series):
    return pd.to_numeric(series, errors="coerce").replace([np.inf, -np.inf], np.nan)


# ---------------------------------------------------------------- filters
# Conditions combine with AND; a missing value never matches a value condition.


def filter_mask(frame, spec, semantic_type):
    series, op = frame[spec["column"]], spec["operator"]
    present = series.notna()
    if op == "is_missing":
        return ~present
    if op == "not_missing":
        return present
    kind = "numeric" if semantic_type.startswith("Numeric") else "datetime" if semantic_type == "Datetime" else "text"
    convert = float if kind == "numeric" else (lambda v: pd.to_datetime(str(v), format="mixed"))
    ordered = numeric(series) if kind == "numeric" else pd.to_datetime(series, errors="coerce", format="mixed")
    if op == "between":
        low, high = (convert(v) for v in spec["values"])
        return ordered.ge(low) & ordered.le(high)
    if op in {"gt", "gte", "lt", "lte"}:
        return {"gt": ordered.gt, "gte": ordered.ge, "lt": ordered.lt, "lte": ordered.le}[op](convert(spec["value"]))
    wanted = [str(v) for v in (spec["values"] if op in {"in", "not_in"} else [spec["value"]])]
    matches = ordered.isin([float(v) for v in wanted]) if kind == "numeric" else series.astype(str).isin(wanted)
    matches &= present
    return ~matches & present if op in {"neq", "not_in"} else matches


def apply_filters(frame):
    mask = pd.Series(True, index=frame.index)
    for spec in CONFIG["settings"]["filters"]:
        mask &= filter_mask(frame, spec, CONFIG["types"][spec["column"]])
    return frame.loc[mask]


# ---------------------------------------------------------------- descriptive


def mean_interval(values, level):
    n = len(values)
    if n < 2:
        return None, None
    se = float(values.std(ddof=1)) / np.sqrt(n)
    if se == 0:
        return float(values.mean()), float(values.mean())
    low, high = stats.t.interval(level, n - 1, loc=float(values.mean()), scale=se)
    return float(low), float(high)


def median_interval(values, level):
    n, tail = len(values), (1 - level) / 2
    r = int(stats.binom.ppf(tail, n, 0.5)) if n else -1
    while r >= 0 and stats.binom.cdf(r, n, 0.5) > tail:
        r -= 1
    if r < 0:
        return None, None
    ordered = np.sort(values.to_numpy())
    return float(ordered[r]), float(ordered[n - r - 1])


def included(name):
    s = CONFIG["settings"]
    return name not in s["excludedColumns"] and (not s["selectedColumns"] or name in s["selectedColumns"])


def eligible_numeric(frame):
    s = CONFIG["settings"]
    candidates = s["selectedColumns"] or list(frame.columns)
    return [
        name for name in candidates
        if name in frame.columns and name not in s["excludedColumns"]
        and CONFIG["types"].get(name, "").startswith("Numeric") and numeric(frame[name]).nunique(dropna=True) > 1
    ]


# ---------------------------------------------------------------- inference


def adjust(p_values, method):
    m = len(p_values)
    if m <= 1 or method == "none":
        return list(p_values)
    order = np.argsort(p_values)
    ranked = np.asarray(p_values, dtype=float)[order]
    if method == "holm":
        adjusted = np.maximum.accumulate((m - np.arange(m)) * ranked)
    else:
        adjusted = np.minimum.accumulate((m / np.arange(m, 0, -1)) * ranked[::-1])[::-1]
    out = np.empty(m)
    out[order] = np.minimum(adjusted, 1.0)
    return [float(v) for v in out]


def two_groups(a, b, parametric, level):
    if parametric:
        test = stats.ttest_ind(a, b, equal_var=False)
        na, nb = len(a), len(b)
        pooled = np.sqrt(((na - 1) * a.var(ddof=1) + (nb - 1) * b.var(ddof=1)) / (na + nb - 2))
        g = 0.0 if pooled == 0 else (a.mean() - b.mean()) / pooled * (1 - 3 / (4 * (na + nb) - 9))
        return "Welch's t-test", "t", float(test.statistic), float(test.pvalue), ("Hedges' g", float(g))
    test = stats.mannwhitneyu(a, b, alternative="two-sided")
    return "Mann–Whitney U test", "U", float(test.statistic), float(test.pvalue), ("Rank-biserial r", 2 * float(test.statistic) / (len(a) * len(b)) - 1)


def compare(frame, spec, alpha):
    data = pd.DataFrame({"y": numeric(frame[spec["outcome"]]), "g": frame[spec["group"]]}).dropna()
    data["g"] = data["g"].astype(str)
    counts = data["g"].value_counts()
    labels = sorted(label for label in counts.index if counts[label] >= 2)
    groups = [data.loc[data["g"] == label, "y"].to_numpy(dtype=float) for label in labels]
    if spec["method"] == "auto":
        def normal_enough(values):
            if len(values) >= 30:
                return True
            return 3 <= len(values) <= 5000 and np.ptp(values) > 0 and stats.shapiro(values).pvalue >= alpha
        parametric = all(normal_enough(values) for values in groups)
    else:
        parametric = spec["method"] == "parametric"
    if len(groups) == 2:
        label, stat_label, statistic, p, effect = two_groups(groups[0], groups[1], parametric, 1 - alpha)
    elif parametric:
        test = stats.f_oneway(*groups, equal_var=False)
        everything = np.concatenate(groups)
        n, k = len(everything), len(groups)
        ss_b = sum(len(g) * (g.mean() - everything.mean()) ** 2 for g in groups)
        ss_w = sum(((g - g.mean()) ** 2).sum() for g in groups)
        omega = max(0.0, float((ss_b - (k - 1) * ss_w / (n - k)) / (ss_b + ss_w + ss_w / (n - k))))
        label, stat_label, statistic, p, effect = "Welch's ANOVA", "F", float(test.statistic), float(test.pvalue), ("ω²", omega)
    else:
        test = stats.kruskal(*groups)
        n = sum(len(g) for g in groups)
        label, stat_label, statistic, p, effect = "Kruskal–Wallis test", "H", float(test.statistic), float(test.pvalue), ("ε²", float(test.statistic) / (n - 1))
    return {"outcome": spec["outcome"], "group": spec["group"], "test": label, "statisticLabel": stat_label,
            "statistic": statistic, "pValue": p, "effect": {"name": effect[0], "value": effect[1]},
            "groups": {label_: {"n": len(values), "mean": float(values.mean())} for label_, values in zip(labels, groups)}}


def crosstab(frame, spec):
    data = frame[[spec["row"], spec["column"]]].dropna().astype(str)
    table = pd.crosstab(data[spec["row"]], data[spec["column"]]).sort_index().sort_index(axis=1)
    counts = table.to_numpy(dtype=float)
    n = counts.sum()
    expected = stats.contingency.expected_freq(counts)
    v = float(np.sqrt(stats.chi2_contingency(counts, correction=False).statistic / (n * (min(counts.shape) - 1))))
    if counts.shape == (2, 2) and (expected < 5).any():
        test, statistic, p = "Fisher's exact test", None, float(stats.fisher_exact(counts.astype(int)).pvalue)
    else:
        chi = stats.chi2_contingency(counts)  # Yates continuity correction on 2 x 2 tables
        test, statistic, p = "Chi-square test of independence", float(chi.statistic), float(chi.pvalue)
    return {"row": spec["row"], "column": spec["column"], "test": test, "statistic": statistic, "pValue": p,
            "cramersV": v, "counts": counts.astype(int).tolist()}


def regression(frame, spec, alpha):
    outcome, predictors = spec["outcome"], spec["predictors"]
    data = frame[[outcome, *predictors]].copy()
    for name in [outcome, *predictors]:
        if CONFIG["types"][name].startswith("Numeric"):
            data[name] = numeric(data[name])
    data = data.dropna()
    columns, names = [np.ones(len(data))], ["(Intercept)"]
    for name in predictors:
        if CONFIG["types"][name].startswith("Numeric"):
            columns.append(data[name].to_numpy(dtype=float))
            names.append(name)
            continue
        labels = data[name].astype(str)
        counts = labels.value_counts()
        reference = sorted(counts.index[counts == counts.max()])[0]  # most frequent level
        for level in sorted(counts.index):
            if level != reference:
                columns.append((labels == level).to_numpy(dtype=float))
                names.append(f"{name} = {level}")
    x, y = np.column_stack(columns), data[outcome].to_numpy(dtype=float)
    n, k = x.shape
    inverse = np.linalg.inv(x.T @ x)
    beta = inverse @ x.T @ y
    residuals = y - x @ beta
    sigma2 = residuals @ residuals / (n - k)
    se = np.sqrt(np.diag(inverse) * sigma2)
    critical = stats.t.ppf(1 - alpha / 2, n - k)
    r2 = 1 - (residuals @ residuals) / ((y - y.mean()) ** 2).sum()
    return {"outcome": outcome, "n": int(n), "rSquared": float(r2), "adjRSquared": float(1 - (1 - r2) * (n - 1) / (n - k)),
            "terms": [{"term": t, "estimate": float(b), "se": float(s), "pValue": float(2 * stats.t.sf(abs(b / s), n - k)),
                       "lower": float(b - critical * s), "upper": float(b + critical * s)} for t, b, s in zip(names, beta, se)]}


# ---------------------------------------------------------------- run


def run(path):
    s = CONFIG["settings"]
    alpha, level = s["significanceLevel"], 1 - s["significanceLevel"]
    raw = read_data(path)
    frame = apply_filters(raw)
    analysis_frame = frame
    if s["missingStrategy"] == "listwise":
        keep = [n for n, t in CONFIG["types"].items() if included(n) and t not in {"Identifier", "Free text", "Unsupported or mixed"}]
        if keep:
            analysis_frame = frame.dropna(subset=keep)
    results = {"rowsRead": len(raw), "rowsAnalysed": len(frame), "intervals": [], "normality": []}

    for name, semantic_type in CONFIG["types"].items():
        if semantic_type.startswith("Numeric") and included(name) and name in frame.columns:
            values = numeric(frame[name]).dropna().astype(float)  # available case, like the descriptive table
            if values.empty:
                continue
            mean_low, mean_high = mean_interval(values, level)
            median_low, median_high = median_interval(values, level)
            results["intervals"].append({"column": name, "n": len(values), "mean": float(values.mean()), "meanLower": mean_low,
                                         "meanUpper": mean_high, "median": float(values.median()), "medianLower": median_low, "medianUpper": median_high})

    eligible = eligible_numeric(analysis_frame)
    for name in eligible:
        values = numeric(analysis_frame[name]).dropna().astype(float)
        if len(values) < 3 or values.nunique() < 3:
            continue
        sample = values.sample(s["normalitySampleLimit"], random_state=s["randomSeed"]) if len(values) > s["normalitySampleLimit"] else values
        result = stats.shapiro(sample)
        results["normality"].append({"column": name, "tested_n": len(sample), "statistic": float(result.statistic), "p_value": float(result.pvalue)})

    labels = eligible[:30]
    table = pd.DataFrame({name: numeric(analysis_frame[name]) for name in labels})
    if s["missingStrategy"] == "listwise":
        table = table.dropna()
    test = stats.pearsonr if s["correlationMethod"] == "pearson" else stats.spearmanr
    matrix = []
    for left in labels:
        row = []
        for right in labels:
            pair = table[[left, right]].dropna() if left != right else table[[left]].dropna()
            if left == right:
                row.append(1.0 if len(pair) >= 3 and pair[left].nunique() >= 2 else None)
            elif len(pair) < 3 or pair[left].nunique() < 2 or pair[right].nunique() < 2:
                row.append(None)
            else:
                row.append(float(test(pair[left], pair[right])[0]))
        matrix.append(row)
    results["correlation"] = {"method": s["correlationMethod"], "columns": labels, "coefficients": matrix}

    results["comparisons"] = [compare(analysis_frame, spec, alpha) for spec in s["comparisons"]]
    results["crosstabs"] = [crosstab(analysis_frame, spec) for spec in s["crosstabs"]]
    family = results["comparisons"] + results["crosstabs"]  # one family for p-value adjustment
    for item, p_adjusted in zip(family, adjust([item["pValue"] for item in family], s["pAdjust"])):
        item["pAdjusted"] = p_adjusted if len(family) > 1 and s["pAdjust"] != "none" else None
    results["regressions"] = [regression(analysis_frame, spec, alpha) for spec in s["regressions"]]
    return results


def show(results):
    print(f"Rows read: {results['rowsRead']:,}; rows analysed: {results['rowsAnalysed']:,}")
    for item in results["intervals"]:
        print(f"  {item['column']}: n = {item['n']}, mean = {item['mean']:.4g} [{item['meanLower']}, {item['meanUpper']}]")
    for item in results["normality"]:
        print(f"  Shapiro–Wilk {item['column']}: W = {item['statistic']:.4f}, p = {item['p_value']:.4g}")
    for item in results["comparisons"]:
        print(f"  {item['outcome']} by {item['group']}: {item['test']} {item['statisticLabel']} = {item['statistic']:.4f}, p = {item['pValue']:.4g}")
    for item in results["crosstabs"]:
        print(f"  {item['row']} x {item['column']}: {item['test']}, p = {item['pValue']:.4g}, Cramér's V = {item['cramersV']:.3f}")
    for item in results["regressions"]:
        print(f"  Regression of {item['outcome']}: R² = {item['rSquared']:.4f}, n = {item['n']}")
        for term in item["terms"]:
            print(f"    {term['term']}: {term['estimate']:.4g} (SE {term['se']:.4g}, p = {term['pValue']:.4g})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("data", nargs="?", default=CONFIG["source"], help="the original data file")
    parser.add_argument("--json", help="also write the results to this JSON file")
    args = parser.parse_args()
    output = run(args.data)
    show(output)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as handle:
            json.dump(output, handle, indent=2, default=str)
    sys.exit(0)
