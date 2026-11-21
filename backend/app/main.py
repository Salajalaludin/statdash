import asyncio
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Literal

import numpy as np
import pandas as pd
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response

from .analysis import build_analysis
from .filters import FilterError, apply_filters, filter_options
from .script_export import NoSourceFile, render_script
from .config import settings
from .ingestion import IngestionOptions, parse_missing_tokens, read_upload
from .profiling import build_profile
from .reports import render_docx, render_pdf
from .schemas import AnalysisConfig, AnalysisResult, ApiEnvelope, DatasetProfile, ReportRequest, SchemaUpdate
from .storage import SessionExpiredError, store


async def cleanup_loop(stop: asyncio.Event) -> None:
    while not stop.is_set():
        try:
            await asyncio.wait_for(stop.wait(), timeout=settings.cleanup_interval_seconds)
        except TimeoutError:
            await asyncio.to_thread(store.cleanup)


@asynccontextmanager
async def lifespan(_: FastAPI):
    store.cleanup()
    stop = asyncio.Event()
    task = asyncio.create_task(cleanup_loop(stop))
    try:
        yield
    finally:
        stop.set()
        await task


app = FastAPI(title=settings.app_name, version=settings.app_version, description="Responsible statistical profiling for tabular data.", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=[origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()], allow_credentials=False, allow_methods=["GET", "POST", "PUT", "DELETE"], allow_headers=["Content-Type", "X-Request-ID"], expose_headers=["X-Request-ID"])

MAX_MULTIPART_OVERHEAD = 1024 * 1024


@app.middleware("http")
async def request_context(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    request.state.request_id = request_id
    if request.url.path == "/api/v1/uploads/preview":
        content_length = request.headers.get("content-length")
        try:
            request_bytes = int(content_length) if content_length is not None else None
        except ValueError:
            request_bytes = -1
        if request_bytes is not None and (request_bytes < 0 or request_bytes > settings.max_upload_mb * 1024 * 1024 + MAX_MULTIPART_OVERHEAD):
            return JSONResponse(
                status_code=413,
                content={"success": False, "requestId": request_id, "error": {"code": "request_too_large", "message": f"Maximum upload size is {settings.max_upload_mb} MB."}},
                headers={"X-Request-ID": request_id},
            )
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


def payload(request: Request, data) -> dict:
    return {"success": True, "requestId": request.state.request_id, "data": data}


@app.exception_handler(HTTPException)
async def http_error(request: Request, exc: HTTPException):
    detail = exc.detail if isinstance(exc.detail, dict) else {"code": "http_error", "message": str(exc.detail)}
    return JSONResponse(status_code=exc.status_code, content={"success": False, "requestId": getattr(request.state, "request_id", None), "error": detail})


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=422, content={"success": False, "requestId": getattr(request.state, "request_id", None), "error": {"code": "validation_error", "message": "The request configuration is invalid.", "fields": exc.errors()}})


@app.exception_handler(Exception)
async def unexpected_error(request: Request, _: Exception):
    return JSONResponse(status_code=500, content={"success": False, "requestId": getattr(request.state, "request_id", None), "error": {"code": "internal_error", "message": "An unexpected server error occurred. Use the request ID when contacting support."}})


def demo_frame(rows: int = 12480) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    stores = ["Central Square", "North Point", "Riverside", "West Market", "Harbor", "Old Town"]
    categories = ["Home", "Electronics", "Grocery", "Fashion", "Beauty", "Sports"]
    units = rng.negative_binomial(4, .28, rows) + 1
    revenue = np.clip(np.round(rng.lognormal(5.72, .72, rows), 2) + units * 7.5, 12.5, 4820)
    frame = pd.DataFrame({
        "Order ID": [f"ORD-{10482 + index}" for index in range(rows)],
        "Order Date": pd.Timestamp("2025-07-14") + pd.to_timedelta(rng.integers(0, 365, rows), unit="D"),
        "Store": rng.choice(stores, rows, p=[.22, .18, .17, .16, .14, .13]),
        "Category": rng.choice(categories, rows, p=[.23, .2, .18, .16, .13, .1]),
        "Revenue": revenue, "Units Sold": units,
        "Discount": rng.choice([0, .05, .1, .15, .2, .25, .3, .4, .5], rows, p=[.2, .1, .22, .18, .13, .07, .05, .03, .02]),
        "Returned": rng.random(rows) < .065,
    })
    frame.loc[rng.choice(rows, 42, replace=False), "Revenue"] = np.nan
    frame.loc[rng.choice(rows, 31, replace=False), "Discount"] = np.nan
    return frame


