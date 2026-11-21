import io
import json
import zipfile
from datetime import UTC, datetime, timedelta

import pandas as pd
import pytest
from anyio import run
from httpx2 import ASGITransport, AsyncClient
from openpyxl import Workbook

import app.main as main
from app.storage import SessionStore


class ApiClient:
    def request(self, method: str, url: str, **kwargs):
        async def send():
            transport = ASGITransport(app=main.app)
            async with AsyncClient(transport=transport, base_url="http://testserver") as client:
                return await client.request(method, url, **kwargs)

        return run(send)

    def get(self, url: str, **kwargs):
        return self.request("GET", url, **kwargs)

    def post(self, url: str, **kwargs):
        return self.request("POST", url, **kwargs)

    def put(self, url: str, **kwargs):
        return self.request("PUT", url, **kwargs)

    def delete(self, url: str, **kwargs):
        return self.request("DELETE", url, **kwargs)


@pytest.fixture()
def client(tmp_path, monkeypatch):
    test_store = SessionStore(tmp_path / "sessions")
    monkeypatch.setattr(main, "store", test_store)
    yield ApiClient(), test_store


def upload_csv(client, content=b"value,group\n1,A\n2,A\n3,B\n100,B\n"):
    return client.post("/api/v1/uploads/preview", files={"file": ("sample.csv", content, "text/csv")})


def test_health_has_typed_envelope_and_request_id(client):
    test_client, _ = client
    response = test_client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["success"] is True
    assert response.json()["data"]["version"] == "1.1.0"
    assert response.headers["X-Request-ID"] == response.json()["requestId"]


def test_csv_upload_and_analysis_use_real_rows(client):
    test_client, _ = client
    response = upload_csv(test_client)
    assert response.status_code == 200
    profile = response.json()["data"]
    assert profile["rows"] == 4
    analysis = test_client.post(f"/api/v1/sessions/{profile['sessionId']}/analysis", json={})
    assert analysis.status_code == 200
    assert analysis.json()["data"]["profile"]["rows"] == 4
    assert analysis.json()["data"]["distributions"][0]["valid_n"] == 4


FILTER_CSV = b"score,region\n1,North\n2,North\n3,South\n4,South\n50,South\n,North\n"


def test_filters_restrict_every_statistic_and_reprofile_the_rows(client):
    test_client, _ = client
    profile = upload_csv(test_client, FILTER_CSV).json()["data"]
    url = f"/api/v1/sessions/{profile['sessionId']}/analysis"
    response = test_client.post(url, json={"filters": [{"column": "region", "operator": "eq", "value": "South"}]})
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["filter"] == {
        "conditions": [{"column": "region", "operator": "eq", "value": "South", "values": []}],
        "rowsBefore": 6, "rowsAfter": 3,
    }
    assert data["profile"]["rows"] == 3
    score = next(c for c in data["profile"]["columnsProfile"] if c["name"] == "score")
    assert score["mean"] == pytest.approx(19.0)
    assert next(i for i in data["intervals"] if i["column"] == "score")["n"] == 3
    # Options describe the unfiltered data so the analyst can change the filter.
    region = next(o for o in data["filterOptions"] if o["column"] == "region")
    assert region["values"] == ["North", "South"]

    for kind in ("pdf", "docx"):
        report = test_client.post(f"/api/v1/sessions/{profile['sessionId']}/reports/{kind}", json={})
        assert report.status_code == 200 and len(report.content) > 1000

    unfiltered = test_client.post(url, json={}).json()["data"]
    assert unfiltered["filter"] is None
    assert unfiltered["profile"]["rows"] == 6


@pytest.mark.parametrize(("filters", "code"), [
    ([{"column": "nope", "operator": "eq", "value": "x"}], "invalid_filter"),
    ([{"column": "region", "operator": "gt", "value": 1}], "invalid_filter"),
    ([{"column": "region", "operator": "eq", "value": "West"}], "empty_filter"),
])
def test_unusable_filters_return_a_clear_422(client, filters, code):
    test_client, _ = client
    profile = upload_csv(test_client, FILTER_CSV).json()["data"]
    response = test_client.post(f"/api/v1/sessions/{profile['sessionId']}/analysis", json={"filters": filters})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == code


COMPARE_ROWS = [(1, "a"), (2, "a"), (3, "a"), (2, "a"), (8, "b"), (9, "b"), (7, "b"), (10, "b"), (4, "c"), (5, "c"), (6, "c")]
COMPARE_CSV = ("score,team\n" + "".join(f"{v},{t}\n" for v, t in COMPARE_ROWS)).encode()


