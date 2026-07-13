from __future__ import annotations

import math
import re
import uuid
from datetime import UTC, datetime
from typing import Any

import numpy as np
import pandas as pd

from .config import settings


def _safe(value: Any) -> Any:
    if value is None or value is pd.NA:
        return None
    if isinstance(value, (np.integer, np.floating)):
        value = value.item()
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, (pd.Timestamp, datetime)):
        return value.isoformat()
    return value


def _name_suggests_identifier(name: Any) -> bool:
    normalized = re.sub(r"[^a-z0-9]+", " ", str(name).lower()).strip()
    tokens = set(normalized.split())
    return normalized == "id" or "uuid" in tokens or "identifier" in tokens or normalized.endswith(" id") or normalized.endswith(" code")


def infer_type(series: pd.Series) -> str:
    valid = series.dropna()
    if valid.empty:
        return "Unsupported or mixed"
    if pd.api.types.is_bool_dtype(series):
        return "Boolean"
    if pd.api.types.is_datetime64_any_dtype(series):
        return "Datetime"
    if pd.api.types.is_numeric_dtype(series):
        if _name_suggests_identifier(series.name) and valid.nunique() / len(valid) > 0.8:
            return "Identifier"
        unique = int(valid.nunique())
        discrete_limit = max(20, int(math.sqrt(len(valid))))
        if pd.api.types.is_integer_dtype(series) and unique <= discrete_limit:
            return "Numeric discrete"
        return "Numeric continuous"

    text = valid.astype(str).str.strip()
    lowered = set(text.str.lower().unique())
    if lowered and lowered <= {"true", "false", "yes", "no", "y", "n", "0", "1"}:
        return "Boolean"
    if _name_suggests_identifier(series.name) and text.nunique() / len(text) > 0.8:
        return "Identifier"

    numeric = pd.to_numeric(text.str.replace(",", "", regex=False), errors="coerce")
    numeric_ratio = float(numeric.notna().mean())
    if numeric_ratio >= 0.9:
        parsed = numeric.dropna()
        integer_like = bool(np.allclose(parsed, np.round(parsed)))
        discrete_limit = max(20, int(math.sqrt(len(parsed))))
        return "Numeric discrete" if integer_like and parsed.nunique() <= discrete_limit else "Numeric continuous"

    dates = pd.to_datetime(text.head(500), errors="coerce", format="mixed")
    if float(dates.notna().mean()) >= settings.datetime_confidence:
        return "Datetime"

    uniqueness = text.nunique() / len(text)
    if uniqueness > 0.98 and len(text) > 20:
        return "Identifier"
    median_len = float(text.str.len().median())
    if median_len > 30 or (uniqueness > 0.5 and median_len > 18):
        return "Free text"
    return "Categorical"


def _granularity(values: pd.Series) -> str | None:
    if len(values) < 2:
        return None
    ordered = values.sort_values().drop_duplicates()
    if len(ordered) < 2:
        return None
    median_seconds = ordered.diff().dropna().dt.total_seconds().median()
    if median_seconds >= 31_536_000:
        return "year"
    if median_seconds >= 2_419_200:
        return "month"
    if median_seconds >= 86_400:
        return "day"
    if median_seconds >= 3_600:
        return "hour"
    if median_seconds >= 60:
        return "minute"
    return "second"


