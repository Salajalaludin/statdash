import math

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from app.analysis import build_analysis, mean_interval, median_interval, proportion_interval
from app.profiling import build_profile
from app.schemas import AnalysisConfig


def test_mean_interval_matches_t_formula():
    values = pd.Series([4.1, 5.0, 5.9, 6.2, 7.4, 8.8])
    low, high = mean_interval(values, 0.95)
    n, mean, sd = len(values), values.mean(), values.std(ddof=1)
    half = stats.t.ppf(0.975, n - 1) * sd / math.sqrt(n)
    assert low == pytest.approx(mean - half)
    assert high == pytest.approx(mean + half)


def test_mean_interval_needs_two_values_and_handles_constants():
    assert mean_interval(pd.Series([3.0]), 0.95) == (None, None)
    assert mean_interval(pd.Series([2.0, 2.0, 2.0]), 0.95) == (2.0, 2.0)


def test_median_interval_uses_order_statistics_with_at_least_nominal_coverage():
    values = pd.Series(np.arange(1, 21, dtype=float))  # n = 20
    low, high, coverage = median_interval(values, 0.95)
    # For n = 20 the exact 95% interval is [X(6), X(15)] with coverage 1 - 2 * P(B <= 5) ≈ 0.9586.
    assert (low, high) == (6.0, 15.0)
    assert coverage == pytest.approx(1 - 2 * stats.binom.cdf(5, 20, 0.5))
    assert coverage >= 0.95


def test_median_interval_is_undefined_when_the_sample_is_too_small():
    assert median_interval(pd.Series([1.0, 2.0, 3.0, 4.0, 5.0]), 0.95) == (None, None, None)


def test_proportion_interval_matches_wilson_formula():
    count, n, z = 11, 15, stats.norm.ppf(0.975)
    p = count / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    low, high = proportion_interval(count, n, 0.95)
    assert low == pytest.approx((centre - half) * 100)
    assert high == pytest.approx((centre + half) * 100)


def _analysis(frame: pd.DataFrame, **config):
    profile = build_profile(frame, "sample.csv", "00000000-0000-4000-8000-000000000000")
    return build_analysis(frame, profile, AnalysisConfig(**config))


def test_analysis_result_carries_intervals_at_the_configured_level():
    frame = pd.DataFrame({
        "score": [12.0, 15.5, 9.1, None, 14.2, 11.8, 13.3, 10.0, 16.4, 12.9],
        "team": ["a", "b", "a", "b", "a", "b", "a", "b", "a", "b"],
    })
    default = _analysis(frame)
    strict = _analysis(frame, significanceLevel=0.01)

    interval = next(item for item in default["intervals"] if item["column"] == "score")
    assert interval["n"] == 9
    assert interval["level"] == pytest.approx(0.95)
    assert interval["mean"] == pytest.approx(frame["score"].mean())
    wider = next(item for item in strict["intervals"] if item["column"] == "score")
    assert wider["level"] == pytest.approx(0.99)
    assert wider["meanUpper"] - wider["meanLower"] > interval["meanUpper"] - interval["meanLower"]

    team = next(item for item in default["categoricalDistributions"] if item["column"] == "team")
    assert team["n"] == 10
    share = team["values"][0]
    assert share["ciLower"] < share["percentage"] < share["ciUpper"]


def test_excluded_columns_get_no_interval():
    frame = pd.DataFrame({"score": [1.0, 2.0, 3.0, 4.0], "other": [4.0, 3.0, 2.0, 1.0]})
    result = _analysis(frame, excludedColumns=["other"])
    assert [item["column"] for item in result["intervals"]] == ["score"]
