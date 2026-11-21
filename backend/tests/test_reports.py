from reportlab.lib.units import mm
from reportlab.platypus import Paragraph

from app.reports import _filter_rows, _table, comparison_summary, describe_filter


def test_pdf_table_wraps_long_values_within_cells():
    table = _table(
        [["Min", "Max"], ["2025-07-14T00:00:00", "2026-07-13T00:00:00"]],
        [16 * mm, 16 * mm],
    )

    value_cell = table._cellvalues[1][0]
    assert isinstance(value_cell, Paragraph)
    assert value_cell.wrap(16 * mm - 8, 100 * mm)[1] == 2 * value_cell.style.leading


def test_reports_state_the_row_filter():
    analysis = {"filter": {
        "conditions": [
            {"column": "region", "operator": "in", "values": ["North", "East"]},
            {"column": "score", "operator": "between", "values": [10, 50]},
        ],
        "rowsBefore": 1200, "rowsAfter": 310,
    }}
    assert _filter_rows(analysis) == [
        ["Rows analysed", "310 of 1,200 (filtered)"],
        ["Filter 1", "region is one of North, East"],
        ["Filter 2", "score between 10 and 50"],
    ]
    assert _filter_rows({"filter": None}) == []
    assert describe_filter({"column": "x", "operator": "is_missing"}) == "x is missing"


def test_comparison_summary_reads_as_one_quotable_sentence():
    item = {
        "methodLabel": "Welch's t-test", "statisticLabel": "t", "df": [9.84], "statistic": -2.5,
        "pValue": 0.0312, "pAdjusted": 0.0624, "n": 12,
        "effect": {"name": "Hedges' g", "value": -1.3, "lower": -2.5, "upper": -0.1, "magnitude": "large"},
    }
    assert comparison_summary(item) == (
        "Welch's t-test: t(9.84) = -2.500, p = 0.031 (adjusted p = 0.062); "
        "Hedges' g = -1.30 [-2.50, -0.10] (large); n = 12."
    )
