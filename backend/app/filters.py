"""Row filters applied before every statistic.

Conditions combine with AND. A missing value never matches a value condition; only
``is_missing`` selects missing values.
"""

from typing import Any

import numpy as np
import pandas as pd

from .schemas import FilterSpec

RANGE_OPERATORS = {"gt", "gte", "lt", "lte", "between"}
SET_OPERATORS = {"in", "not_in"}
OPTION_VALUE_LIMIT = 50


class FilterError(ValueError):
    """A filter that cannot be applied, with a message fit for the analyst."""


def _kind(semantic_type: str) -> str:
    if semantic_type.startswith("Numeric"):
        return "numeric"
    if semantic_type == "Datetime":
        return "datetime"
    return "text"


def _ordered(series: pd.Series, kind: str) -> pd.Series:
    if kind == "numeric":
        return pd.to_numeric(series, errors="coerce").replace([np.inf, -np.inf], np.nan)
    return pd.to_datetime(series, errors="coerce", format="mixed")


def _bound(value: Any, kind: str, column: str) -> Any:
    try:
        if kind == "numeric":
            number = float(value)
            if not np.isfinite(number):
                raise ValueError
            return number
        parsed = pd.to_datetime(str(value), format="mixed")
        if pd.isna(parsed):
            raise ValueError
        return parsed
    except (TypeError, ValueError) as exc:
        expected = "a number" if kind == "numeric" else "a date"
        raise FilterError(f"The filter on {column} needs {expected}; got {value!r}.") from exc


def condition_mask(frame: pd.DataFrame, spec: FilterSpec, semantic_type: str) -> pd.Series:
    series = frame[spec.column]
    present = series.notna()
    if spec.operator == "is_missing":
        return ~present
    if spec.operator == "not_missing":
        return present
    kind = _kind(semantic_type)
    if spec.operator in RANGE_OPERATORS:
        if kind == "text":
            raise FilterError(f"{spec.column} is {semantic_type}; ranges need a numeric or datetime column.")
        values = _ordered(series, kind)
        if spec.operator == "between":
            if len(spec.values) != 2:
                raise FilterError(f"The between filter on {spec.column} needs exactly two values.")
            low, high = (_bound(item, kind, spec.column) for item in spec.values)
            if low > high:
                raise FilterError(f"The between filter on {spec.column} has its lower bound above its upper bound.")
            return values.ge(low) & values.le(high)
        if spec.value is None:
            raise FilterError(f"The filter on {spec.column} needs a value.")
        bound = _bound(spec.value, kind, spec.column)
        return {"gt": values.gt, "gte": values.ge, "lt": values.lt, "lte": values.le}[spec.operator](bound)
    # Equality and set membership compare like the category labels shown on screen.
    if spec.operator in SET_OPERATORS:
        if not spec.values:
            raise FilterError(f"The filter on {spec.column} needs at least one value.")
        wanted = [str(item) for item in spec.values]
    else:
        if spec.value is None:
            raise FilterError(f"The filter on {spec.column} needs a value.")
        wanted = [str(spec.value)]
    if kind == "numeric":
        numbers = _ordered(series, kind)
        targets = [_bound(item, kind, spec.column) for item in wanted]
        matches = numbers.isin(targets)
    else:
        matches = series.astype(str).isin(wanted)
    matches &= present
    return ~matches & present if spec.operator in {"neq", "not_in"} else matches


def apply_filters(frame: pd.DataFrame, filters: list[FilterSpec], type_map: dict[str, str]) -> pd.DataFrame:
    unknown = sorted({spec.column for spec in filters} - set(frame.columns))
    if unknown:
        raise FilterError(f"Unknown filter columns: {', '.join(unknown)}.")
    mask = pd.Series(True, index=frame.index)
    for spec in filters:
        mask &= condition_mask(frame, spec, type_map.get(spec.column, "Free text"))
    return frame.loc[mask]


def filter_options(frame: pd.DataFrame, type_map: dict[str, str], excluded: list[str]) -> list[dict[str, Any]]:
    """What each column can be filtered by, from the unfiltered data."""
    options = []
    for name, semantic_type in type_map.items():
        if name in excluded or name not in frame.columns or semantic_type in {"Identifier", "Free text"}:
            continue
        kind = _kind(semantic_type)
        item: dict[str, Any] = {"column": name, "type": semantic_type, "kind": kind}
        if kind == "numeric":
            values = _ordered(frame[name], kind).dropna()
            if values.empty:
                continue
            item.update(min=float(values.min()), max=float(values.max()))
        elif kind == "datetime":
            values = _ordered(frame[name], kind).dropna()
            if values.empty:
                continue
            item.update(earliest=values.min().isoformat(), latest=values.max().isoformat())
        else:
            counts = frame[name].dropna().astype(str).value_counts()
            item.update(values=[str(label) for label in counts.index[:OPTION_VALUE_LIMIT]], truncated=len(counts) > OPTION_VALUE_LIMIT)
        options.append(item)
    return options
