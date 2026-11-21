import numpy as np
import pandas as pd
import pytest
from scipy import stats

from app.inference import adjust_pvalues, apply_family_adjustment, compare_groups

TYPES = {"score": "Numeric continuous", "team": "Categorical", "flag": "Boolean", "note": "Free text", "id": "Identifier"}


def frame_for(groups: dict[str, list[float]]) -> pd.DataFrame:
    rows = [(value, label) for label, values in groups.items() for value in values]
    return pd.DataFrame(rows, columns=["score", "team"])


def compare(frame: pd.DataFrame, method: str = "auto", excluded: list[str] | None = None, alpha: float = 0.05):
    return compare_groups(frame, {"outcome": "score", "group": "team", "method": method}, TYPES, excluded or [], alpha)


def test_adjust_pvalues_holm_and_bh_match_hand_calculation():
    p = [0.01, 0.04, 0.03, 0.005]
    assert adjust_pvalues(p, "holm") == pytest.approx([0.03, 0.06, 0.06, 0.02])
    assert adjust_pvalues(p, "bh") == pytest.approx([0.02, 0.04, 0.04, 0.02])
    assert adjust_pvalues(p, "none") == p
    assert adjust_pvalues([0.2], "holm") == [0.2]


def test_two_groups_parametric_matches_welch_t_and_hedges_g():
    a = [5.1, 6.0, 5.8, 6.4, 5.5, 6.1, 5.9]
    b = [6.8, 7.4, 7.1, 6.9, 7.8, 7.2]
    result = compare(frame_for({"a": a, "b": b}), method="parametric")
    reference = stats.ttest_ind(a, b, equal_var=False)
    assert result["status"] == "ok" and result["method"] == "welch_t"
    assert result["statistic"] == pytest.approx(reference.statistic)
    assert result["pValue"] == pytest.approx(reference.pvalue)
    assert result["df"] == [pytest.approx(reference.df)]
    interval = reference.confidence_interval(0.95)
    assert (result["difference"]["lower"], result["difference"]["upper"]) == pytest.approx((interval.low, interval.high))
    na, nb = len(a), len(b)
    pooled = np.sqrt(((na - 1) * np.var(a, ddof=1) + (nb - 1) * np.var(b, ddof=1)) / (na + nb - 2))
    g = (np.mean(a) - np.mean(b)) / pooled * (1 - 3 / (4 * (na + nb) - 9))
    assert result["effect"]["value"] == pytest.approx(g)
    assert result["effect"]["lower"] < g < result["effect"]["upper"]


def test_two_groups_nonparametric_matches_mann_whitney():
    a, b = [1.0, 2.0, 2.5, 3.0, 10.0], [4.0, 5.0, 6.5, 7.0, 30.0]
    result = compare(frame_for({"a": a, "b": b}), method="nonparametric")
    reference = stats.mannwhitneyu(a, b, alternative="two-sided")
    assert result["method"] == "mann_whitney"
    assert result["statistic"] == pytest.approx(reference.statistic)
    assert result["pValue"] == pytest.approx(reference.pvalue)
    assert result["effect"]["value"] == pytest.approx(2 * reference.statistic / 25 - 1)
    assert result["difference"]["estimate"] == pytest.approx(np.median(np.subtract.outer(a, b)))


def test_many_groups_parametric_matches_welch_anova_with_holm_posthoc():
    groups = {"a": [10.0, 11, 12, 13, 12], "b": [14.0, 15, 13, 16, 15], "c": [20.0, 19, 22, 21, 23]}
    result = compare(frame_for(groups), method="parametric")
    reference = stats.f_oneway(*groups.values(), equal_var=False)
    assert result["method"] == "welch_anova"
    assert result["statistic"] == pytest.approx(reference.statistic)
    assert result["pValue"] == pytest.approx(reference.pvalue)
    assert len(result["df"]) == 2 and result["df"][0] == 2
    assert 0 <= result["effect"]["value"] <= 1
    assert [(p["a"], p["b"]) for p in result["posthoc"]] == [("a", "b"), ("a", "c"), ("b", "c")]
    assert {p["statisticLabel"] for p in result["posthoc"]} == {"t"}  # pairwise Welch t, not F
    raw = [p["pValue"] for p in result["posthoc"]]
    assert [p["pAdjusted"] for p in result["posthoc"]] == pytest.approx(adjust_pvalues(raw, "holm"))


