"""End-to-end smoke test for the running Docker Compose stack."""

from __future__ import annotations

import json
from pathlib import Path

import httpx2


ROOT = Path(__file__).resolve().parents[1]
BASE = "http://127.0.0.1:5173"


def main() -> None:
    with httpx2.Client(timeout=45) as client:
        frontend = client.get(f"{BASE}/")
        frontend.raise_for_status()
        assert '<div id="root"></div>' in frontend.text

        health = client.get(f"{BASE}/api/v1/health")
        health.raise_for_status()
        assert health.json()["data"]["version"] == "1.0.0"

        dataset = ROOT / "demo-data" / "retail_sample.csv"
        upload = client.post(
            f"{BASE}/api/v1/uploads/preview",
            files={"file": (dataset.name, dataset.read_bytes(), "text/csv")},
        )
        upload.raise_for_status()
        profile = upload.json()["data"]
        session_id = profile["sessionId"]
        try:
            analysis_response = client.post(
                f"{BASE}/api/v1/sessions/{session_id}/analysis",
                json={"correlationMethod": "spearman", "significanceLevel": 0.01},
            )
            analysis_response.raise_for_status()
            analysis = analysis_response.json()["data"]
            report_body = {
                "report": {
                    "title": "Docker validation",
                    "includedSections": ["metadata", "types", "charts", "limitations"],
                },
                "analysis": analysis["config"],
            }
            pdf = client.post(f"{BASE}/api/v1/sessions/{session_id}/reports/pdf", json=report_body)
            docx = client.post(f"{BASE}/api/v1/sessions/{session_id}/reports/docx", json=report_body)
            pdf.raise_for_status(); docx.raise_for_status()
            assert pdf.content.startswith(b"%PDF")
            assert docx.content.startswith(b"PK")
        finally:
            deleted = client.delete(f"{BASE}/api/v1/sessions/{session_id}")
            deleted.raise_for_status()

    print(json.dumps({
        "frontend": frontend.status_code,
        "api": health.json()["data"],
        "rows": profile["rows"],
        "numericCharts": len(analysis["distributions"]),
        "pdfBytes": len(pdf.content),
        "docxBytes": len(docx.content),
        "sessionDeleted": True,
    }))


if __name__ == "__main__":
    main()
