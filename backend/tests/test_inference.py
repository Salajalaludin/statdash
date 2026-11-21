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
