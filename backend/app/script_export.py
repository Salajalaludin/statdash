"""Generate a Python or R script that reproduces a session's canonical analysis."""

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .config import settings

TEMPLATES = Path(__file__).parent / "script_templates"
SPEC_KEYS = {"comparisons": ("outcome", "group", "method"), "crosstabs": ("row", "column"), "regressions": ("outcome", "predictors")}


class NoSourceFile(ValueError):
    """The session was not created from an uploaded file."""


def script_config(metadata: dict, analysis: dict) -> dict[str, Any]:
    parsing = dict(metadata["parsing_options"])
    if parsing.get("source") == "synthetic_demo":
        raise NoSourceFile("The demo dataset is generated in memory, so there is no file to reproduce. Upload a file to export a script.")
    base_profile = metadata["profile"]
    config = dict(analysis["config"])
    # Only analyses that ran are reproduced; an error item has nothing to reproduce.
    for key, fields in SPEC_KEYS.items():
        config[key] = [{field: item[field] for field in fields} for item in analysis.get(key, []) if item.get("status") == "ok"]
    # In a comparison result, "method" is the test that ran; the requested choice is "selection".
    for spec, item in zip(config["comparisons"], [i for i in analysis.get("comparisons", []) if i.get("status") == "ok"]):
        spec["method"] = item.get("selection") or "auto"
    return {
        "source": base_profile["filename"],
        "parsing": {key: parsing.get(key) for key in ("delimiter", "encoding", "decimal", "thousands", "header_row", "sheet", "missing_tokens")},
        "types": {column["name"]: column["type"] for column in base_profile["columnsProfile"]},
        "settings": config,
    }


def _python_literal(config: dict) -> str:
    text = json.dumps(config, indent=4, ensure_ascii=False)
    return f"r'''{text}'''" if "'''" not in text and not text.endswith("\\") else repr(text)


def _r_string(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def to_r(value: Any, indent: int = 0) -> str:
    """Serialize JSON-like data as an R literal built from list(), c() scalars, and NULL."""
    pad = "  " * (indent + 1)
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, str):
        return _r_string(value)
    if isinstance(value, dict):
        if not value:
            return "list()"
        items = [f"{pad}{_r_string(str(key))} = {to_r(item, indent + 1)}" for key, item in value.items()]
        return "list(\n" + ",\n".join(items) + "\n" + "  " * indent + ")"
    if isinstance(value, list):
        if not value:
            return "list()"
        return "list(" + ", ".join(to_r(item, indent + 1) for item in value) + ")"
    raise TypeError(f"Cannot serialize {type(value).__name__} for R.")


def render_script(language: str, metadata: dict, analysis: dict) -> tuple[str, str]:
    """Return (filename, script text)."""
    config = script_config(metadata, analysis)
    source = config["source"].replace('"', "'").replace("\n", " ")
    template = (TEMPLATES / ("reproduce.py" if language == "python" else "reproduce.R")).read_text(encoding="utf-8")
    text = (
        template.replace("__GENERATED__", datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC"))
        .replace("__VERSION__", f"v{settings.app_version}")
        .replace("__DATA_FILE__", source)
    )
    if language == "python":
        return "statdash_analysis.py", text.replace("__CONFIG_JSON__", _python_literal(config))
    return "statdash_analysis.R", text.replace("__CONFIG_R__", to_r(config))