def test_many_groups_nonparametric_matches_kruskal_wallis():
    groups = {"a": [1.0, 2, 3, 4], "b": [2.0, 3, 5, 9], "c": [8.0, 9, 10, 40]}
    result = compare(frame_for(groups), method="nonparametric")
    reference = stats.kruskal(*groups.values())
    assert result["method"] == "kruskal"
    assert result["statistic"] == pytest.approx(reference.statistic)
    assert result["pValue"] == pytest.approx(reference.pvalue)
    assert result["effect"]["value"] == pytest.approx(reference.statistic / 11)


def test_auto_selection_follows_group_size_and_normality():
    rng = np.random.default_rng(1)
    skewed = {"a": list(rng.exponential(1, 12) ** 3), "b": list(rng.exponential(1, 12) ** 3 + 2)}
    assert compare(frame_for(skewed))["method"] == "mann_whitney"
    large = {"a": list(rng.exponential(1, 40)), "b": list(rng.exponential(1, 40) + 1)}
    result = compare(frame_for(large))
    assert result["method"] == "welch_t"
    assert "n ≥ 30" in result["selectionReason"]


def test_groups_and_summaries_are_reported_with_intervals():
    result = compare(frame_for({"x": [1.0, 2, 3, 4], "y": [5.0, 6, 7, 8], "z": [9.0]}))
    assert [g["label"] for g in result["groups"]] == ["x", "y"]
    assert result["droppedGroups"] == [{"label": "z", "n": 1}]
    first = result["groups"][0]
    assert first["n"] == 4 and first["mean"] == pytest.approx(2.5)
    assert first["meanLower"] < 2.5 < first["meanUpper"]
    assert any("fewer than two values" in w for w in result["warnings"])


@pytest.mark.parametrize(("spec", "excluded", "message"), [
    ({"outcome": "team", "group": "score"}, [], "must be numeric"),
    ({"outcome": "score", "group": "note"}, [], "must be categorical or boolean"),
    ({"outcome": "score", "group": "team"}, ["team"], "excluded from analysis"),
    ({"outcome": "missing", "group": "team"}, [], "not a column"),
])
def test_invalid_comparisons_return_an_error_item(spec, excluded, message):
    frame = pd.DataFrame({"score": [1.0, 2, 3, 4], "team": ["a", "a", "b", "b"], "note": ["x"] * 4})
    result = compare_groups(frame, {**spec, "method": "auto"}, TYPES, excluded, 0.05)
    assert result["status"] == "error" and message in result["message"]


def test_too_many_groups_or_too_few_values_are_refused():
    many = frame_for({f"g{i}": [1.0, 2.0] for i in range(21)})
    assert "up to 20" in compare(many)["message"]
    single = frame_for({"a": [1.0, 2.0, 3.0], "b": [4.0]})
    assert "At least two groups" in compare(single)["message"]


def test_family_adjustment_sets_adjusted_p_and_decisions():
    results = [
        {"status": "ok", "pValue": 0.01},
        {"status": "ok", "pValue": 0.04},
        {"status": "error", "message": "x"},
    ]
    summary = apply_family_adjustment(results, "holm", 0.05)
    assert summary == {"method": "holm", "tests": 2}
    assert results[0]["pAdjusted"] == pytest.approx(0.02) and results[0]["decision"] == "reject"
    assert results[1]["pAdjusted"] == pytest.approx(0.04) and results[1]["decision"] == "reject"
    single = [{"status": "ok", "pValue": 0.04}]
    apply_family_adjustment(single, "holm", 0.05)
    assert single[0]["pAdjusted"] is None and single[0]["decision"] == "reject"


# ---------- cross-tabulation ----------

from app.inference import crosstab  # noqa: E402

XT_TYPES = {"region": "Categorical", "bought": "Boolean", "score": "Numeric continuous"}


def table_frame(cells: dict[tuple[str, str], int]) -> pd.DataFrame:
    rows = [(r, c) for (r, c), count in cells.items() for _ in range(count)]
    return pd.DataFrame(rows, columns=["region", "bought"])


def run_crosstab(frame, excluded=None, row="region", column="bought"):
    return crosstab(frame, {"row": row, "column": column}, XT_TYPES, excluded or [], 0.05)