def column_profile(series: pd.Series, semantic_type: str, top_categories: int = 10) -> dict[str, Any]:
    valid_original = series.dropna()
    missing = int(series.isna().sum())
    valid_count = int(len(series) - missing)
    unique = int(valid_original.nunique())
    result: dict[str, Any] = {
        "name": str(series.name), "type": semantic_type, "valid": valid_count,
        "missing": missing, "missingPct": round(missing / len(series) * 100, 2) if len(series) else 0,
        "unique": unique, "uniquenessRatio": round(unique / valid_count, 4) if valid_count else 0,
        "invalidParse": 0, "examples": [str(value)[:80] for value in valid_original.drop_duplicates().head(3)],
        "warnings": [],
    }
    if semantic_type.startswith("Numeric"):
        parsed = pd.to_numeric(valid_original.astype(str).str.replace(",", "", regex=False), errors="coerce") if not pd.api.types.is_numeric_dtype(series) else pd.to_numeric(valid_original, errors="coerce")
        result["invalidParse"] = int(parsed.isna().sum())
        values = parsed.replace([np.inf, -np.inf], np.nan).dropna().astype(float)
        if len(values):
            q1, q3 = values.quantile([0.25, 0.75]); iqr = float(q3 - q1)
            lower, upper = float(q1 - 1.5 * iqr), float(q3 + 1.5 * iqr)
            lower_count = int((values < lower).sum()) if iqr else 0
            upper_count = int((values > upper).sum()) if iqr else 0
            mean = float(values.mean())
            result.update(
                mean=_safe(mean), median=_safe(values.median()), std=_safe(values.std(ddof=1)),
                variance=_safe(values.var(ddof=1)), min=_safe(values.min()), max=_safe(values.max()),
                q1=_safe(q1), q3=_safe(q3), range=_safe(values.max() - values.min()), iqr=_safe(iqr),
                skewness=_safe(values.skew()), kurtosis=_safe(values.kurt()),
                coefficientVariation=_safe(values.std(ddof=1) / mean) if mean != 0 else None,
                lowerFence=lower if iqr else None, upperFence=upper if iqr else None,
                outliers=lower_count + upper_count,
                outlierPct=round((lower_count + upper_count) / len(values) * 100, 2),
                lowerOutliers=lower_count, upperOutliers=upper_count,
            )
            if iqr == 0:
                result["warnings"].append("IQR outlier detection suppressed because IQR is zero.")
            if semantic_type == "Numeric discrete" and unique <= 10:
                result["warnings"].append("Outlier fences can be misleading for highly discrete values.")
    elif semantic_type in {"Categorical", "Boolean"} and valid_count:
        counts = valid_original.astype(str).value_counts()
        mode_frequency = int(counts.iloc[0])
        result.update(
            mode=str(counts.index[0]), modeFrequency=mode_frequency,
            modePercentage=round(mode_frequency / valid_count * 100, 2),
            topValues=[{"label": str(label), "value": int(count), "percentage": round(int(count) / valid_count * 100, 2)} for label, count in counts.head(top_categories).items()],
        )
        if unique > 50 or unique / valid_count > 0.5:
            result["warnings"].append("High-cardinality categorical variable.")
        if int((counts / valid_count < 0.01).sum()):
            result["warnings"].append("Rare categories detected below 1% frequency.")
    elif semantic_type == "Datetime":
        parsed = pd.to_datetime(valid_original, errors="coerce", format="mixed")
        result["invalidParse"] = int(parsed.isna().sum())
        values = parsed.dropna()
        if len(values):
            earliest, latest = values.min(), values.max()
            result.update(min=_safe(earliest), max=_safe(latest), earliest=_safe(earliest), latest=_safe(latest), timeSpan=str(latest - earliest), granularity=_granularity(values))
    elif semantic_type in {"Identifier", "Free text"}:
        text = valid_original.astype(str)
        lengths = text.str.len()
        if len(lengths):
            result.update(minTextLength=int(lengths.min()), medianTextLength=float(lengths.median()), maxTextLength=int(lengths.max()))
        if semantic_type == "Identifier":
            result["warnings"].append("Excluded from unsuitable statistical analyses.")
    return result


