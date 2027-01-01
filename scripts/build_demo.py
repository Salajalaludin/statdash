"""Write the data, reports, scripts, and license texts used by the static demo.

Everything is produced by the real API, running in process, from one synthetic CSV file.
Requires backend/requirements-dev.txt and frontend/node_modules.

Usage: python scripts/build_demo.py frontend/dist-demo
"""

import argparse
import asyncio
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from httpx2 import ASGITransport, AsyncClient  # noqa: E402

import app.main as api  # noqa: E402
from app.storage import SessionStore  # noqa: E402

CSV_NAME = "retail_performance.csv"
CONFIG = {
    "comparisons": [{"outcome": "Revenue", "group": "Store"}, {"outcome": "Revenue", "group": "Returned"}],
    "crosstabs": [{"row": "Category", "column": "Returned"}],
    "regressions": [{"outcome": "Revenue", "predictors": ["Units Sold", "Category"]}],
}
# Matches the defaults that Report builder shows.
REPORT = {"title": f"{CSV_NAME} — Statistical Profile", "subtitle": "Exploratory data quality and statistical analysis"}


async def build_files() -> dict[str, bytes]:
    csv = api.demo_frame().to_csv(index=False, lineterminator="\n").encode()
    files = {CSV_NAME: csv}
    async with AsyncClient(transport=ASGITransport(app=api.app), base_url="http://demo") as client:
        async def call(method: str, url: str, **kwargs):
            response = await client.request(method, url, **kwargs)
            response.raise_for_status()
            return response

        upload = await call("POST", "/api/v1/uploads/preview", files={"file": (CSV_NAME, csv, "text/csv")})
        session = f"/api/v1/sessions/{upload.json()['data']['sessionId']}"
        # One folder per correlation method, so the downloads always match the screen.
        for method in ("pearson", "spearman"):
            analysis = (await call("POST", f"{session}/analysis", json={**CONFIG, "correlationMethod": method})).json()["data"]
            failed = [item for key in CONFIG for item in analysis[key] if item["status"] != "ok"]
            if failed:
                raise RuntimeError(f"Demo analyses did not run: {failed}")
            files[f"{method}/analysis.json"] = json.dumps(analysis, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()
            for kind in ("pdf", "docx"):
                files[f"{method}/statdash-report.{kind}"] = (await call("POST", f"{session}/reports/{kind}", json={"report": REPORT})).content
            for language, name in (("python", "statdash_analysis.py"), ("r", "statdash_analysis.R")):
                files[f"{method}/{name}"] = (await call("GET", f"{session}/script", params={"language": language})).content
    return files


def license_texts() -> str:
    """The project license plus the license of every package bundled into the compiled frontend."""
    parts = [("StatDash (AGPL-3.0-only)", ROOT / "LICENSE")]
    lock = json.loads((ROOT / "frontend/package-lock.json").read_text(encoding="utf-8"))
    for path, package in sorted(lock["packages"].items()):
        if not path or package.get("dev") or package.get("devOptional"):
            continue
        found = sorted((ROOT / "frontend" / path).glob("LICENSE*"))
        if not found:
            raise FileNotFoundError(f"No license file for {path}. Run npm ci in frontend first.")
        name = path.rsplit("node_modules/", 1)[-1]
        parts.append((f"{name} {package['version']} ({package['license']})", found[0]))
    return "\n\n".join(f"{'=' * 78}\n{title}\n{'=' * 78}\n\n{file.read_text(encoding='utf-8').strip()}" for title, file in parts) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("site", type=Path, help="folder that contains the built demo frontend")
    site = parser.parse_args().site
    with tempfile.TemporaryDirectory() as sessions:
        api.store = SessionStore(Path(sessions))
        files = asyncio.run(build_files())
    for name, content in files.items():
        target = site / "demo" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    (site / "licenses.txt").write_text(license_texts(), encoding="utf-8", newline="\n")
    print(f"Wrote {len(files)} demo files ({sum(map(len, files.values())):,} bytes) and licenses.txt to {site}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