def test_group_comparisons_run_through_the_api_and_reports(client):
    test_client, _ = client
    sid = upload_csv(test_client, COMPARE_CSV).json()["data"]["sessionId"]
    response = test_client.post(f"/api/v1/sessions/{sid}/analysis", json={
        "comparisons": [{"outcome": "score", "group": "team"}, {"outcome": "team", "group": "score"}],
    })
    assert response.status_code == 200
    data = response.json()["data"]
    ok, bad = data["comparisons"]
    assert ok["status"] == "ok" and ok["method"] in {"welch_anova", "kruskal"}
    assert [g["label"] for g in ok["groups"]] == ["a", "b", "c"] and len(ok["posthoc"]) == 3
    assert bad["status"] == "error" and "must be numeric" in bad["message"]
    assert data["multipleTesting"] == {"method": "holm", "tests": 1}
    for kind in ("pdf", "docx"):
        report = test_client.post(f"/api/v1/sessions/{sid}/reports/{kind}", json={})
        assert report.status_code == 200


def test_session_uses_safe_json_storage(client):
    test_client, test_store = client
    profile = upload_csv(test_client).json()["data"]
    folder = test_store.root / profile["sessionId"]
    assert (folder / "data.json.gz").is_file()
    assert not (folder / "data.pkl").exists()
    restored = test_store.get_frame(profile["sessionId"])
    assert restored["value"].tolist() == [1, 2, 3, 100]


def test_encoded_path_traversal_is_rejected_without_deleting_storage(client):
    test_client, test_store = client
    assert test_client.delete("/api/v1/sessions/%2E").status_code == 404
    assert test_client.delete("/api/v1/sessions/%2E%2E").status_code == 404
    assert test_store.root.is_dir()
    assert test_store.root.parent.is_dir()


def test_expired_session_is_deleted_and_returns_410(client):
    test_client, test_store = client
    profile = upload_csv(test_client).json()["data"]
    metadata_path = test_store.root / profile["sessionId"] / "session.json"
    metadata = json.loads(metadata_path.read_text())
    metadata["expires_at"] = (datetime.now(UTC) - timedelta(seconds=1)).isoformat()
    metadata_path.write_text(json.dumps(metadata))
    response = test_client.get(f"/api/v1/sessions/{profile['sessionId']}")
    assert response.status_code == 410
    assert not metadata_path.parent.exists()


def test_mime_mismatch_is_rejected(client):
    test_client, _ = client
    response = test_client.post("/api/v1/uploads/preview", files={"file": ("sample.csv", b"a\n1\n", "application/x-msdownload")})
    assert response.status_code == 415
    assert response.json()["error"]["code"] == "mime_mismatch"


def test_latin1_csv_uses_documented_fallback(client):
    test_client, _ = client
    response = test_client.post("/api/v1/uploads/preview", files={"file": ("sample.csv", "name\nAndré\n".encode("latin-1"), "text/csv")})
    assert response.status_code == 200
    assert response.json()["data"]["parsingOptions"]["encoding"] == "cp1252"