def build_profile(
    frame: pd.DataFrame, filename: str, session_id: str | None = None, *,
    overrides: dict[str, str] | None = None, excluded: list[str] | None = None,
    ingestion_warnings: list[dict[str, str]] | None = None, parsing_options: dict[str, Any] | None = None,
    sheet: str | None = None, top_categories: int = 10,
) -> dict[str, Any]:
    sid = session_id or str(uuid.uuid4()); overrides = overrides or {}; excluded = excluded or []
    columns = [column_profile(frame[name], overrides.get(str(name), infer_type(frame[name])), top_categories) for name in frame.columns]
    missing = int(frame.isna().sum().sum()); duplicates = int(frame.duplicated().sum())
    empty_rows = int(frame.isna().all(axis=1).sum()); empty_columns = int(frame.isna().all(axis=0).sum())
    warnings: list[dict[str, Any]] = list(ingestion_warnings or [])
    if missing:
        affected = sum(1 for c in columns if c["missing"])
        warnings.append({"severity": "warning", "title": "Missing values detected", "detail": f"{missing:,} cells across {affected} columns.", "code": "missing_values"})
    if duplicates:
        warnings.append({"severity": "warning", "title": "Duplicate rows detected", "detail": f"{duplicates:,} duplicate rows were found and preserved.", "code": "duplicate_rows"})
    for item in columns:
        if item["valid"] and item["unique"] == 1:
            warnings.append({"severity": "warning", "title": "Constant column", "detail": f"{item['name']} contains one nonmissing value.", "code": "constant_column", "column": item["name"]})
        if item.get("outliers"):
            warnings.append({"severity": "warning", "title": "Potential outliers", "detail": f"{item['name']} has {item['outliers']:,} values beyond the IQR fences.", "code": "iqr_outliers", "column": item["name"]})
        if item["type"] == "Identifier":
            warnings.append({"severity": "info", "title": "Identifier excluded", "detail": f"{item['name']} is excluded from unsuitable tests.", "code": "identifier_excluded", "column": item["name"]})
        if item["name"] in excluded:
            warnings.append({"severity": "info", "title": "Column excluded", "detail": f"{item['name']} was excluded by configuration.", "code": "column_excluded", "column": item["name"]})
        if item["invalidParse"]:
            warnings.append({"severity": "warning", "title": "Invalid values for detected type", "detail": f"{item['name']} contains {item['invalidParse']:,} values that could not be parsed as {item['type']}.", "code": "invalid_parse", "column": item["name"]})
        if item["type"] in {"Categorical", "Boolean"} and any("High-cardinality" in message for message in item["warnings"]):
            warnings.append({"severity": "warning", "title": "High-cardinality categorical variable", "detail": f"{item['name']} has {item['unique']:,} distinct values.", "code": "high_cardinality", "column": item["name"]})
        if item["valid"] and item["unique"] > 1:
            top_share = float(frame[item["name"]].value_counts(dropna=True, normalize=True).iloc[0])
            if top_share >= 0.99:
                warnings.append({"severity": "warning", "title": "Near-constant column", "detail": f"{item['name']} has one value in {top_share:.1%} of valid rows.", "code": "near_constant", "column": item["name"]})
        if item["type"].startswith("Numeric"):
            infinite_count = int(np.isinf(pd.to_numeric(frame[item["name"]], errors="coerce")).sum())
            if infinite_count:
                warnings.append({"severity": "warning", "title": "Infinite numeric values", "detail": f"{item['name']} contains {infinite_count:,} infinite values excluded from summaries.", "code": "infinite_values", "column": item["name"]})
    if not warnings:
        warnings.append({"severity": "info", "title": "No immediate quality warnings", "detail": "All default profiling rules passed.", "code": "quality_pass"})
    preview = [{str(key): _safe(value) for key, value in row.items()} for row in frame.head(settings.preview_rows).to_dict(orient="records")]
    memory = int(frame.memory_usage(deep=True).sum())
    return {
        "sessionId": sid, "filename": filename, "sheet": sheet, "rows": len(frame), "columns": len(frame.columns),
        "missingCells": missing, "duplicates": duplicates, "emptyRows": empty_rows, "emptyColumns": empty_columns,
        "memory": f"{memory / 1024 / 1024:.2f} MB" if memory >= 1024**2 else f"{memory / 1024:.1f} KB",
        "analyzedAt": datetime.now(UTC).strftime("%b %d, %Y · %H:%M UTC"), "parsingOptions": parsing_options or {},
        "columnsProfile": columns, "warnings": warnings, "preview": preview,
    }