def get_session_data(session_id: str) -> tuple[pd.DataFrame, dict]:
    try:
        return store.get_frame(session_id), store.get_metadata(session_id)
    except SessionExpiredError as exc:
        raise HTTPException(410, detail={"code": "session_expired", "message": "The analysis session has expired and was deleted."}) from exc
    except KeyError as exc:
        raise HTTPException(404, detail={"code": "session_not_found", "message": "The session was not found."}) from exc


async def ingest(
    request: Request, file: UploadFile, delimiter: str | None, encoding: str | None,
    decimal: str, thousands: str | None, header_row: int, sheet: str | None, missing_tokens: str | None,
) -> dict:
    filename = Path(file.filename or "upload").name
    limit = settings.max_upload_mb * 1024 * 1024
    chunks: list[bytes] = []
    total = 0
    while chunk := await file.read(min(1024 * 1024, limit + 1 - total)):
        chunks.append(chunk)
        total += len(chunk)
        if total > limit:
            break
    await file.close()
    if total > limit:
        raise HTTPException(413, detail={"code": "file_too_large", "message": f"Maximum upload size is {settings.max_upload_mb} MB."})
    content = b"".join(chunks)
    if header_row < 0 or header_row > 100:
        raise HTTPException(422, detail={"code": "invalid_header", "message": "header_row must be between 0 and 100."})
    options = IngestionOptions(delimiter=delimiter or None, encoding=encoding or None, decimal=decimal, thousands=thousands or None, header_row=header_row, sheet=sheet or None, missing_tokens=parse_missing_tokens(missing_tokens))
    result = read_upload(filename, file.content_type, content, options)
    session_id = str(uuid.uuid4())
    profile = build_profile(result.frame, filename, session_id, ingestion_warnings=result.warnings, parsing_options=result.options.public(), sheet=result.sheet)
    store.save(session_id, result.frame, profile, parsing_options=result.options.public())
    return payload(request, profile)


@app.get("/api/v1/health", response_model=ApiEnvelope[dict[str, str]])
def health(request: Request):
    return payload(request, {"status": "ok", "version": settings.app_version})


@app.get("/api/v1/demo/retail", response_model=ApiEnvelope[AnalysisResult])
def retail_demo(request: Request):
    frame = demo_frame(); session_id = str(uuid.uuid4()); options = {"source": "synthetic_demo", "random_seed": 42}
    profile = build_profile(frame, "retail_performance.csv", session_id, parsing_options=options)
    store.save(session_id, frame, profile, parsing_options=options)
    analysis = run_analysis(frame, store.get_metadata(session_id), session_id, AnalysisConfig())
    store.update(session_id, analysis=analysis)
    return payload(request, analysis)


@app.post("/api/v1/uploads/preview", response_model=ApiEnvelope[DatasetProfile])
async def upload_preview(
    request: Request, file: UploadFile = File(...), delimiter: str | None = Form(None), encoding: str | None = Form(None),
    decimal: str = Form("."), thousands: str | None = Form(None), header_row: int = Form(0),
    sheet: str | None = Form(None), missing_tokens: str | None = Form(None),
):
    return await ingest(request, file, delimiter, encoding, decimal, thousands, header_row, sheet, missing_tokens)


@app.get("/api/v1/sessions/{session_id}", response_model=ApiEnvelope[dict[str, Any]])
def get_session(request: Request, session_id: str):
    _, metadata = get_session_data(session_id)
    public = {key: value for key, value in metadata.items() if key != "analysis"}
    return payload(request, public)


@app.delete("/api/v1/sessions/{session_id}", response_model=ApiEnvelope[dict[str, bool]])
def delete_session(request: Request, session_id: str):
    try:
        store.delete(session_id)
    except KeyError as exc:
        raise HTTPException(404, detail={"code": "session_not_found", "message": "The session was not found."}) from exc
    return payload(request, {"deleted": True})


