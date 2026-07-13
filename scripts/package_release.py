"""Validate and create a clean, reproducible StatDash source release archive."""

from __future__ import annotations

import argparse
import json
import re
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VERSION = "1.0.0"
REQUIRED = [
    "README.md", "CHANGELOG.md", "SECURITY.md", "SUPPORT.md", "LICENSE", "LICENSE-NOTICE.md",
    "THIRD_PARTY_LICENSES.md", "docker-compose.yml", "backend/Dockerfile",
    "backend/requirements.txt", "frontend/Dockerfile", "frontend/package.json",
    "frontend/package-lock.json", "demo-data/retail_sample.csv",
    "demo-data/manufacturing_quality.csv", "demo-data/survey_responses.csv",
    "docs/QUICK_START.md", "docs/DEPLOYMENT.md", "docs/API.md", "docs/LICENSING.md",
]
EXCLUDED_PARTS = {
    ".git", ".venv", "node_modules", "dist", "release", "__pycache__",
    ".pytest_cache", ".ruff_cache", ".statdash-sessions", ".code-graph",
}
EXCLUDED_NAMES = {".env", ".DS_Store"}


def validate() -> list[str]:
    errors = [f"Missing required release file: {item}" for item in REQUIRED if not (ROOT / item).is_file()]
    package = json.loads((ROOT / "frontend/package.json").read_text(encoding="utf-8"))
    if package.get("version") != VERSION:
        errors.append(f"frontend/package.json version must be {VERSION}")
    config = (ROOT / "backend/app/config.py").read_text(encoding="utf-8")
    if not re.search(rf'app_version:\s*str\s*=\s*"{re.escape(VERSION)}"', config):
        errors.append(f"backend app version must be {VERSION}")
    lock = json.loads((ROOT / "frontend/package-lock.json").read_text(encoding="utf-8"))
    if lock.get("version") != VERSION or lock.get("packages", {}).get("", {}).get("version") != VERSION:
        errors.append(f"frontend package lock version must be {VERSION}")
    return errors


def release_files() -> list[Path]:
    files = []
    for path in ROOT.rglob("*"):
        relative = path.relative_to(ROOT)
        if not path.is_file() or any(part in EXCLUDED_PARTS for part in relative.parts):
            continue
        if path.name in EXCLUDED_NAMES or path.suffix in {".pyc", ".tsbuildinfo"}:
            continue
        files.append(path)
    return sorted(files)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    errors = validate()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    files = release_files()
    print(f"Release validation passed ({len(files)} source files).")
    if args.validate_only:
        return 0
    output = ROOT / "release" / f"statdash-v{VERSION}-source.zip"
    output.parent.mkdir(exist_ok=True)
    prefix = f"statdash-v{VERSION}"
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in files:
            archive.write(path, f"{prefix}/{path.relative_to(ROOT).as_posix()}")
    print(f"Created {output.relative_to(ROOT)} ({output.stat().st_size:,} bytes).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
