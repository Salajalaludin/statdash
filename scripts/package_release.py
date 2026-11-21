"""Validate and create a clean, reproducible StatDash source release archive."""

import argparse
import json
import re
import zipfile
from pathlib import Path

from generate_third_party_inventory import render as render_third_party_inventory


ROOT = Path(__file__).resolve().parents[1]
VERSION = "1.1.0"
# Internal product and design records for maintainers; not buyer deliverables.
INTERNAL_DOCS = {"PRODUCT.md", "DESIGN.md"}
REQUIRED = [
    "README.md", "CHANGELOG.md", "SECURITY.md", "SUPPORT.md", "LICENSE", "LICENSE-NOTICE.md",
    "THIRD_PARTY_LICENSES.md", "THIRD_PARTY_INVENTORY.md", "docker-compose.yml",
    "backend/Dockerfile", "backend/requirements.txt", "backend/requirements-dev.txt",
    "backend/requirements-lock.txt",
    "frontend/Dockerfile", "frontend/package.json",
    "frontend/package-lock.json", "demo-data/retail_sample.csv",
    "demo-data/manufacturing_quality.csv", "demo-data/survey_responses.csv",
    "docs/DEPLOYMENT.md", "docs/API.md", "docs/LICENSING.md",
    "docs/LICENSE_CERTIFICATE_TEMPLATE.md",
    "docs/CODECANYON_LICENSE_NOTICE.txt",
    "docs/DEPENDENCIES.md",
]
EXCLUDED_PARTS = {
    ".git", ".venv", "node_modules", "dist", "release", "__pycache__",
    ".pytest_cache", ".ruff_cache", ".statdash-sessions", ".code-graph",
    # Local agent, editor, and design tooling never ships to buyers.
    ".agents", ".claude", ".impeccable", ".vscode", ".idea",
}
EXCLUDED_NAMES = {
    ".env", ".DS_Store", "Thumbs.db", "AGENTS.md", "statdash-commercial-product-brief.md",
}


def validate() -> list[str]:
    errors = [f"Missing required release file: {item}" for item in REQUIRED if not (ROOT / item).is_file()]
    package = json.loads((ROOT / "frontend/package.json").read_text(encoding="utf-8"))
    if package.get("version") != VERSION:
        errors.append(f"frontend/package.json version must be {VERSION}")
    if package.get("license") != "LicenseRef-StatDash-Commercial-1.1":
        errors.append("frontend/package.json must identify the StatDash commercial license")
    config = (ROOT / "backend/app/config.py").read_text(encoding="utf-8")
    if not re.search(rf'app_version:\s*str\s*=\s*"{re.escape(VERSION)}"', config):
        errors.append(f"backend app version must be {VERSION}")
    lock = json.loads((ROOT / "frontend/package-lock.json").read_text(encoding="utf-8"))
    if lock.get("version") != VERSION or lock.get("packages", {}).get("", {}).get("version") != VERSION:
        errors.append(f"frontend package lock version must be {VERSION}")
    if lock.get("packages", {}).get("", {}).get("license") != package.get("license"):
        errors.append("frontend package and lockfile license metadata must match")
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    normalized_license = " ".join(license_text.split())
    required_license_terms = [
        "Version 1.1", "There is no default Agency allowance",
        "Republic of Indonesia", "do not retroactively",
        "marketplace-provided license exclusively determines",
    ]
    for term in required_license_terms:
        if term not in normalized_license:
            errors.append(f"LICENSE is missing required audited term: {term}")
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
    parser.add_argument("--channel", choices=("direct", "codecanyon"), default="direct")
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
    output = ROOT / "release" / f"statdash-v{VERSION}-{args.channel}-source.zip"
    output.parent.mkdir(exist_ok=True)
    prefix = f"statdash-v{VERSION}"
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in files:
            relative = path.relative_to(ROOT).as_posix()
            if args.channel == "codecanyon" and relative == "LICENSE":
                notice = (ROOT / "docs/CODECANYON_LICENSE_NOTICE.txt").read_text(encoding="utf-8")
                archive.writestr(f"{prefix}/LICENSE", notice)
                continue
            if args.channel == "codecanyon" and relative == "docs/LICENSE_CERTIFICATE_TEMPLATE.md":
                continue
            archive.write(path, f"{prefix}/{relative}")
    print(f"Created {output.relative_to(ROOT)} ({output.stat().st_size:,} bytes).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
