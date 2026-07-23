from reportlab.lib.units import mm
from reportlab.platypus import Paragraph

from app.reports import _table


def test_pdf_table_wraps_long_values_within_cells():
    table = _table(
        [["Min", "Max"], ["2025-07-14T00:00:00", "2026-07-13T00:00:00"]],
        [16 * mm, 16 * mm],
    )

    value_cell = table._cellvalues[1][0]
    assert isinstance(value_cell, Paragraph)
    assert value_cell.wrap(16 * mm - 8, 100 * mm)[1] == 2 * value_cell.style.leading