def test_xlsx_signature_and_sheet_parsing(client):
    test_client, _ = client
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        pd.DataFrame({"score": [1, 2, 3]}).to_excel(writer, sheet_name="Scores", index=False)
    response = test_client.post("/api/v1/uploads/preview", files={"file": ("sample.xlsx", buffer.getvalue(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")}, data={"sheet": "Scores"})
    assert response.status_code == 200
    assert response.json()["data"]["sheet"] == "Scores"


def test_xlsx_duplicate_headers_are_preserved_and_renamed(client):
    test_client, _ = client
    workbook = Workbook(); sheet = workbook.active
    sheet.append(["score", "score"]); sheet.append([1, 2]); sheet.append([3, 4])
    buffer = io.BytesIO(); workbook.save(buffer)
    response = test_client.post("/api/v1/uploads/preview", files={"file": ("duplicate.xlsx", buffer.getvalue(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")})
    assert response.status_code == 200
    profile = response.json()["data"]
    assert [item["name"] for item in profile["columnsProfile"]] == ["score", "score_2"]
    assert "duplicate_columns" in {item["code"] for item in profile["warnings"]}


def test_schema_override_changes_eligible_analysis_columns(client):
    test_client, _ = client
    profile = upload_csv(test_client).json()["data"]
    updated = test_client.put(f"/api/v1/sessions/{profile['sessionId']}/schema", json={"overrides": {"value": "Identifier"}, "excluded": []})
    assert updated.status_code == 200
    analysis = test_client.post(f"/api/v1/sessions/{profile['sessionId']}/analysis", json={}).json()["data"]
    assert "value" not in analysis["correlation"]["columns"]
    assert all(item["column"] != "value" for item in analysis["normality"])


def test_schema_updates_merge_with_previous_overrides(client):
    test_client, _ = client
    content = b"x,y\n1,10\n2,20\n3,30\n"
    profile = upload_csv(test_client, content).json()["data"]
    session_id = profile["sessionId"]
    test_client.put(f"/api/v1/sessions/{session_id}/schema", json={"overrides": {"x": "Identifier"}, "excluded": []})
    updated = test_client.put(f"/api/v1/sessions/{session_id}/schema", json={"overrides": {"y": "Categorical"}, "excluded": []})
    types = {item["name"]: item["type"] for item in updated.json()["data"]["columnsProfile"]}
    assert types == {"x": "Identifier", "y": "Categorical"}


def test_random_seed_outside_numpy_range_returns_422(client):
    test_client, _ = client
    profile = upload_csv(test_client).json()["data"]
    response = test_client.post(f"/api/v1/sessions/{profile['sessionId']}/analysis", json={"randomSeed": -1})
    assert response.status_code == 422


def test_upload_content_length_is_rejected_before_multipart_parsing(client):
    test_client, _ = client
    response = test_client.post(
        "/api/v1/uploads/preview",
        content=b"not multipart",
        headers={"content-type": "multipart/form-data; boundary=x", "content-length": str(27 * 1024 * 1024)},
    )
    assert response.status_code == 413
    assert response.json()["error"]["code"] == "request_too_large"


def test_listwise_strategy_is_used_across_analysis_outputs(client):
    test_client, _ = client
    content = b"x,y,group\n1,10,A\n2,,B\n,30,C\n4,40,D\n"
    profile = upload_csv(test_client, content).json()["data"]
    result = test_client.post(
        f"/api/v1/sessions/{profile['sessionId']}/analysis",
        json={"missingStrategy": "listwise"},
    ).json()["data"]
    assert result["correlation"]["sample_sizes"][0][1] == 2
    assert {item["valid_n"] for item in result["normality"]} == {2}
    assert {item["valid_n"] for item in result["distributions"]} == {2}
    assert sum(item["value"] for item in result["categoricalDistributions"][0]["values"]) == 2


def test_top_categories_can_exceed_initial_profile_limit(client):
    test_client, _ = client
    rows = "\n".join(f"{index % 2},{index % 3},category-{index:02d}" for index in range(25))
    profile = upload_csv(test_client, f"x,y,group\n{rows}\n".encode()).json()["data"]
    test_client.put(
        f"/api/v1/sessions/{profile['sessionId']}/schema",
        json={"overrides": {"group": "Categorical"}, "excluded": []},
    )
    result = test_client.post(
        f"/api/v1/sessions/{profile['sessionId']}/analysis",
        json={"topCategories": 25},
    ).json()["data"]
    group = next(item for item in result["categoricalDistributions"] if item["column"] == "group")
    assert len(group["values"]) == 25


def test_configured_reports_are_downloadable(client):
    test_client, test_store = client
    profile = upload_csv(test_client).json()["data"]
    body = {"report": {"title": "Verified report", "includedSections": ["metadata", "descriptive", "limitations"]}}
    pdf = test_client.post(f"/api/v1/sessions/{profile['sessionId']}/reports/pdf", json=body)
    docx = test_client.post(f"/api/v1/sessions/{profile['sessionId']}/reports/docx", json=body)
    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF")
    assert docx.status_code == 200 and docx.content.startswith(b"PK")
    assert test_store.get_metadata(profile["sessionId"])["analysis"] is not None


def test_report_reuses_canonical_analysis(client):
    test_client, test_store = client
    profile = upload_csv(test_client).json()["data"]
    test_client.post(f"/api/v1/sessions/{profile['sessionId']}/analysis", json={"correlationMethod": "spearman"})
    test_client.post(f"/api/v1/sessions/{profile['sessionId']}/reports/pdf", json={})
    assert test_store.get_metadata(profile["sessionId"])["analysis"]["config"]["correlationMethod"] == "spearman"


def test_reports_embed_selected_charts(client):
    test_client, _ = client
    profile = upload_csv(test_client).json()["data"]
    body = {"report": {"title": "Chart report", "includedSections": ["charts"]}}
    pdf = test_client.post(f"/api/v1/sessions/{profile['sessionId']}/reports/pdf", json=body)
    docx = test_client.post(f"/api/v1/sessions/{profile['sessionId']}/reports/docx", json=body)
    assert pdf.content.startswith(b"%PDF")
    with zipfile.ZipFile(io.BytesIO(docx.content)) as document:
        assert any(name.startswith("word/media/") for name in document.namelist())


def test_analysis_returns_all_type_aware_chart_payloads(client):
    test_client, _ = client
    content = b"x,y,group,date\n1,2,A,2025-01-01\n2,4,A,2025-02-01\n3,6,B,2025-03-01\n4,8,B,2025-04-01\n"
    profile = upload_csv(test_client, content).json()["data"]
    result = test_client.post(f"/api/v1/sessions/{profile['sessionId']}/analysis", json={}).json()["data"]
    assert result["categoricalDistributions"][0]["column"] == "group"
    assert result["datetimeDistributions"][0]["column"] == "date"
    assert result["scatter"]["points"]


def test_openapi_exposes_typed_analysis_contract(client):
    test_client, _ = client
    schema = test_client.get("/openapi.json").json()
    assert not {
        "/api/v1/sessions",
        "/api/v1/sessions/{session_id}/profile",
        "/api/v1/sessions/{session_id}/normality",
        "/api/v1/sessions/{session_id}/correlation",
    } & schema["paths"].keys()
    response_schema = schema["paths"]["/api/v1/sessions/{session_id}/analysis"]["post"]["responses"]["200"]["content"]["application/json"]["schema"]
    assert "ApiEnvelope_AnalysisResult_" in response_schema["$ref"]
    components = schema["components"]["schemas"]
    assert "warnings" not in components["ApiEnvelope_AnalysisResult_"]["properties"]
    assert "analysis" not in components["ReportRequest"]["properties"]
    assert "preparedFor" not in components["ReportConfig"]["properties"]
    assert not {"range", "coefficientVariation", "lowerOutliers", "upperOutliers"} & components["ColumnProfile"]["properties"].keys()
    assert not {"emptyRows", "emptyColumns"} & components["DatasetProfile"]["properties"].keys()


XT_ROWS = [("a", "x")] * 12 + [("a", "y")] * 4 + [("b", "x")] * 5 + [("b", "y")] * 14 + [("c", "x")] * 9 + [("c", "y")] * 8
XT_CSV = ("team,choice,score\n" + "".join(f"{t},{c},{i % 7}\n" for i, (t, c) in enumerate(XT_ROWS))).encode()


def test_crosstabs_share_the_p_value_family_with_comparisons(client):
    test_client, _ = client
    sid = upload_csv(test_client, XT_CSV).json()["data"]["sessionId"]
    response = test_client.post(f"/api/v1/sessions/{sid}/analysis", json={
        "crosstabs": [{"row": "team", "column": "choice"}],
        "comparisons": [{"outcome": "score", "group": "team"}],
    })
    assert response.status_code == 200
    data = response.json()["data"]
    table = data["crosstabs"][0]
    assert table["status"] == "ok" and table["method"] == "chi_square"
    assert table["counts"] == [[12, 4], [5, 14], [9, 8]]
    assert data["multipleTesting"] == {"method": "holm", "tests": 2}
    assert table["pAdjusted"] is not None and data["comparisons"][0]["pAdjusted"] is not None
    for kind in ("pdf", "docx"):
        assert test_client.post(f"/api/v1/sessions/{sid}/reports/{kind}", json={}).status_code == 200


def test_regressions_run_through_the_api_and_reports(client):
    test_client, _ = client
    rows = [(i, 2 * i + (i % 3), "a" if i % 2 else "b") for i in range(30)]
    csv = ("x,y,g\n" + "".join(f"{x},{y},{g}\n" for x, y, g in rows)).encode()
    sid = upload_csv(test_client, csv).json()["data"]["sessionId"]
    response = test_client.post(f"/api/v1/sessions/{sid}/analysis", json={"regressions": [{"outcome": "y", "predictors": ["x", "g"]}]})
    assert response.status_code == 200
    model = response.json()["data"]["regressions"][0]
    assert model["status"] == "ok" and model["n"] == 30
    assert [t["term"] for t in model["terms"]] == ["(Intercept)", "x", "g = b"]
    assert model["references"] == {"g": "a"}
    assert model["rSquared"] > 0.99
    for kind in ("pdf", "docx"):
        assert test_client.post(f"/api/v1/sessions/{sid}/reports/{kind}", json={}).status_code == 200