def test_crosstab_chi_square_matches_scipy_with_residuals_and_cramers_v():
    cells = {("East", "no"): 30, ("East", "yes"): 10, ("North", "no"): 20, ("North", "yes"): 25, ("South", "no"): 15, ("South", "yes"): 30}
    result = run_crosstab(table_frame(cells))
    counts = np.array([[30, 10], [20, 25], [15, 30]])
    reference = stats.chi2_contingency(counts)
    assert result["method"] == "chi_square"
    assert result["rowLevels"] == ["East", "North", "South"] and result["columnLevels"] == ["no", "yes"]
    assert result["counts"] == counts.tolist()
    assert result["statistic"] == pytest.approx(reference.statistic)
    assert result["pValue"] == pytest.approx(reference.pvalue)
    assert result["df"] == [2]
    n = counts.sum()
    assert result["effect"]["value"] == pytest.approx(np.sqrt(reference.statistic / (n * 1)))
    expected = reference.expected_freq
    rows, cols = counts.sum(1), counts.sum(0)
    z = (counts[0, 0] - expected[0, 0]) / np.sqrt(expected[0, 0] * (1 - rows[0] / n) * (1 - cols[0] / n))
    assert result["residuals"][0][0] == pytest.approx(z)
    assert result["oddsRatio"] is None


def test_sparse_2x2_uses_fisher_with_odds_ratio():
    cells = {("East", "no"): 8, ("East", "yes"): 2, ("North", "no"): 1, ("North", "yes"): 5}
    result = run_crosstab(table_frame(cells))
    counts = np.array([[8, 2], [1, 5]])
    assert result["method"] == "fisher"
    assert result["pValue"] == pytest.approx(stats.fisher_exact(counts).pvalue)
    reference = stats.contingency.odds_ratio(counts)
    assert result["oddsRatio"]["estimate"] == pytest.approx(reference.statistic)
    assert result["oddsRatio"]["kind"] == "conditional MLE"


def test_large_2x2_uses_yates_corrected_chi_square():
    cells = {("East", "no"): 40, ("East", "yes"): 25, ("North", "no"): 20, ("North", "yes"): 35}
    result = run_crosstab(table_frame(cells))
    reference = stats.chi2_contingency(np.array([[40, 25], [20, 35]]))
    assert result["method"] == "chi_square" and "Yates" in result["selectionReason"]
    assert result["statistic"] == pytest.approx(reference.statistic)


def test_sparse_larger_tables_warn_about_expected_counts():
    cells = {("East", "no"): 1, ("East", "yes"): 2, ("North", "no"): 3, ("North", "yes"): 1, ("South", "no"): 2, ("South", "yes"): 4}
    result = run_crosstab(table_frame(cells))
    assert result["method"] == "chi_square"
    assert any("expected counts are below 5" in w for w in result["warnings"])


@pytest.mark.parametrize(("kwargs", "message"), [
    ({"row": "region", "column": "region"}, "two different columns"),
    ({"row": "region", "column": "score"}, "must be categorical or boolean"),
    ({"excluded": ["bought"]}, "excluded from analysis"),
    ({"row": "nope"}, "not a column"),
])
def test_invalid_crosstabs_return_error_items(kwargs, message):
    frame = table_frame({("East", "no"): 3, ("North", "yes"): 3}).assign(score=1.0)
    result = run_crosstab(frame, **kwargs)
    assert result["status"] == "error" and message in result["message"]


def test_crosstab_needs_two_levels_and_respects_level_limit():
    single = table_frame({("East", "no"): 3, ("East", "yes"): 3})
    assert "at least two observed levels" in run_crosstab(single)["message"]
    wide = pd.DataFrame({"region": [f"r{i}" for i in range(21)] * 2, "bought": ["no", "yes"] * 21})
    assert "up to 20 levels" in run_crosstab(wide)["message"]


# ---------- linear regression ----------

from app.inference import regression  # noqa: E402

RG_TYPES = {"y": "Numeric continuous", "x1": "Numeric continuous", "x2": "Numeric discrete", "region": "Categorical", "flag": "Boolean", "note": "Free text"}


def rg_frame(n=60, seed=3):
    rng = np.random.default_rng(seed)
    x1 = rng.normal(10, 2, n)
    x2 = rng.integers(0, 5, n).astype(float)
    region = rng.choice(["North", "South", "East"], n, p=[0.5, 0.3, 0.2])
    effect = pd.Series(region).map({"North": 0.0, "South": 3.0, "East": -2.0}).to_numpy()
    y = 4 + 1.5 * x1 - 0.8 * x2 + effect + rng.normal(0, 1, n)
    return pd.DataFrame({"y": y, "x1": x1, "x2": x2, "region": region, "note": "x"})


