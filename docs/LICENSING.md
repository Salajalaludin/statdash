# Licensing guide

Copyright (c) 2026 Sala Jalaludin and contributors.

StatDash is free software under the [GNU Affero General Public License, version 3](../LICENSE) (`AGPL-3.0-only`). It comes with no warranty. This guide is a summary; the license text controls.

## What you can do

You may run, study, change, and share StatDash, including for commercial work. If you distribute StatDash or a modified version, you must pass on the same license and provide the complete corresponding source.

## Running a modified version for other people

Section 13 of the AGPL applies when you modify StatDash and let others use it over a network. Your version must prominently offer those users its complete corresponding source, at no charge.

The app shows a "Source code" link in the Key panel for this purpose. It points to the original repository by default. If you deploy a modified version, publish your source and set `VITE_SOURCE_URL` to its address when you build the frontend. See [Configuration](CONFIGURATION.md).

Running an unmodified copy, or a modified copy that only you use, does not trigger section 13.

## Exported scripts and reports

Scripts exported from Report builder contain code from `backend/app/script_templates/`. As an additional permission under section 7 of the AGPL, you may use, change, and share the scripts that StatDash exports under any terms you choose. This permission covers the exported scripts, not StatDash itself.

Your datasets, results, and exported PDF or DOCX reports are yours. StatDash's license does not apply to them.

## Third-party components

Dependencies keep their own licenses. See the [third-party notice](../THIRD_PARTY_LICENSES.md) and the [complete inventory](../THIRD_PARTY_INVENTORY.md). If you distribute a container image or a compiled frontend, regenerate the notices for that exact artifact.

## Earlier revisions

Earlier revisions in the git history carry the license text that applied to them at the time. AGPL-3.0 applies from the revision that introduced it.
