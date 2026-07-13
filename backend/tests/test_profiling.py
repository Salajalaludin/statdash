import numpy as np
import pandas as pd

from app.analysis import correlation, normality
from app.profiling import build_profile, infer_type


def test_unique_float_measurements_remain_continuous():
    series = pd.Series([index + 0.12345 for index in range(30)], name="measurement")
    assert infer_type(series) == "Numeric continuous"


def test_unique_datetime_strings_are_detected_before_generic_identifiers():
    series = pd.Series(pd.date_range("2025-01-01", periods=30).astype(str), name="measurement_date")
    assert infer_type(series) == "Datetime"


def test_pandas_3_string_dtype_is_profiled_as_categorical():
    series = pd.Series(["North", "South", "North"], name="region")
    assert str(series.dtype) == "str"
    assert infer_type(series) == "Categorical"


def test_identifier_name_is_detected_and_excluded_by_type_map():
    frame = pd.DataFrame({"record_id": range(40), "score": np.linspace(1.1, 8.9, 40), "result": np.linspace(2, 20, 40)})
    profile = build_profile(frame, "fixture.csv", "00000000-0000-4000-8000-000000000000")
    types = {item["name"]: item["type"] for item in profile["columnsProfile"]}
    assert types["record_id"] == "Identifier"
    corr = correlation(frame, [], "pearson", types)
    assert "record_id" not in corr["columns"]
    assert all(item["column"] != "record_id" for item in normality(frame, [], .05, 5000, 42, types))


def test_numeric_profile_contains_full_descriptive_statistics():
    frame = pd.DataFrame({"score": [1, 2, 3, 4, 100, None]})
    score = build_profile(frame, "fixture.csv", "00000000-0000-4000-8000-000000000000")["columnsProfile"][0]
    assert score["valid"] == 5 and score["missing"] == 1
    assert score["median"] == 3 and score["outliers"] == 1
    assert score["variance"] is not None and score["skewness"] is not None and score["kurtosis"] is not None


def test_correlation_reports_pairwise_sample_sizes():
    frame = pd.DataFrame({"a": [1, 2, 3, np.nan], "b": [2, 4, np.nan, 8]})
    types = {"a": "Numeric continuous", "b": "Numeric continuous"}
    result = correlation(frame, [], "pearson", types)
    assert result["sample_sizes"][0][1] == 2


def test_profile_warns_about_near_constant_and_infinite_numeric_values():
    frame = pd.DataFrame({"score": [1.0] * 99 + [np.inf]})
    profile = build_profile(frame, "fixture.csv", "00000000-0000-4000-8000-000000000000")
    codes = {item["code"] for item in profile["warnings"]}
    assert "near_constant" in codes
    assert "infinite_values" in codes