def fit(frame, predictors, excluded=None, outcome="y"):
    return regression(frame, {"outcome": outcome, "predictors": predictors}, RG_TYPES, excluded or [], 0.05, 42)


def test_simple_regression_matches_linregress():
    frame = rg_frame()
    result = fit(frame, ["x1"])
    reference = stats.linregress(frame["x1"], frame["y"])
    slope = next(t for t in result["terms"] if t["term"] == "x1")
    intercept = result["terms"][0]
    assert slope["estimate"] == pytest.approx(reference.slope)
    assert slope["se"] == pytest.approx(reference.stderr)
    assert slope["pValue"] == pytest.approx(reference.pvalue)
    assert intercept["estimate"] == pytest.approx(reference.intercept)
    assert intercept["se"] == pytest.approx(reference.intercept_stderr)
    assert result["rSquared"] == pytest.approx(reference.rvalue ** 2)
    assert slope["standardized"] == pytest.approx(reference.rvalue)


def test_multiple_regression_with_dummies_matches_normal_equations():
    frame = rg_frame()
    result = fit(frame, ["x1", "x2", "region"])
    assert result["references"] == {"region": "North"}  # most frequent level
    assert [t["term"] for t in result["terms"]] == ["(Intercept)", "x1", "x2", "region = East", "region = South"]
    x = np.column_stack([np.ones(len(frame)), frame["x1"], frame["x2"], frame["region"] == "East", frame["region"] == "South"]).astype(float)
    y = frame["y"].to_numpy()
    beta = np.linalg.solve(x.T @ x, x.T @ y)
    resid = y - x @ beta
    sigma2 = resid @ resid / (len(y) - 5)
    se = np.sqrt(np.diag(np.linalg.inv(x.T @ x)) * sigma2)
    assert [t["estimate"] for t in result["terms"]] == pytest.approx(beta)
    assert [t["se"] for t in result["terms"]] == pytest.approx(se)
    crit = stats.t.ppf(0.975, len(y) - 5)
    assert result["terms"][1]["lower"] == pytest.approx(beta[1] - crit * se[1])
    r2 = 1 - resid @ resid / ((y - y.mean()) ** 2).sum()
    assert result["rSquared"] == pytest.approx(r2)
    assert result["adjRSquared"] == pytest.approx(1 - (1 - r2) * (len(y) - 1) / (len(y) - 5))
    assert result["df"] == [4.0, len(y) - 5.0]
    assert result["pValue"] < 0.001
    others = np.delete(x, 1, axis=1)
    fitted = others @ np.linalg.lstsq(others, x[:, 1], rcond=None)[0]
    r2_x1 = 1 - ((x[:, 1] - fitted) ** 2).sum() / ((x[:, 1] - x[:, 1].mean()) ** 2).sum()
    assert result["terms"][1]["vif"] == pytest.approx(1 / (1 - r2_x1))
    assert len(result["residualPoints"]) == len(frame)
    assert result["residualShapiroP"] is not None


def test_regression_reports_listwise_rows_and_small_sample_warning():
    frame = rg_frame(n=30)
    frame.loc[:4, "x1"] = np.nan
    result = fit(frame, ["x1", "x2", "region"])
    assert result["n"] == 25
    assert any("left out (listwise)" in w for w in result["warnings"])
    assert any("rows per term" in w for w in result["warnings"])


def test_perfect_collinearity_is_refused():
    frame = rg_frame()
    frame["x2"] = frame["x1"] * 2
    assert "perfectly collinear" in fit(frame, ["x1", "x2"])["message"]


@pytest.mark.parametrize(("predictors", "outcome", "excluded", "message"), [
    ([], "y", [], "at least one predictor"),
    (["y"], "y", [], "cannot predict itself"),
    (["x1"], "region", [], "must be numeric"),
    (["note"], "y", [], "must be numeric, categorical, or boolean"),
    (["x1"], "y", ["x1"], "excluded from analysis"),
    (["nope"], "y", [], "not a column"),
])
def test_invalid_models_return_error_items(predictors, outcome, excluded, message):
    result = fit(rg_frame(), predictors, excluded, outcome)
    assert result["status"] == "error" and message in result["message"]


def test_model_needs_more_rows_than_parameters():
    assert "more complete rows than parameters" in fit(rg_frame(n=3), ["x1", "x2", "region"])["message"]
