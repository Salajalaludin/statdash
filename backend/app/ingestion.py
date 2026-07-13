from __future__ import annotations

import csv
import io
import json
import zipfile
from dataclasses import asdict, dataclass, field
from typing import Any

import pandas as pd
from fastapi import HTTPException
from openpyxl import load_workbook

from .config import settings


@dataclass
class IngestionOptions:
    delimiter: str | None = None
    encoding: str | None = None
    decimal: str = "."
    thousands: str | None = None
    header_row: int = 0
    sheet: str | int | None = None
    missing_tokens: list[str] = field(default_factory=list)

    def public(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class IngestionResult:
    frame: pd.DataFrame
    warnings: list[dict[str, str]]
    options: IngestionOptions
    sheet: str | None = None


CSV_MIMES = {"text/csv", "text/plain", "application/csv", "application/vnd.ms-excel", "application/octet-stream", ""}
XLSX_MIMES = {"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "application/zip", "application/octet-stream", ""}
XLS_MIMES = {"application/vnd.ms-excel", "application/octet-stream", ""}


def parse_missing_tokens(raw: str | None) -> list[str]:
    if not raw:
        return []
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise HTTPException(422, detail={"code": "invalid_options", "message": "missing_tokens must be a JSON array."}) from exc
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise HTTPException(422, detail={"code": "invalid_options", "message": "missing_tokens must be a JSON array of strings."})
    return value[:100]


def _validate_mime(suffix: str, content_type: str | None) -> None:
    mime = (content_type or "").lower().split(";", 1)[0].strip()
    allowed = CSV_MIMES if suffix == "csv" else XLSX_MIMES if suffix == "xlsx" else XLS_MIMES
    if mime not in allowed:
        raise HTTPException(415, detail={"code": "mime_mismatch", "message": "The file content type does not match its extension."})


def _validate_signature(suffix: str, content: bytes) -> None:
    if not content:
        raise HTTPException(422, detail={"code": "empty_file", "message": "The uploaded file is empty."})
    if suffix == "xlsx":
        if not content.startswith(b"PK\x03\x04"):
            raise HTTPException(415, detail={"code": "signature_mismatch", "message": "The file is not a valid XLSX workbook."})
        try:
            with zipfile.ZipFile(io.BytesIO(content)) as archive:
                files = archive.infolist()
                expanded = sum(item.file_size for item in files)
                compressed = max(1, sum(item.compress_size for item in files))
                if expanded > settings.max_uncompressed_mb * 1024 * 1024 or expanded / compressed > 100:
                    raise HTTPException(413, detail={"code": "unsafe_workbook", "message": "The workbook expands beyond the configured safety limit."})
                if "[Content_Types].xml" not in archive.namelist():
                    raise HTTPException(415, detail={"code": "signature_mismatch", "message": "The XLSX package is incomplete."})
        except zipfile.BadZipFile as exc:
            raise HTTPException(415, detail={"code": "signature_mismatch", "message": "The workbook package is corrupted."}) from exc
    elif suffix == "xls" and not content.startswith(bytes.fromhex("D0CF11E0A1B11AE1")):
        raise HTTPException(415, detail={"code": "signature_mismatch", "message": "The file is not a valid XLS workbook."})
    elif suffix == "csv":
        head = content[:4096]
        if b"\x00" in head:
            raise HTTPException(415, detail={"code": "binary_file", "message": "The CSV appears to contain binary data."})


def _decode_csv(content: bytes, requested: str | None) -> tuple[str, str, bool]:
    encodings = [requested] if requested else ["utf-8-sig", "utf-8", "cp1252", "latin-1"]
    for index, encoding in enumerate(filter(None, encodings)):
        try:
            return content.decode(encoding, errors="strict"), encoding, index > 0
        except (UnicodeDecodeError, LookupError):
            continue
    raise HTTPException(422, detail={"code": "encoding_error", "message": "The CSV encoding could not be detected safely."})


def _unique_columns(columns: list[Any]) -> tuple[list[str], list[str]]:
    seen: dict[str, int] = {}
    result: list[str] = []
    duplicates: list[str] = []
    for raw in columns:
        name = str(raw).strip() or "Unnamed"
        count = seen.get(name, 0)
        if count:
            duplicates.append(name)
        result.append(name if count == 0 else f"{name}_{count + 1}")
        seen[name] = count + 1
    return result, duplicates


def read_upload(filename: str, content_type: str | None, content: bytes, options: IngestionOptions) -> IngestionResult:
    suffix = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""
    if suffix not in {"csv", "xlsx", "xls"}:
        raise HTTPException(415, detail={"code": "unsupported_format", "message": "Use a CSV, XLSX, or XLS file."})
    _validate_mime(suffix, content_type)
    _validate_signature(suffix, content)
    warnings: list[dict[str, str]] = []
    try:
        if suffix == "csv":
            text, encoding, used_fallback = _decode_csv(content, options.encoding)
            options.encoding = encoding
            if used_fallback:
                warnings.append({"severity": "info", "title": "Encoding fallback used", "detail": f"The CSV was decoded as {encoding}.", "code": "encoding_fallback"})
            if options.delimiter is None:
                try:
                    options.delimiter = csv.Sniffer().sniff(text[:8192], delimiters=",;\t|").delimiter
                except csv.Error:
                    options.delimiter = ","
                    warnings.append({"severity": "info", "title": "Delimiter fallback used", "detail": "Comma was used because the delimiter could not be detected confidently.", "code": "delimiter_fallback"})
            raw_header = next(csv.reader(io.StringIO(text), delimiter=options.delimiter), []) if options.header_row == 0 else []
            frame = pd.read_csv(
                io.StringIO(text), sep=options.delimiter, decimal=options.decimal,
                thousands=options.thousands, header=options.header_row,
                na_values=options.missing_tokens or None, keep_default_na=True,
            )
            original_columns = raw_header or list(frame.columns)
        else:
            engine = "openpyxl" if suffix == "xlsx" else "xlrd"
            workbook = pd.ExcelFile(io.BytesIO(content), engine=engine)
            if not workbook.sheet_names:
                raise HTTPException(422, detail={"code": "empty_workbook", "message": "The workbook contains no sheets."})
            selected: str | int = options.sheet if options.sheet is not None else workbook.sheet_names[0]
            if isinstance(selected, str) and selected not in workbook.sheet_names:
                raise HTTPException(422, detail={"code": "sheet_not_found", "message": "The selected Excel sheet does not exist."})
            raw_rows = pd.read_excel(workbook, sheet_name=selected, header=None, nrows=options.header_row + 1)
            original_columns = list(raw_rows.iloc[options.header_row]) if len(raw_rows) > options.header_row else []
            frame = pd.read_excel(workbook, sheet_name=selected, header=options.header_row, na_values=options.missing_tokens or None)
            options.sheet = selected
            if suffix == "xlsx":
                inspection = load_workbook(io.BytesIO(content), read_only=False, data_only=False)
                inspected_sheet = inspection[str(selected)] if isinstance(selected, str) else inspection.worksheets[int(selected)]
                merged_count = len(inspected_sheet.merged_cells.ranges)
                if merged_count:
                    warnings.append({"severity": "warning", "title": "Merged cells detected", "detail": f"The selected sheet contains {merged_count} merged ranges; only the top-left value is read.", "code": "merged_cells"})
                formula_count = 0
                for row in inspected_sheet.iter_rows(min_row=options.header_row + 2, max_row=min(inspected_sheet.max_row, options.header_row + settings.preview_rows + 1), max_col=min(inspected_sheet.max_column, settings.max_columns)):
                    formula_count += sum(1 for cell in row if cell.data_type == "f")
                if formula_count:
                    warnings.append({"severity": "info", "title": "Formula cells detected", "detail": f"At least {formula_count} formulas occur in the preview range; cached formula values are parser-dependent.", "code": "formula_cells"})
                inspection.close()
        if frame.empty or len(frame.columns) == 0:
            raise HTTPException(422, detail={"code": "empty_table", "message": "No valid table was found."})
        if len(frame) > settings.max_rows:
            raise HTTPException(413, detail={"code": "row_limit", "message": f"Maximum {settings.max_rows:,} rows."})
        if len(frame.columns) > settings.max_columns:
            raise HTTPException(413, detail={"code": "column_limit", "message": f"Maximum {settings.max_columns} columns."})
        columns, duplicates = _unique_columns(original_columns)
        if len(columns) != len(frame.columns):
            columns, duplicates = _unique_columns(list(frame.columns))
        frame.columns = columns
        if duplicates:
            warnings.append({"severity": "warning", "title": "Duplicate column names renamed", "detail": f"Duplicate names were made unique: {', '.join(sorted(set(duplicates))[:5])}.", "code": "duplicate_columns"})
        return IngestionResult(frame=frame, warnings=warnings, options=options, sheet=str(options.sheet) if options.sheet is not None else None)
    except HTTPException:
        raise
    except ImportError as exc:
        raise HTTPException(500, detail={"code": "parser_dependency", "message": "The required workbook parser is not installed."}) from exc
    except (UnicodeDecodeError, ValueError, TypeError, pd.errors.ParserError, zipfile.BadZipFile) as exc:
        message = "The file could not be parsed as a valid table. It may be corrupted, password-protected, or use an unsupported structure."
        raise HTTPException(422, detail={"code": "parser_error", "message": message}) from exc
