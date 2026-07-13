"""Generate the reviewed dependency inventory shipped with StatDash."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "THIRD_PARTY_INVENTORY.md"

PYTHON_LICENSES = {
    "annotated-doc": "MIT",
    "annotated-types": "MIT", "anyio": "MIT", "certifi": "MPL-2.0",
    "chardet": "0BSD", "click": "BSD-3-Clause", "colorama": "BSD-3-Clause",
    "charset-normalizer": "MIT", "defusedxml": "PSF-2.0",
    "et_xmlfile": "MIT", "fastapi": "MIT", "h11": "MIT",
    "httpcore": "BSD-3-Clause", "httpcore2": "BSD-3-Clause", "httptools": "MIT",
    "httpx": "BSD-3-Clause", "httpx2": "BSD-3-Clause",
    "truststore": "MIT",
    "idna": "BSD-3-Clause", "iniconfig": "MIT", "lxml": "BSD-3-Clause",
    "numpy": "BSD-3-Clause", "openpyxl": "MIT",
    "packaging": "Apache-2.0 OR BSD-2-Clause", "pandas": "BSD-3-Clause",
    "pillow": "MIT-CMU", "pluggy": "MIT", "pydantic": "MIT",
    "pydantic-settings": "MIT", "pydantic_core": "MIT", "pytest": "MIT",
    "pygments": "BSD-2-Clause",
    "python-dateutil": "BSD-3-Clause OR Apache-2.0", "python-docx": "MIT",
    "python-dotenv": "BSD-3-Clause", "python-multipart": "Apache-2.0",
    "pytz": "MIT", "pyyaml": "MIT", "reportlab": "BSD-3-Clause",
    "scipy": "BSD-3-Clause", "six": "MIT", "starlette": "BSD-3-Clause",
    "typing-inspection": "MIT", "typing_extensions": "PSF-2.0",
    "tzdata": "Apache-2.0", "uvicorn": "BSD-3-Clause",
    "uvloop": "MIT AND Apache-2.0", "watchfiles": "MIT",
    "websockets": "BSD-3-Clause", "xlrd": "BSD-3-Clause",
}


def _python_rows() -> list[tuple[str, str, str]]:
    rows = []
    pattern = re.compile(r"^([A-Za-z0-9_.-]+)==([^;\s]+)")
    for line in (ROOT / "backend/requirements-lock.txt").read_text(encoding="utf-8").splitlines():
        match = pattern.match(line)
        if not match:
            continue
        name, version = match.groups()
        key = name.lower()
        if key not in PYTHON_LICENSES:
            raise ValueError(f"Missing reviewed Python license metadata for {name}")
        rows.append((name, version, PYTHON_LICENSES[key]))
    return sorted(set(rows), key=lambda row: row[0].lower())


def _node_rows() -> list[tuple[str, str, str]]:
    lock = json.loads((ROOT / "frontend/package-lock.json").read_text(encoding="utf-8"))
    rows = set()
    for path, package in lock.get("packages", {}).items():
        if "node_modules/" not in path:
            continue
        name = path.rsplit("node_modules/", 1)[-1]
        version = package.get("version")
        license_name = package.get("license")
        if not version or not license_name:
            raise ValueError(f"Incomplete npm license metadata for {path}")
        rows.add((name, version, license_name))
    return sorted(rows, key=lambda row: (row[0].lower(), row[1]))


def render() -> str:
    lines = [
        "# Complete third-party dependency inventory", "",
        "Generated from `frontend/package-lock.json` and `backend/requirements-lock.txt`.",
        "The inventory records packages resolved for the source release; each package's own license and notices control.",
        "Platform markers can cause operating-system-specific Python packages to be skipped during installation.",
        "", "## Python", "", "| Package | Version | License |", "|---|---:|---|",
    ]
    lines.extend(f"| {n} | {v} | {license_name} |" for n, v, license_name in _python_rows())
    lines.extend(["", "## npm", "", "| Package | Version | License |", "|---|---:|---|"])
    lines.extend(f"| {n} | {v} | {license_name} |" for n, v, license_name in _node_rows())
    lines.extend([
        "", "License metadata is an inventory aid, not a substitute for license files supplied by dependency authors.",
        "The StatDash source archive excludes `node_modules`, Python virtual environments, wheels, and container images.",
        "When redistributing a compiled application or container image, regenerate notices for the exact shipped artifact and preserve all required copyright and license texts.", "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    content = render()
    if args.check:
        if not OUTPUT.is_file() or OUTPUT.read_text(encoding="utf-8") != content:
            print("ERROR: THIRD_PARTY_INVENTORY.md is stale; regenerate it.")
            return 1
        print("Third-party inventory is current.")
        return 0
    OUTPUT.write_text(content, encoding="utf-8", newline="\n")
    print(f"Wrote {OUTPUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
