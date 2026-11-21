import pandas as pd
import pytest

from app.filters import FilterError, apply_filters, filter_options
from app.schemas import FilterSpec

FRAME = pd.DataFrame({
    "region": ["North", "South", "North", None, "East"],
    "score": [10.0, 25.0, None, 40.0, 55.0],
    "joined": ["2026-01-05", "2026-02-10", "2026-03-15", None, "2026-04-20"],
    "member": [True, False, True, True, None],
})
TYPES = {"region": "Categorical", "score": "Numeric continuous", "joined": "Datetime", "member": "Boolean"}


def rows(*specs: dict) -> list[int]:
    return list(apply_filters(FRAME, [FilterSpec(**spec) for spec in specs], TYPES).index)


def test_equality_and_sets_match_category_labels_and_skip_missing():
    assert rows({"column": "region", "operator": "eq", "value": "North"}) == [0, 2]
    assert rows({"column": "region", "operator": "neq", "value": "North"}) == [1, 4]  # missing never matches
    assert rows({"column": "region", "operator": "in", "values": ["South", "East"]}) == [1, 4]
    assert rows({"column": "region", "operator": "not_in", "values": ["South"]}) == [0, 2, 4]
    assert rows({"column": "member", "operator": "eq", "value": "True"}) == [0, 2, 3]


def test_numeric_and_date_ranges():
    assert rows({"column": "score", "operator": "gte", "value": 25}) == [1, 3, 4]
    assert rows({"column": "score", "operator": "between", "values": [20, 50]}) == [1, 3]
    assert rows({"column": "score", "operator": "eq", "value": "10"}) == [0]
    assert rows({"column": "joined", "operator": "lt", "value": "2026-03-01"}) == [0, 1]
    assert rows({"column": "joined", "operator": "between", "values": ["2026-02-01", "2026-03-31"]}) == [1, 2]


def test_missing_operators_and_and_combination():
    assert rows({"column": "score", "operator": "is_missing"}) == [2]
    assert rows({"column": "region", "operator": "not_missing"}, {"column": "score", "operator": "gt", "value": 20}) == [1, 4]


@pytest.mark.parametrize(("spec", "message"), [
    ({"column": "missing_col", "operator": "eq", "value": "x"}, "Unknown filter columns"),
    ({"column": "region", "operator": "gt", "value": 3}, "ranges need a numeric or datetime column"),
    ({"column": "score", "operator": "gt", "value": "many"}, "needs a number"),
    ({"column": "score", "operator": "between", "values": [50, 10]}, "lower bound above"),
    ({"column": "score", "operator": "between", "values": [1]}, "exactly two values"),
    ({"column": "region", "operator": "eq"}, "needs a value"),
    ({"column": "region", "operator": "in", "values": []}, "at least one value"),
])
def test_invalid_filters_explain_themselves(spec, message):
    with pytest.raises(FilterError, match=message):
        rows(spec)


def test_filter_options_describe_the_unfiltered_columns():
    options = {item["column"]: item for item in filter_options(FRAME, TYPES, excluded=["member"])}
    assert set(options) == {"region", "score", "joined"}
    assert options["region"]["values"] == ["North", "South", "East"]
    assert (options["score"]["min"], options["score"]["max"]) == (10.0, 55.0)
    assert options["joined"]["earliest"].startswith("2026-01-05")
