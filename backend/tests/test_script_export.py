import json
import shutil
import subprocess
import sys

import numpy as np
import pytest

from app.script_export import NoSourceFile, script_config, to_r
from tests.test_api import client, upload_csv  # noqa: F401  (fixture reuse)


def fixture_csv() -> bytes:
    rng = np.random.default_rng(7)
    lines = ["hours;score;team;member;region"]
    for i in range(90):
        team = ["red", "blue", "green"][i % 3]
        hours = round(float(rng.normal(20, 4)), 2)
        score = round(40 + 1.8 * hours + {"red": 0, "blue": 6, "green": -3}[team] + float(rng.normal(0, 5)), 2)
        member = "true" if rng.random() < 0.4 else "false"
        region = ["North", "South"][int(rng.random() < 0.5)]
        lines.append(f"{'' if i == 5 else hours};{score};{team};{member};{region}")
    return ("\n".join(lines) + "\n").encode()


CONFIG = {
    "filters": [{"column": "hours", "operator": "gte", "value": 12}],
    "comparisons": [{"outcome": "score", "group": "team"}, {"outcome": "score", "group": "member", "method": "parametric"}],
    "crosstabs": [{"row": "team", "column": "region"}, {"row": "nope", "column": "region"}],
    "regressions": [{"outcome": "score", "predictors": ["hours", "team"]}],
}


@pytest.fixture()
def exported(client, tmp_path):  # noqa: F811
    test_client, _ = client
    content = fixture_csv()
    sid = upload_csv_named(test_client, content)
    analysis = test_client.post(f"/api/v1/sessions/{sid}/analysis", json=CONFIG).json()["data"]
    (tmp_path / "study.csv").write_bytes(content)
    return test_client, sid, analysis, tmp_path


def upload_csv_named(test_client, content):
    response = test_client.post("/api/v1/uploads/preview", files={"file": ("study.csv", content, "text/csv")})
    assert response.status_code == 200
    return response.json()["data"]["sessionId"]


def test_generated_python_script_reproduces_the_api_numbers(exported):
    test_client, sid, analysis, folder = exported
    response = test_client.get(f"/api/v1/sessions/{sid}/script", params={"language": "python"})
    assert response.status_code == 200
    assert 'filename="statdash_analysis.py"' in response.headers["content-disposition"]
    script = folder / "statdash_analysis.py"
    script.write_text(response.text, encoding="utf-8")
    run = subprocess.run([sys.executable, str(script), "study.csv", "--json", "out.json"], cwd=folder, capture_output=True, text=True, timeout=120)
    assert run.returncode == 0, run.stderr
    out = json.loads((folder / "out.json").read_text(encoding="utf-8"))

    assert out["rowsRead"] == analysis["filter"]["rowsBefore"]
    assert out["rowsAnalysed"] == analysis["filter"]["rowsAfter"]
    api_intervals = {item["column"]: item for item in analysis["intervals"]}
    for item in out["intervals"]:
        ref = api_intervals[item["column"]]
        for key in ("n", "mean", "meanLower", "meanUpper", "median", "medianLower", "medianUpper"):
            assert item[key] == pytest.approx(ref[key]), (item["column"], key)
    api_normality = {item["column"]: item for item in analysis["normality"] if item["eligible"]}
    assert {item["column"] for item in out["normality"]} == set(api_normality)
    for item in out["normality"]:
        assert item["statistic"] == pytest.approx(api_normality[item["column"]]["statistic"])
        assert item["p_value"] == pytest.approx(api_normality[item["column"]]["p_value"])
    assert out["correlation"]["columns"] == analysis["correlation"]["columns"]
    assert np.allclose(np.array(out["correlation"]["coefficients"], dtype=float), np.array(analysis["correlation"]["coefficients"], dtype=float), equal_nan=True)

    for mine, ref in zip(out["comparisons"], analysis["comparisons"], strict=True):
        assert mine["test"] == ref["methodLabel"]
        assert mine["statistic"] == pytest.approx(ref["statistic"])
        assert mine["pValue"] == pytest.approx(ref["pValue"])
        assert mine["pAdjusted"] == pytest.approx(ref["pAdjusted"])
        assert mine["effect"]["value"] == pytest.approx(ref["effect"]["value"])
    ok_tables = [item for item in analysis["crosstabs"] if item["status"] == "ok"]
    assert len(out["crosstabs"]) == len(ok_tables) == 1  # the failed table is not exported
    assert out["crosstabs"][0]["pValue"] == pytest.approx(ok_tables[0]["pValue"])
    assert out["crosstabs"][0]["pAdjusted"] == pytest.approx(ok_tables[0]["pAdjusted"])
    assert out["crosstabs"][0]["cramersV"] == pytest.approx(ok_tables[0]["effect"]["value"])
    model, ref = out["regressions"][0], analysis["regressions"][0]
    assert model["n"] == ref["n"] and model["rSquared"] == pytest.approx(ref["rSquared"])
    for mine, theirs in zip(model["terms"], ref["terms"], strict=True):
        assert mine["term"] == theirs["term"]
        for key in ("estimate", "se", "pValue", "lower", "upper"):
            assert mine[key] == pytest.approx(theirs[key])


