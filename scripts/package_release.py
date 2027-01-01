"""Validate and create a clean, reproducible StatDash source release archive."""

import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path

from generate_third_party_inventory import render as render_third_party_inventory


ROOT = Path(__file__).resolve().parents[1]
VERSION = "1.3.0"
LICENSE_ID = "AGPL-3.0-only"
# SHA-256 of the canonical AGPL-3.0 text with whitespace collapsed. The text must stay unmodified.
LICENSE_SHA256 = "2cd0fb7883a3b3553dedbb0bad171646d46f51e2642951aae7c59cb5cec86c46"
# Product and design records for maintainers; kept in the repository, not in the archive.
INTERNAL_DOCS = {"PRODUCT.md", "DESIGN.md"}
REQUIRED = [
    "README.md", "CHANGELOG.md", "SECURITY.md", "SUPPORT.md", "LICENSE", "CONTRIBUTING.md",
    "THIRD_PARTY_NOTICES.md", "THIRD_PARTY_INVENTORY.md", "docker-compose.yml",
    "backend/Dockerfile", "backend/requirements.txt", "backend/requirements-dev.txt",
    "backend/requirements-lock.txt",
    "frontend/Dockerfile", "frontend/package.json",
    "frontend/package-lock.json", "demo-data/retail_sample.csv",
    "demo-data/manufacturing_quality.csv", "demo-data/survey_responses.csv",
    "docs/DEPLOYMENT.md", "docs/API.md", "docs/LICENSING.md",
    "docs/DEPENDENCIES.md",
]
EXCLUDED_PARTS = {
    ".git", ".venv", "node_modules", "dist", "dist-demo", "release", "__pycache__",
    ".pytest_cache", ".ruff_cache", ".statdash-sessions", ".code-graph",
    # Local agent, editor, and design tooling is never part of a release.
    ".agents", ".claude", ".impeccable", ".vscode", ".idea",
}
EXCLUDED_NAMES = {
    ".env", ".DS_Store", "Thumbs.db", "AGENTS.md",
}


def validate() -> list[str]:
    errors = [f"Missing required release file: {item}" for item in REQUIRED if not (ROOT / item).is_file()]
    package = json.loads((ROOT / "frontend/package.json").read_text(encoding="utf-8"))
    if package.get("version") != VERSION:
        errors.append(f"frontend/package.json version must be {VERSION}")
    if package.get("license") != LICENSE_ID:
        errors.append(f"frontend/package.json license must be {LICENSE_ID}")
    config = (ROOT / "backend/app/config.py").read_text(encoding="utf-8")
    if not re.search(rf'app_version:\s*str\s*=\s*"{re.escape(VERSION)}"', config):
        errors.append(f"backend app version must be {VERSION}")
    lock = json.loads((ROOT / "frontend/package-lock.json").read_text(encoding="utf-8"))
    if lock.get("version") != VERSION or lock.get("packages", {}).get("", {}).get("version") != VERSION:
        errors.append(f"frontend package lock version must be {VERSION}")
    if lock.get("packages", {}).get("", {}).get("license") != package.get("license"):
        errors.append("frontend package and lockfile license metadata must match")
    license_file = ROOT / "LICENSE"
    if license_file.is_file():
        normalized_license = " ".join(license_file.read_text(encoding="utf-8").split())
        if hashlib.sha256(normalized_license.encode()).hexdigest() != LICENSE_SHA256:
            errors.append("LICENSE must be the unmodified AGPL-3.0 text")
    inventory = ROOT / "THIRD_PARTY_INVENTORY.md"
    if inventory.is_file() and inventory.read_text(encoding="utf-8") != render_third_party_inventory():
        errors.append("THIRD_PARTY_INVENTORY.md is stale; regenerate it")
    direct_requirements = {
        re.sub(r"\[[^\]]+\](?===)", "", line.strip().lower())
        for line in (ROOT / "backend/requirements.txt").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }
    locked_requirements = {
        line.split(";", 1)[0].strip().lower()
        for line in (ROOT / "backend/requirements-lock.txt").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }
    missing_direct = sorted(direct_requirements - locked_requirements)
    if missing_direct:
        errors.append(f"backend lockfile is missing direct requirements: {', '.join(missing_direct)}")
    return errors


def release_files() -> list[Path]:
    files = []
    for path in ROOT.rglob("*"):
        relative = path.relative_to(ROOT)
        if not path.is_file() or any(part in EXCLUDED_PARTS for part in relative.parts):
            continue
        if path.name in EXCLUDED_NAMES or path.suffix in {".pyc", ".tsbuildinfo"}:
            continue
        if relative.as_posix() in INTERNAL_DOCS:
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
            relative = path.relative_to(ROOT).as_posix()
            archive.write(path, f"{prefix}/{relative}")
    print(f"Created {output.relative_to(ROOT)} ({output.stat().st_size:,} bytes).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
