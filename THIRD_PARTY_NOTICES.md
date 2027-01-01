# Third-party license notice

Direct dependencies included by StatDash v1.1.0:

| Package | Version | License |
|---|---:|---|
| React / React DOM | 19.2.7 | MIT |
| Vite | 8.4.6 | MIT |
| Lucide React | 1.24.0 | ISC |
| Fontsource Barlow / Barlow Semi Condensed | 5.3.0 / 5.3.0 | OFL-1.1 (font files) |
| Vitest | 4.1.12 | MIT |
| Prettier | 3.9.5 | MIT |
| Testing Library | 16.3.2 / 10.4.1 / 6.9.1 | MIT |
| FastAPI | 0.139.0 | MIT |
| Uvicorn | 0.51.0 | BSD-3-Clause |
| pandas | 3.0.3 | BSD-3-Clause |
| NumPy | 2.5.1 | BSD-3-Clause |
| SciPy | 1.18.0 | BSD-3-Clause |
| openpyxl | 3.1.5 | MIT |
| defusedxml | 0.7.1 | PSF-2.0 |
| xlrd | 2.0.2 | BSD-3-Clause |
| ReportLab | 5.0.0 | BSD-3-Clause |
| python-docx | 1.2.0 | MIT |
| Pillow | 12.3.0 | MIT-CMU |
| Pydantic / pydantic-settings | 2.13.4 / 2.14.2 | MIT |
| pytest | 9.1.1 | MIT |
| HTTPX2 | 2.5.0 | BSD-3-Clause |

The complete resolved dependency list is generated in [THIRD_PARTY_INVENTORY.md](THIRD_PARTY_INVENTORY.md) from the npm lockfile and Python lockfile. The source archive does not bundle installed dependency folders, wheels, container images, or compiled frontend output. If a later distribution includes compiled assets or a container image, regenerate notices for that exact artifact and include every copyright or license text required by its authors.

The resolved graph contains no package declared as GPL, AGPL, or LGPL. It is not limited to MIT/BSD/ISC: transitive and build dependencies also include Apache-2.0, MPL-2.0 (Lightning CSS), PSF-2.0, BlueOak-1.0.0, and CC0-1.0. MPL-2.0 is a file-level copyleft license; preserve its notices and provide source for covered MPL files if those files are distributed in a form that triggers that obligation. It does not relicense independent StatDash first-party files.

The StatDash license (AGPL-3.0) does not replace or restrict rights granted by third-party authors. No third-party images or datasets are bundled, and no font is loaded from a remote service. The Barlow and Barlow Semi Condensed font files are installed from npm and copied into the compiled frontend by `npm run build`; they are licensed under the SIL Open Font License 1.1, which requires the license text to accompany any redistribution of the fonts. The license ships inside each `@fontsource` package. Dependency metadata must be reviewed again whenever either lockfile changes.