@pytest.mark.skipif(shutil.which("Rscript") is None, reason="R is not installed")
def test_generated_r_script_matches_the_api_with_base_r(exported):
    test_client, sid, analysis, folder = exported
    response = test_client.get(f"/api/v1/sessions/{sid}/script", params={"language": "r"})
    assert response.status_code == 200
    (folder / "statdash_analysis.R").write_text(response.text, encoding="utf-8")
    run = subprocess.run(["Rscript", "statdash_analysis.R", "study.csv", "--results", "out.tsv"], cwd=folder, capture_output=True, text=True, timeout=180)
    assert run.returncode == 0, run.stderr
    values = {}
    for line in (folder / "out.tsv").read_text(encoding="utf-8").splitlines():
        section, name, key, value = line.split("\t")
        values[(section, name, key)] = float(value)
    assert values[("rows", "data", "analysed")] == analysis["filter"]["rowsAfter"]
    for item in analysis["intervals"]:
        assert values[("interval", item["column"], "meanLower")] == pytest.approx(item["meanLower"])
    for item in analysis["normality"]:
        if item["eligible"]:
            assert values[("normality", item["column"], "p")] == pytest.approx(item["p_value"], rel=1e-4)
    for ref in analysis["comparisons"]:
        name = f"{ref['outcome']} by {ref['group']}"
        assert values[("comparison", name, "p")] == pytest.approx(ref["pValue"], rel=1e-6)
        assert values[("adjusted", name, "p")] == pytest.approx(ref["pAdjusted"], rel=1e-6)
    table = next(item for item in analysis["crosstabs"] if item["status"] == "ok")
    assert values[("crosstab", "team x region", "p")] == pytest.approx(table["pValue"], rel=1e-6)
    model = analysis["regressions"][0]
    assert values[("regression", "score", "r2")] == pytest.approx(model["rSquared"])
    def r_name(term: str) -> str:  # R names a treatment-coded level "<variable><level>"
        return term.replace(" = ", "") if " = " in term else term

    for term in model["terms"]:
        assert values[("regression", f"score {r_name(term['term'])}", "estimate")] == pytest.approx(term["estimate"])
        assert values[("regression", f"score {r_name(term['term'])}", "se")] == pytest.approx(term["se"])


def test_demo_sessions_have_no_script(client):  # noqa: F811
    test_client, _ = client
    sid = test_client.get("/api/v1/demo/retail").json()["data"]["profile"]["sessionId"]
    response = test_client.get(f"/api/v1/sessions/{sid}/script")
    assert response.status_code == 422 and response.json()["error"]["code"] == "no_source_file"


def test_script_config_keeps_only_analyses_that_ran():
    metadata = {"parsing_options": {"delimiter": ",", "encoding": "utf-8", "decimal": ".", "header_row": 0},
                "profile": {"filename": "a.csv", "columnsProfile": [{"name": "x", "type": "Numeric continuous"}]}}
    analysis = {"config": {"comparisons": [{}, {}]}, "comparisons": [
        {"outcome": "x", "group": "g", "method": "welch_t", "selection": "parametric", "status": "ok"},
        {"outcome": "x", "group": "h", "method": "auto", "status": "error"},
    ]}
    config = script_config(metadata, analysis)
    # The requested choice is exported, not the test that happened to run.
    assert config["settings"]["comparisons"] == [{"outcome": "x", "group": "g", "method": "parametric"}]
    assert config["types"] == {"x": "Numeric continuous"}
    with pytest.raises(NoSourceFile):
        script_config({**metadata, "parsing_options": {"source": "synthetic_demo"}}, analysis)


def test_r_literals_escape_strings_and_nest_lists():
    assert to_r({"a b": [1, None, True], 'q"': "x\\y"}) == 'list(\n  "a b" = list(1, NULL, TRUE),\n  "q\\"" = "x\\\\y"\n)'
    assert to_r([]) == "list()"