@app.put("/api/v1/sessions/{session_id}/schema", response_model=ApiEnvelope[DatasetProfile])
def update_schema(request: Request, session_id: str, update: SchemaUpdate):
    frame, metadata = get_session_data(session_id)
    unknown = (set(update.overrides) | set(update.excluded)) - set(frame.columns)
    if unknown:
        raise HTTPException(422, detail={"code": "unknown_columns", "message": f"Unknown columns: {', '.join(sorted(unknown))}."})
    merged_overrides = {**metadata["schema_overrides"], **update.overrides}
    old_profile = metadata["profile"]
    ingestion_warnings = [warning for warning in old_profile["warnings"] if warning.get("code") in {"encoding_fallback", "delimiter_fallback", "duplicate_columns"}]
    profile = build_profile(frame, old_profile["filename"], session_id, overrides=merged_overrides, excluded=update.excluded, ingestion_warnings=ingestion_warnings, parsing_options=metadata["parsing_options"], sheet=old_profile.get("sheet"))
    profile["expiresAt"] = metadata["expires_at"]
    store.update(session_id, schema_overrides=merged_overrides, excluded_columns=update.excluded, profile=profile, analysis=None)
    return payload(request, profile)


def run_analysis(frame: pd.DataFrame, metadata: dict, session_id: str, config: AnalysisConfig) -> dict:
    """Apply row filters, re-profile the remaining rows when filtered, and build the canonical result."""
    merged_excluded = sorted(set(config.excludedColumns) | set(metadata["excluded_columns"]))
    effective = config.model_copy(update={"excludedColumns": merged_excluded})
    base_profile = metadata["profile"]
    type_map = {item["name"]: item["type"] for item in base_profile["columnsProfile"]}
    profile, analysed = base_profile, frame
    if effective.filters:
        try:
            analysed = apply_filters(frame, effective.filters, type_map)
        except FilterError as exc:
            raise HTTPException(422, detail={"code": "invalid_filter", "message": str(exc)}) from exc
        if analysed.empty:
            raise HTTPException(422, detail={"code": "empty_filter", "message": "The filters leave no rows to analyse. Loosen or remove a condition."})
        ingestion_warnings = [w for w in base_profile["warnings"] if w.get("code") in {"encoding_fallback", "delimiter_fallback", "duplicate_columns"}]
        profile = build_profile(analysed, base_profile["filename"], session_id, overrides=type_map, excluded=metadata["excluded_columns"], ingestion_warnings=ingestion_warnings, parsing_options=metadata["parsing_options"], sheet=base_profile.get("sheet"))
        profile["expiresAt"] = metadata["expires_at"]
    analysis = build_analysis(analysed, profile, effective)
    analysis["filter"] = {"conditions": [spec.model_dump() for spec in effective.filters], "rowsBefore": len(frame), "rowsAfter": len(analysed)} if effective.filters else None
    analysis["filterOptions"] = filter_options(frame, type_map, merged_excluded)
    return analysis


@app.post("/api/v1/sessions/{session_id}/analysis", response_model=ApiEnvelope[AnalysisResult])
def analysis_session(request: Request, session_id: str, config: AnalysisConfig):
    frame, metadata = get_session_data(session_id)
    analysis = run_analysis(frame, metadata, session_id, config)
    store.update(session_id, analysis=analysis)
    return payload(request, analysis)


def generate_report(session_id: str, kind: str, request_body: ReportRequest) -> Response:
    frame, metadata = get_session_data(session_id)
    analysis = metadata["analysis"]
    if analysis is None:
        analysis = run_analysis(frame, metadata, session_id, AnalysisConfig())
        store.update(session_id, analysis=analysis)
    data = render_pdf(analysis, request_body.report) if kind == "pdf" else render_docx(analysis, request_body.report)
    media = "application/pdf" if kind == "pdf" else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    return Response(data, media_type=media, headers={"Content-Disposition": f'attachment; filename="statdash-report.{kind}"'})


@app.get("/api/v1/sessions/{session_id}/script")
def analysis_script(session_id: str, language: Literal["python", "r"] = "python"):
    frame, metadata = get_session_data(session_id)
    analysis = metadata["analysis"]
    if analysis is None:
        analysis = run_analysis(frame, metadata, session_id, AnalysisConfig())
        store.update(session_id, analysis=analysis)
    try:
        filename, text = render_script(language, metadata, analysis)
    except NoSourceFile as exc:
        raise HTTPException(422, detail={"code": "no_source_file", "message": str(exc)}) from exc
    return Response(text, media_type="text/plain; charset=utf-8", headers={"Content-Disposition": f'attachment; filename="{filename}"'})


@app.post("/api/v1/sessions/{session_id}/reports/pdf")
def pdf_report(session_id: str, request_body: ReportRequest):
    return generate_report(session_id, "pdf", request_body)


@app.post("/api/v1/sessions/{session_id}/reports/docx")
def docx_report(session_id: str, request_body: ReportRequest):
    return generate_report(session_id, "docx", request_body)
