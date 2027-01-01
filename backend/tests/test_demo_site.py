import asyncio
import json
import subprocess
import sys
from pathlib import Path

import pytest

import app.main as main
from app.storage import SessionStore
from tests.test_api import client  # noqa: F401  (fixture reuse)

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import build_demo  # noqa: E402


@pytest.fixture(scope="module")
def files(tmp_path_factory):
    original = main.store
    main.store = SessionStore(tmp_path_factory.mktemp("demo") / "sessions")
    try:
        return asyncio.run(build_demo.build_files())
    finally:
        main.store = original


def test_demo_data_matches_the_live_retail_demo(files, client):  # noqa: F811
    test_client, _ = client
    live = test_client.get("/api/v1/demo/retail").json()["data"]
    static = json.loads(files["pearson/analysis.json"])
    assert [(c["name"], c["type"]) for c in static["profile"]["columnsProfile"]] == [(c["name"], c["type"]) for c in live["profile"]["columnsProfile"]]
    assert static["profile"]["rows"] == live["profile"]["rows"]
    # Reading revenue back from CSV can change the last float digit, so compare within tolerance.
    assert len(static["correlation"]["relationships"]) == len(live["correlation"]["relationships"]) > 0
    for ours, theirs in zip(static["correlation"]["relationships"], live["correlation"]["relationships"]):
        assert (ours["left"], ours["right"], ours["n"]) == (theirs["left"], theirs["right"], theirs["n"])
        assert (ours["coefficient"], ours["p_value"]) == pytest.approx((theirs["coefficient"], theirs["p_value"]))


def test_demo_has_an_example_for_every_analysis_and_both_correlation_methods(files):
    for method in ("pearson", "spearman"):
        analysis = json.loads(files[f"{method}/analysis.json"])
        assert analysis["correlation"]["method"] == method
        assert analysis["comparisons"] and analysis["crosstabs"] and analysis["regressions"]
        assert files[f"{method}/statdash-report.pdf"].startswith(b"%PDF")
        assert files[f"{method}/statdash-report.docx"].startswith(b"PK")
        for script in ("statdash_analysis.py", "statdash_analysis.R"):
            assert '"correlationMethod"' in files[f"{method}/{script}"].decode() and f'"{method}"' in files[f"{method}/{script}"].decode()


def test_demo_python_script_runs_on_the_offered_csv(files, tmp_path):
    (tmp_path / "statdash_analysis.py").write_bytes(files["pearson/statdash_analysis.py"])
    (tmp_path / build_demo.CSV_NAME).write_bytes(files[build_demo.CSV_NAME])
    subprocess.run([sys.executable, "statdash_analysis.py", "--json", "out.json"], cwd=tmp_path, check=True, capture_output=True, timeout=120)
    assert (tmp_path / "out.json").stat().st_size > 0
